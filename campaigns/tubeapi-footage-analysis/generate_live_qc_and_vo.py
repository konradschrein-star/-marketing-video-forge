"""Run a REAL live POST /v1/video-qc call on TubeAPI + generate all live TubeAPI Voice narration lines for Song Gen V1 & Footage Analysis V1."""
from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path
from typing import Any

import soundfile as sf
from faster_whisper import WhisperModel

VPS_HOST = "65.108.6.149"
SONG_AUDIO = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\audio")
QC_AUDIO = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\audio")
QC_LIVE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\live_qc")

REMOTE_SPEECH_PY = r"""
import glob, json, sys, urllib.error, urllib.request

def get_tok():
    for pat in ["/etc/veoforge/*.env", "/opt/veoforge-gateway/.env"]:
        for p in sorted(glob.glob(pat)):
            if "b2b" in p: continue
            for ln in open(p, encoding="utf-8", errors="ignore"):
                for k in ("VEOFLOW_API_TOKEN=", "MASTER_BEARER_TOKEN="):
                    if k in ln and not ln.strip().startswith("#"):
                        v = ln.split(k, 1)[1].strip().strip('"').strip("'")
                        if v: return v
    return ""

def get_gw():
    for port in (5952, 5954):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
                if r.status == 200: return f"http://127.0.0.1:{port}"
        except Exception: pass
    return "http://127.0.0.1:5952"

req_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-VO/1.0"}

sb = dict(req_in["speech_body"])
sr = urllib.request.Request(f"{gw}/v1/audio/speech", data=json.dumps(sb).encode(), headers=hdrs, method="POST")
with urllib.request.urlopen(sr, timeout=120) as r:
    sys.stdout.buffer.write(r.read())
"""

REMOTE_QC_PY = r"""
import base64, glob, json, sys, time, urllib.error, urllib.request

def get_tok():
    for pat in ["/etc/veoforge/*.env", "/opt/veoforge-gateway/.env"]:
        for p in sorted(glob.glob(pat)):
            if "b2b" in p: continue
            for ln in open(p, encoding="utf-8", errors="ignore"):
                for k in ("VEOFLOW_API_TOKEN=", "MASTER_BEARER_TOKEN="):
                    if k in ln and not ln.strip().startswith("#"):
                        v = ln.split(k, 1)[1].strip().strip('"').strip("'")
                        if v: return v
    return ""

def get_gw():
    for port in (5952, 5954):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
                if r.status == 200: return f"http://127.0.0.1:{port}"
        except Exception: pass
    return "http://127.0.0.1:5952"

req_in = json.loads(sys.stdin.buffer.read().decode("utf-8"))
video_bytes = base64.b64decode(req_in["video_b64"])
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-QC-Demo/1.0"}

# 1. Presigned upload
pr = urllib.request.Request(
    f"{gw}/v1/storage/presigned-put",
    data=json.dumps({"filename": "demo_clip.mp4", "content_type": "video/mp4", "size_bytes": len(video_bytes)}).encode(),
    headers=hdrs,
    method="POST",
)
with urllib.request.urlopen(pr, timeout=30) as resp:
    up = json.loads(resp.read().decode())

upload_id = up.get("upload_id") or up.get("id")
put_url = up.get("upload_url") or up.get("url")
if put_url.startswith("/"):
    put_url = gw + put_url

put_hdrs = {"Content-Type": "video/mp4"}
if "/v1/storage/upload/" in put_url:
    put_hdrs["Authorization"] = f"Bearer {tok}"
with urllib.request.urlopen(urllib.request.Request(put_url, data=video_bytes, headers=put_hdrs, method="PUT"), timeout=60) as presp:
    presp.read()

# 2. Run REAL POST /v1/video-qc (sync wait_seconds=85)
qc_body = {
    "upload_id": upload_id,
    "model": "qc-standard",
    "preset": "youtube_shorts",
    "features": ["qc", "quality", "hook", "summary", "scenes", "transcript"],
    "wait_seconds": 85,
}
qr = urllib.request.Request(f"{gw}/v1/video-qc", data=json.dumps(qc_body).encode(), headers=hdrs, method="POST")
with urllib.request.urlopen(qr, timeout=120) as qresp:
    res = json.loads(qresp.read().decode())

jid = res.get("id")
st = res.get("status") or res.get("state")
if jid and st not in ("completed", "succeeded", "failed"):
    for _ in range(40):
        time.sleep(2.5)
        with urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/video-qc/{jid}", headers=hdrs), timeout=30) as gr:
            res = json.loads(gr.read().decode())
        if (res.get("status") or res.get("state")) in ("completed", "succeeded", "failed"):
            break

print(json.dumps(res))
"""


def synth_voice(out_wav: Path, voice: str, style: str, text: str) -> None:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    if out_wav.exists() and out_wav.stat().st_size > 10000:
        print(f"[SKIP] {out_wav.name}", flush=True)
        return
    b64_py = base64.b64encode(REMOTE_SPEECH_PY.encode("utf-8")).decode("ascii")
    remote_cmd = f"python3 -c \"import base64; exec(base64.b64decode('{b64_py}').decode())\""
    payload = {"speech_body": {"input": text, "voice": voice, "style": style, "response_format": "mp3"}}
    r = subprocess.run(
        ["ssh", f"root@{VPS_HOST}", remote_cmd],
        input=json.dumps(payload).encode("utf-8"),
        capture_output=True,
        timeout=150,
    )
    if r.returncode != 0 or len(r.stdout) < 1000:
        raise RuntimeError(f"Speech failed for {out_wav.name}: rc={r.returncode} bytes={len(r.stdout)} err={r.stderr[:300]}")
    mp3_path = out_wav.with_suffix(".mp3")
    mp3_path.write_bytes(r.stdout)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3_path), "-ar", "48000", "-ac", "2", str(out_wav)], check=True)
    info = sf.info(str(out_wav))
    print(f"[OK] {out_wav.name} ({info.duration:.2f}s)", flush=True)


