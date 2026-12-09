"""Re-roll sg_05_closer & fa_04_batch with crystal-clear pronunciation + run real live POST /v1/video-qc."""
from __future__ import annotations

import base64
import json
import subprocess
import urllib.request
from pathlib import Path

import soundfile as sf
from faster_whisper import WhisperModel

VPS_HOST = "65.108.6.149"
SONG_AUDIO = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\audio")
QC_AUDIO = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\audio")
QC_LIVE = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\live_qc")

REMOTE_SPEECH_PY = r"""
import glob, json, sys, urllib.request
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
sr = urllib.request.Request(f"{gw}/v1/audio/speech", data=json.dumps(req_in).encode(), headers=hdrs, method="POST")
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
vb = base64.b64decode(req_in["video_b64"])
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-QC/1.0"}

# Read exact presigned-put schema via OpenAPI if needed, try standard fields
pr = urllib.request.Request(
    f"{gw}/v1/storage/presigned-put",
    data=json.dumps({"filename": "demo.mp4", "mime_type": "video/mp4", "content_type": "video/mp4", "size_bytes": len(vb)}).encode(),
    headers=hdrs,
    method="POST",
)
try:
    with urllib.request.urlopen(pr, timeout=30) as resp:
        up = json.loads(resp.read().decode())
except urllib.error.HTTPError as e:
    print(json.dumps({"stage": "presigned-put", "code": e.code, "body": e.read().decode()[:500]}))
    sys.exit(0)

upload_id = up.get("upload_id") or up.get("id") or (up.get("data") or {}).get("upload_id")
put_url = up.get("upload_url") or up.get("url") or (up.get("data") or {}).get("upload_url")
if not put_url:
    print(json.dumps({"stage": "presigned-parse", "up": up}))
    sys.exit(0)
if put_url.startswith("/"):
    put_url = gw + put_url
put_hdrs = {"Content-Type": "video/mp4"}
if "/v1/storage/upload/" in put_url:
    put_hdrs["Authorization"] = f"Bearer {tok}"
with urllib.request.urlopen(urllib.request.Request(put_url, data=vb, headers=put_hdrs, method="PUT"), timeout=60) as presp:
    presp.read()

qc_body = {
    "upload_id": upload_id,
    "model": "qc-standard",
    "preset": "youtube_longform",
    "features": ["qc", "quality", "hook", "summary", "scenes", "transcript"],
    "wait_seconds": 85,
}
try:
    with urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/video-qc", data=json.dumps(qc_body).encode(), headers=hdrs, method="POST"), timeout=120) as qresp:
        res = json.loads(qresp.read().decode())
except urllib.error.HTTPError as e:
    print(json.dumps({"stage": "video-qc", "code": e.code, "body": e.read().decode()[:500]}))
    sys.exit(0)

jid = res.get("id")
st = res.get("status") or res.get("state")
if jid and st not in ("completed", "succeeded", "failed"):
    for _ in range(40):
        time.sleep(2.5)
        with urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/video-qc/{jid}", headers=hdrs), timeout=30) as gr:
            res = json.loads(gr.read().decode())
        if (res.get("status") or res.get("state")) in ("completed", "succeeded", "failed"):
            break
print(json.dumps({"ok": True, "result": res}))
"""


def reroll(out_wav: Path, text: str) -> None:
    b64_py = base64.b64encode(REMOTE_SPEECH_PY.encode("utf-8")).decode("ascii")
    rc = f"python3 -c \"import base64; exec(base64.b64decode('{b64_py}').decode())\""
    r = subprocess.run(
        ["ssh", f"root@{VPS_HOST}", rc],
        input=json.dumps({"input": text, "voice": "vx_st_kero", "style": "serious", "response_format": "mp3"}).encode(),
        capture_output=True,
        timeout=120,
        check=True,
    )
    mp3 = out_wav.with_suffix(".mp3")
    mp3.write_bytes(r.stdout)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(out_wav)], check=True)
    dur = round(sf.info(str(out_wav)).duration, 3)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(str(out_wav), word_timestamps=True)
    words, txt = [], []
    for s in segs:
        txt.append(s.text.strip())
        for wd in s.words or []:
            words.append({"word": wd.word.strip(), "start": round(float(wd.start), 3), "end": round(float(wd.end), 3)})
    t_str = " ".join(txt).strip()
    print(f"[REROLL OK] {out_wav.name} ({dur:.2f}s): {t_str}", flush=True)
    mp = out_wav.parent / "vo_manifest.json"
    man = json.loads(mp.read_text(encoding="utf-8"))
    man[out_wav.stem] = {"dur": dur, "wav": str(out_wav), "text": t_str, "words": words}
    mp.write_text(json.dumps(man, indent=2), encoding="utf-8")


def main() -> None:
    reroll(
        SONG_AUDIO / "sg_05_closer.wav",
        "Zero Content ID claims. Refine, extend, and mix on the same key as your video and voice. Tube API Music. Live now at Tube API dot I O.",
    )
    reroll(
        QC_AUDIO / "fa_04_batch.wav",
        "Screen up to fifty videos in a single batch with deterministic pass, revise, or reject JSON built for REST pipelines and automated workflows.",
    )

    # Also run REAL live POST /v1/video-qc
    QC_LIVE.mkdir(parents=True, exist_ok=True)
    sample_mp4 = Path(r"C:\Projekte\marketing-video-forge\campaigns\nb3-studio-launch\omni_clips\d01_sam_3am.mp4")
    b64_py = base64.b64encode(REMOTE_QC_PY.encode("utf-8")).decode("ascii")
    rc = f"python3 -c \"import base64; exec(base64.b64decode('{b64_py}').decode())\""
    r = subprocess.run(
        ["ssh", f"root@{VPS_HOST}", rc],
        input=json.dumps({"video_b64": base64.b64encode(sample_mp4.read_bytes()).decode("ascii")}),
        text=True,
        capture_output=True,
        timeout=180,
    )
    print("LIVE QC STDOUT:", r.stdout[:900], flush=True)
    if r.stdout.strip().startswith("{"):
        (QC_LIVE / "real_qc_report.json").write_text(r.stdout, encoding="utf-8")


if __name__ == "__main__":
    main()
