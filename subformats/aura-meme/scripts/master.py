"""Master the aura-meme videos: 1080x1080 square, 30 fps, tight speech cuts, centered captions,
muffled music bed that opens on the drop.

Inputs: clips/*.mp4 (Omni 16:9), clips/speech_cut_map.json (qa_and_cut.py), inputs/killer_baby.mp3.
Edit decisions live in edit_plan.py. Usage: python master.py [1] [2] [3]
"""
from __future__ import annotations

import difflib
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import butter, sosfilt

BASE = Path(__file__).resolve().parent
CLIPS = BASE / "clips"
WORK = BASE / "work"
OUT = BASE / "out"
MUSIC = BASE / "inputs" / "killer_baby.mp3"
FONT = Path(r"C:\Users\konra\AppData\Local\Microsoft\Windows\Fonts\Montserrat-VariableFont_wght.ttf")

SIZE = 1080
FPS = 30
SR = 48_000
TRACK_DROP_S = 49.46  # onset of the chorus drop in the soundtrack (spectral-flux peak, 99.4 BPM)
BEAT_S = 0.6037
FADE_S = 0.025  # raised-cosine fade on every dialogue slice
GAP_SPLIT_S = 0.38  # vocal silence longer than this inside a clip is cut out
PUNCH_ZOOM = 1.10
DROP_DB = -5.0  # music after the drop, relative to the raw track (dialogue sits ~5-6 dB under it)


# ------------------------------------------------------------------------------------------------
# edit model
# ------------------------------------------------------------------------------------------------
@dataclass
class Talk:
    clip: str
    lines: list[str]  # caption text (already in display wording), matched to the spoken words in order
    tail: float = 0.0  # extra hold after the last word
    head: float = 0.0
    zoom: float = 1.0
    pan_x: float = 0.0  # -1..1 of the free horizontal travel
    pan_y: float = 0.0
    punch: bool = True  # alternate slices punch in
    gain_db: float = 0.0
    hold_last: float = 0.6  # caption bleed after the last word
    keep_gaps: bool = False


@dataclass
class Shot:
    clip: str
    in_s: float
    dur_s: float  # output seconds
    speed: float = 1.0
    zoom: float = 1.0
    pan_x: float = 0.0
    pan_y: float = 0.0
    audio_db: float | None = None  # clip foley level; None = muted
    zoom_end: float | None = None  # slow push-in


@dataclass
class Seg:
    src: Path
    in_s: float
    dur: float  # output seconds
    speed: float = 1.0
    zoom: float = 1.0
    zoom_end: float | None = None
    pan_x: float = 0.0
    pan_y: float = 0.0
    audio_db: float | None = None
    is_dialogue: bool = False
    fade_in: float = 0.0
    fade_out: float = 0.0


@dataclass
class Cue:
    t0: float
    t1: float
    text: str


@dataclass
class Plan:
    segs: list[Seg] = field(default_factory=list)
    cues: list[Cue] = field(default_factory=list)
    t: float = 0.0


def words_of(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower().replace("'", "").replace("’", ""))