def run_live_qc_demo() -> dict[str, Any]:
    QC_LIVE.mkdir(parents=True, exist_ok=True)
    out_json = QC_LIVE / "real_qc_report.json"
    if out_json.exists() and out_json.stat().st_size > 200:
        print("[SKIP] real_qc_report.json already exists", flush=True)
        return json.loads(out_json.read_text(encoding="utf-8"))
    # Use one of our real 8s NB3 drama clips as real live test footage!
    sample_mp4 = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch\omni_clips\d01_sam_3am.mp4")
    b64_py = base64.b64encode(REMOTE_QC_PY.encode("utf-8")).decode("ascii")
    remote_cmd = f"python3 -c \"import base64; exec(base64.b64decode('{b64_py}').decode())\""
    r = subprocess.run(
        ["ssh", f"root@{VPS_HOST}", remote_cmd],
        input=json.dumps({"video_b64": base64.b64encode(sample_mp4.read_bytes()).decode("ascii")}),
        text=True,
        capture_output=True,
        timeout=180,
    )
    if r.returncode != 0:
        raise RuntimeError(f"QC failed: {r.stderr[:500]}")
    rep = json.loads(r.stdout)
    out_json.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print("[OK] REAL LIVE /v1/video-qc REPORT SAVED ->", out_json, flush=True)
    return rep


def main() -> None:
    # 1. Run REAL live Footage Analysis report first
    try:
        run_live_qc_demo()
    except Exception as e:
        print("[WARN] Live QC probe err:", e, flush=True)

    # 2. Generate Live TubeAPI Voice lines for SONG GEN V1 (vx_st_kero, crisp modern narrator)
    song_lines = [
        ("sg_01_intro", "vx_st_kero", "serious", "Stop paying for stock music libraries that trigger copyright strikes. TubeAPI generates full original songs, vocals, and custom lyrics from one API call."),
        ("sg_02_lofi", "vx_st_kero", "warm", "Need a late-night lo-fi beat at eighty-two BPM? Done."),
        ("sg_03_orch", "vx_st_kero", "storyteller", "A widescreen orchestral score for your next documentary? Generated on demand."),
        ("sg_04_stems", "vx_st_kero", "serious", "And every track splits cleanly into four isolated stems. Vocals. Drums. Bass. Full mix."),
        ("sg_05_closer", "vx_st_kero", "serious", "Zero Content ID claims. Refine, extend, and mix on the same key as your video and voice. TubeAPI Music, live now at TubeAPI dot io."),
    ]
    for fid, vc, st, tx in song_lines:
        synth_voice(SONG_AUDIO / f"{fid}.wav", vc, st, tx)

    # 3. Generate Live TubeAPI Voice lines for FOOTAGE ANALYSIS V1 (vx_en_oliver / vx_st_kero crisp analytical authority)
    qc_lines = [
        ("fa_01_intro", "vx_st_kero", "serious", "See what your video actually does before you publish. Drop a clip or paste a YouTube link into TubeAPI Footage Analysis."),
        ("fa_02_checks", "vx_st_kero", "serious", "Six automated publish-gate checks catch AI glitches, caption collisions, lip-sync drift, and weak hooks, pinned to the exact second."),
        ("fa_03_chat", "vx_st_kero", "warm", "Attach up to five reference clips and ask review chat which take lands harder, or compare every frame against your script."),
        ("fa_04_batch", "vx_st_kero", "serious", "Screen up to fifty videos in a single batch with deterministic pass, revise, or reject JSON built for REST, n8n, and Make."),
        ("fa_05_closer", "vx_st_kero", "serious", "From six cents a minute on Fast Screen, or included in monthly plans. Every new account gets one free review at TubeAPI dot io."),
    ]
    for fid, vc, st, tx in qc_lines:
        synth_voice(QC_AUDIO / f"{fid}.wav", vc, st, tx)

    # 4. Transcribe exact word timestamps for all voice lines
    model = WhisperModel("small", device="cpu", compute_type="int8")
    for folder, names in (
        (SONG_AUDIO, [x[0] for x in song_lines]),
        (QC_AUDIO, [x[0] for x in qc_lines]),
    ):
        manifest: dict[str, Any] = {}
        for fid in names:
            w = folder / f"{fid}.wav"
            dur = round(sf.info(str(w)).duration, 3)
            segs, _ = model.transcribe(str(w), word_timestamps=True)
            words, txt = [], []
            for s in segs:
                txt.append(s.text.strip())
                for wd in s.words or []:
                    words.append({"word": wd.word.strip(), "start": round(float(wd.start), 3), "end": round(float(wd.end), 3)})
            manifest[fid] = {"dur": dur, "wav": str(w), "text": " ".join(txt).strip(), "words": words}
            print(f"[VO] {fid:15s} ({dur:.2f}s): {manifest[fid]['text']}", flush=True)
        (folder / "vo_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("ALL VOICES & LIVE QC DEMO COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