def add_talk(plan: Plan, cut_map: dict, s: Talk) -> None:
    info = cut_map[s.clip]
    dur = float(info["duration_s"])
    phrases = info["speech_phrases"]
    if not phrases:
        raise RuntimeError(f"{s.clip}: no speech")
    blocks: list[list[dict]] = [[phrases[0]]]
    for p in phrases[1:]:
        if s.keep_gaps or p["start_s"] - blocks[-1][-1]["end_s"] < GAP_SPLIT_S:
            blocks[-1].append(p)
        else:
            blocks.append([p])
    slices: list[tuple[float, float, float]] = []  # (clip_in, clip_out, timeline_start)
    t = plan.t
    for bi, b in enumerate(blocks):
        a = max(0.0, b[0]["tight_in_s"] - (s.head if bi == 0 else 0.0))
        e = b[-1]["tight_out_s"]
        if bi == len(blocks) - 1:
            e = e + s.tail
        e = min(dur - 0.04, e)
        zoom = s.zoom * (PUNCH_ZOOM if (s.punch and bi % 2 == 1) else 1.0)
        plan.segs.append(Seg(CLIPS / f"{s.clip}.mp4", round(a, 3), round(e - a, 3), zoom=zoom, pan_x=s.pan_x,
                             pan_y=s.pan_y, audio_db=s.gain_db, is_dialogue=True))
        slices.append((a, e, t))
        t += e - a

    def to_tl(ct: float) -> float:
        for a, e, t0 in slices:
            if ct <= e:
                return t0 + max(0.0, ct - a)
        a, e, t0 = slices[-1]
        return t0 + (e - a)

    # caption timing: align scripted words to the refined spoken words
    spoken = [w for w in info["refined_words"]]
    sp_tokens = [words_of(w["w"])[0] if words_of(w["w"]) else "" for w in spoken]
    line_tokens = [words_of(l) for l in s.lines]
    flat = [tok for lt in line_tokens for tok in lt]
    times: list[float | None] = [None] * len(flat)
    sm = difflib.SequenceMatcher(None, flat, sp_tokens, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = float(spoken[blk.b + k]["refined_s"])
    # interpolate unmatched words
    known = [(i, x) for i, x in enumerate(times) if x is not None]
    if not known:
        first, last = float(phrases[0]["start_s"]), float(phrases[-1]["end_s"])
        known = [(0, first), (len(flat) - 1, last)]
    for i in range(len(flat)):
        if times[i] is None:
            prev = max((k for k in known if k[0] < i), default=None, key=lambda k: k[0])
            nxt = min((k for k in known if k[0] > i), default=None, key=lambda k: k[0])
            if prev and nxt:
                times[i] = prev[1] + (nxt[1] - prev[1]) * (i - prev[0]) / (nxt[0] - prev[0])
            elif prev:
                times[i] = prev[1] + 0.22 * (i - prev[0])
            else:
                times[i] = max(0.0, nxt[1] - 0.22 * (nxt[0] - i))
    end_all = to_tl(float(phrases[-1]["end_s"]))
    idx = 0
    for li, line in enumerate(s.lines):
        disp = line.upper().replace("'", "").replace("’", "").split()
        n = len(line_tokens[li])
        tl = [to_tl(times[idx + k]) for k in range(n)]
        idx += n
        for k in range(len(disp)):
            k_tok = min(k, n - 1)
            t0 = tl[k_tok] - 0.03
            if k + 1 < len(disp):
                t1 = tl[min(k + 1, n - 1)] - 0.03
            elif li + 1 < len(s.lines):
                t1 = to_tl(times[idx]) - 0.03
            else:
                t1 = end_all + s.hold_last
            if t1 - t0 > 0.02:
                plan.cues.append(Cue(round(t0, 3), round(t1, 3), " ".join(disp[: k + 1])))
    plan.t = t


def add_shot(plan: Plan, s: Shot) -> None:
    plan.segs.append(Seg(CLIPS / f"{s.clip}.mp4", s.in_s, s.dur_s, speed=s.speed, zoom=s.zoom, zoom_end=s.zoom_end,
                         pan_x=s.pan_x, pan_y=s.pan_y, audio_db=s.audio_db))
    plan.t += s.dur_s


# ------------------------------------------------------------------------------------------------
# video
# ------------------------------------------------------------------------------------------------
def probe_wh(p: Path) -> tuple[int, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.strip()
    w, h = out.split(",")[:2]
    return int(w), int(h)


def render_seg(seg: Seg, out: Path) -> None:
    w, h = probe_wh(seg.src)
    src_len = seg.dur * seg.speed
    z0 = seg.zoom
    z1 = seg.zoom_end if seg.zoom_end is not None else seg.zoom
    # square crop of height/zoom, centered with pan offsets, animated zoom via per-frame expressions
    zexpr = f"({z0}+({z1}-{z0})*min(t/{seg.dur:.4f},1))" if z1 != z0 else f"{z0}"
    side = f"({h}/{zexpr})"
    x = f"(({w}-{side})/2*(1+{seg.pan_x}))"
    y = f"(({h}-{side})/2*(1+{seg.pan_y}))"
    vf = [f"trim=start={seg.in_s:.4f}:duration={src_len + 0.1:.4f}", "setpts=PTS-STARTPTS"]
    if seg.speed != 1.0:
        vf += ["tmix=frames=2", f"setpts=PTS/{seg.speed}"]
    vf += [
        f"fps={FPS}",
        f"crop=w='{side}':h='{side}':x='{x}':y='{y}'" if z1 == z0 else
        f"crop=w='trunc({side}/2)*2':h='trunc({side}/2)*2':x='{x}':y='{y}'",
        f"scale={SIZE}:{SIZE}:flags=lanczos",
        "setsar=1",
        "eq=contrast=1.07:saturation=1.04:gamma=0.98",
        "noise=alls=3:allf=t",
        f"trim=duration={seg.dur:.4f}",
    ]
    if seg.fade_in > 0:
        vf.append(f"fade=t=in:st=0:d={seg.fade_in:.3f}")
    if seg.fade_out > 0:
        vf.append(f"fade=t=out:st={seg.dur - seg.fade_out:.3f}:d={seg.fade_out:.3f}")
    vf.append("format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(seg.src), "-an", "-vf", ",".join(vf),
                    "-frames:v", str(round(seg.dur * FPS)), "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], check=True)


# ------------------------------------------------------------------------------------------------
# captions
# ------------------------------------------------------------------------------------------------
def caption_png(text: str, out: Path) -> None:
    font = ImageFont.truetype(str(FONT), 42)
    font.set_variation_by_name("ExtraBold")
    track = 3
    max_w = 660

    def width(s: str) -> int:
        return sum(int(font.getlength(ch)) + track for ch in s) - track

    lines: list[str] = []
    for word in text.split():
        if lines and width(lines[-1] + " " + word) <= max_w:
            lines[-1] += " " + word
        else:
            lines.append(word)
    lh = 52
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ds = ImageDraw.Draw(shadow)
    y0 = SIZE // 2 - (lh * len(lines)) // 2 - 40
    for i, ln in enumerate(lines):
        x = (SIZE - width(ln)) // 2
        y = y0 + i * lh
        for ch in ln:
            ds.text((x + 2, y + 3), ch, font=font, fill=(0, 0, 0, 170))
            d.text((x, y), ch, font=font, fill=(255, 255, 255, 255))
            x += int(font.getlength(ch)) + track
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    Image.alpha_composite(shadow, img).save(out)


# ------------------------------------------------------------------------------------------------
# audio
# ------------------------------------------------------------------------------------------------
def decode(p: Path, start: float = 0.0, dur: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0.0, start):.4f}", "-i", str(p)]
    if dur is not None:
        cmd += ["-t", f"{dur:.4f}"]
    cmd += ["-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def cosine_fade(x: np.ndarray, n: int) -> np.ndarray:
    n = min(n, len(x) // 2)
    if n <= 0:
        return x
    ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))
    x[:n] *= ramp[:, None]
    x[-n:] *= ramp[::-1][:, None]
    return x


def db(v: float) -> float:
    return 10 ** (v / 20)


def build_audio(plan: Plan, total: float, drop_t: float, pause_s: float) -> np.ndarray:
    n = int(round(total * SR))
    dia = np.zeros((n, 2), np.float32)
    voice_mask = np.zeros(n, np.float32)
    t = 0.0
    for seg in plan.segs:
        if seg.audio_db is not None:
            a = decode(seg.src, seg.in_s, seg.dur * seg.speed)
            if seg.speed != 1.0:
                idx = np.clip((np.arange(int(len(a) / seg.speed)) * seg.speed).astype(int), 0, len(a) - 1)
                a = a[idx]
            if seg.is_dialogue:
                rms = float(np.sqrt(np.mean(a ** 2)) + 1e-9)
                a *= min(db(-20) / rms, db(14))  # level every dialogue slice to the same loudness
            a = cosine_fade(a, int(FADE_S * SR)) * db(seg.audio_db)
            s0 = int(round(t * SR))
            m = min(len(a), n - s0)
            dia[s0:s0 + m] += a[:m]
            if seg.is_dialogue:
                voice_mask[s0:s0 + m] = 1.0
        t += seg.dur

    # music: drop of the track lands on drop_t
    seek = TRACK_DROP_S - drop_t
    mus = decode(MUSIC, seek, total + 0.2)[:n]
    if len(mus) < n:
        mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
    d0 = int(round(drop_t * SR))
    p0 = int(round((drop_t - pause_s) * SR))
    pre = mus[:d0].copy()
    sos = butter(4, 650, "low", fs=SR, output="sos")
    pre = sosfilt(sos, pre, axis=0).astype(np.float32)
    # bed level with sidechain duck under dialogue (smoothed 120 ms)
    k = int(0.12 * SR)
    env = np.convolve(voice_mask[:d0], np.ones(k) / k, mode="same")
    gain = db(-9) * (1 - env * (1 - db(-7)))
    pre *= gain[:, None]
    # micro-pause before the drop: music out with a 60 ms fade
    f = int(0.06 * SR)
    pre[p0 - f:p0] *= np.linspace(1, 0, f)[:, None]
    pre[p0:] = 0
    post = mus[d0:].copy() * db(DROP_DB)
    post[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))[:, None]
    out_f = int(0.7 * SR)
    post[-out_f:] *= np.linspace(1, 0, out_f)[:, None] ** 1.5
    music = np.vstack([pre, post])
    # dialogue also stops for the micro-pause (but keeps the slice tail)
    mix = dia + music * db(-1.0)
    peak = float(np.max(np.abs(mix)) + 1e-9)
    mix = mix / peak * db(-1.0)
    return np.tanh(mix * 1.15) / np.tanh(1.15)


# ------------------------------------------------------------------------------------------------
def render(n: int, plan: Plan, drop_t: float, pause_s: float, tag: str = "") -> Path:
    WORK.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    wd = WORK / f"v{n}"
    wd.mkdir(exist_ok=True)
    total = sum(s.dur for s in plan.segs)
    parts = []
    for i, seg in enumerate(plan.segs):
        p = wd / f"seg_{i:02d}.mp4"
        render_seg(seg, p)
        parts.append(p)
    lst = wd / "concat.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    silent = wd / "video.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(silent)],
                   check=True)
    audio = build_audio(plan, total, drop_t, pause_s)
    wav = wd / "mix.f32"
    wav.write_bytes(audio.astype(np.float32).tobytes())
    # captions
    inputs = ["-i", str(silent), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(wav)]
    chain = []
    last = "[0:v]"
    cues = sorted(plan.cues, key=lambda c: c.t0)
    for i in range(len(cues) - 1):  # a bleeding caption ends where the next one starts
        cues[i] = Cue(cues[i].t0, min(cues[i].t1, cues[i + 1].t0), cues[i].text)
    cues = [c for c in cues if c.t1 - c.t0 > 0.02]
    for ci, c in enumerate(cues):
        png = wd / f"cap_{ci:03d}.png"
        caption_png(c.text, png)
        inputs += ["-i", str(png)]
        lbl = f"[v{ci}]"
        chain.append(f"{last}[{ci + 2}:v]overlay=0:0:enable='between(t,{c.t0:.3f},{c.t1:.3f})'{lbl}")
        last = lbl
    fade_out = f"fade=t=out:st={total - 0.35:.3f}:d=0.35"
    chain.append(f"{last}{fade_out},format=yuv420p[vout]")
    out = OUT / f"aura-meme-{n}{tag}.mp4"
    script = wd / "filter.txt"
    script.write_text(";\n".join(chain), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", str(script), "-map", "[vout]",
                    "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(out)], check=True)
    print(f"video {n}: {len(plan.segs)} segments, {total:.2f}s, drop at {drop_t:.2f}s -> {out}")
    return out


def main() -> None:
    from edit_plan import build_plan

    cut_map = json.loads((CLIPS / "speech_cut_map.json").read_text(encoding="utf-8"))
    want = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1, 2, 3]
    for n in want:
        plan, drop_t, pause_s = build_plan(n, cut_map)
        out = render(n, plan, drop_t, pause_s)
        print('review copy', review_copy(out))



def review_copy(src: Path) -> Path:
    """<10 MB copy for the browser upload limit (same edit, lower bitrate)."""
    dst = src.with_name(src.stem + "-review.mp4")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                               capture_output=True, text=True, check=True).stdout)
    kbps = int(9.0 * 8192 / dur) - 160
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k",
                    "-maxrate", f"{int(kbps * 1.3)}k", "-bufsize", f"{kbps * 2}k", "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", str(dst)], check=True)
    return dst


if __name__ == "__main__":
    main()
