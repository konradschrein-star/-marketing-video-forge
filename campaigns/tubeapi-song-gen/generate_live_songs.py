"""Download existing full vocal song (mus_b4c0482fe3921a11708317d0) + split its 4 real TubeAPI stems,
and generate song02_lofi_beat, song03_orchestral_score, and qc_launch_bed via live TubeAPI /v1/music/*.
"""
from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path
from typing import Any

VPS_HOST = "65.108.6.149"
SONG_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-song-gen\audio")
QC_AUDIO_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\tubeapi-footage-analysis\audio")

REMOTE_SONG_PY = r"""
import glob, json, os, sys, time, urllib.error, urllib.request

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

def unwrap(obj):
    return obj.get("data") if isinstance(obj, dict) and isinstance(obj.get("data"), dict) else obj

def poll_job(gw, hdrs, jid):
    job = {}
    for _ in range(120):
        with urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/music/jobs/{jid}", headers=hdrs), timeout=30) as jr:
            job = unwrap(json.loads(jr.read().decode()))
        st = job.get("state") or job.get("status")
        if st in ("succeeded", "completed", "failed", "canceled"):
            return job
        time.sleep(2.5)
    return job

req = json.loads(sys.stdin.buffer.read().decode("utf-8"))
tok, gw = get_tok(), get_gw()
hdrs = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "User-Agent": "TubeAPI-Campaign/1.0"}
tmp_dir = "/tmp/nb3_music_dl"
os.makedirs(tmp_dir, exist_ok=True)

jid = req.get("existing_id")
if jid:
    job = poll_job(gw, hdrs, jid)
else:
    r = urllib.request.Request(f"{gw}/v1/music/generate", data=json.dumps(req["spec"]).encode(), headers=hdrs, method="POST")
    with urllib.request.urlopen(r, timeout=60) as resp:
        job = unwrap(json.loads(resp.read().decode()))
    jid = job.get("id")
    st = job.get("state") or job.get("status")
    if st not in ("succeeded", "completed", "failed", "canceled"):
        job = poll_job(gw, hdrs, jid)

st = job.get("state") or job.get("status")
if st not in ("succeeded", "completed"):
    print(json.dumps({"error": "job_failed", "job": job}))
    sys.exit(0)

aurl = job.get("audio_url") or f"/v1/music/jobs/{jid}/audio"
if aurl.startswith("/"):
    aurl = gw + aurl
out_remote = f"{tmp_dir}/{req['tag']}.audio"
with urllib.request.urlopen(urllib.request.Request(aurl, headers=hdrs), timeout=90) as ar:
    ab = ar.read()
open(out_remote, "wb").write(ab)

stem_files = {}
stems_err = None
if req.get("split_stems"):
    try:
        sr = urllib.request.Request(
            f"{gw}/v1/music/jobs/{jid}/stems",
            data=json.dumps({"stems": ["vocals", "drums", "bass", "instrumental"]}).encode(),
            headers=hdrs,
            method="POST",
        )
        with urllib.request.urlopen(sr, timeout=60) as sresp:
            sjob = unwrap(json.loads(sresp.read().decode()))
        sjid = sjob.get("id")
        sjob = poll_job(gw, hdrs, sjid)
        if (sjob.get("state") or sjob.get("status")) in ("succeeded", "completed"):
            for sname in ("vocals", "drums", "bass", "instrumental"):
                try:
                    with urllib.request.urlopen(urllib.request.Request(f"{gw}/v1/music/jobs/{sjid}/audio?stem={sname}", headers=hdrs), timeout=90) as sar:
                        sp = f"{tmp_dir}/{req['tag']}_stem_{sname}.audio"
                        open(sp, "wb").write(sar.read())
                        stem_files[sname] = sp
                except Exception as se:
                    stems_err = f"{sname}: {se}"
        else:
            stems_err = f"stems_state={sjob.get('state')} err={sjob.get('error_message')}"
    except urllib.error.HTTPError as he:
        stems_err = f"HTTP {he.code}: {he.read().decode()[:300]}"
    except Exception as se:
        stems_err = str(se)

print(json.dumps({
    "ok": True,
    "id": jid,
    "remote_path": out_remote,
    "bytes": len(ab),
    "job_meta": job,
    "stem_files": stem_files,
    "stems_err": stems_err,
}))
"""


def fetch_or_gen_music(
    tag: str,
    out_wav: Path,
    spec: dict[str, Any] | None = None,
    existing_id: str | None = None,
    split_stems: bool = False,
) -> dict[str, Any]:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    if out_wav.exists() and out_wav.stat().st_size > 20000 and (not split_stems or (out_wav.parent / "stems" / "vocals.wav").exists()):
        print(f"[SKIP] {out_wav.name}", flush=True)
        return {"skipped": True}

    b64_py = base64.b64encode(REMOTE_SONG_PY.encode("utf-8")).decode("ascii")
    rc = f"python3 -c \"import base64; exec(base64.b64decode('{b64_py}').decode())\""
    payload = {"tag": tag, "spec": spec, "existing_id": existing_id, "split_stems": split_stems}
    r = subprocess.run(["ssh", f"root@{VPS_HOST}", rc], input=json.dumps(payload), text=True, capture_output=True, timeout=420)
    if r.returncode != 0:
        raise RuntimeError(f"SSH err ({tag}): {r.stderr[:500]}")
    res = json.loads(r.stdout)
    if not res.get("ok"):
        raise RuntimeError(f"Music gen failed ({tag}): {res}")

    raw_local = out_wav.with_suffix(".raw")
    subprocess.run(["scp", "-q", f"root@{VPS_HOST}:{res['remote_path']}", str(raw_local)], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_local), "-ar", "48000", "-ac", "2", str(out_wav)], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out_wav), "-b:a", "192k", str(out_wav.with_suffix(".mp3"))], check=True)
    raw_local.unlink(missing_ok=True)

    stems_saved: list[str] = []
    if res.get("stem_files"):
        st_dir = out_wav.parent / "stems"
        st_dir.mkdir(parents=True, exist_ok=True)
        for sname, rpath in res["stem_files"].items():
            sraw = st_dir / f"{sname}.raw"
            swav = st_dir / f"{sname}.wav"
            subprocess.run(["scp", "-q", f"root@{VPS_HOST}:{rpath}", str(sraw)], check=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(sraw), "-ar", "48000", "-ac", "2", str(swav)], check=True)
            sraw.unlink(missing_ok=True)
            stems_saved.append(sname)

    meta = res["job_meta"]
    print(
        f"[OK] {out_wav.name} | id={res['id']} | dur={meta.get('duration_seconds')}s | stems={stems_saved} | stems_err={res.get('stems_err')}",
        flush=True,
    )
    return {"id": res["id"], "meta": meta, "stems": stems_saved, "stems_err": res.get("stems_err")}


def main() -> None:
    SONG_DIR.mkdir(parents=True, exist_ok=True)
    QC_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Reuse already-generated 161.25s FULL VOCAL SONG + split its 4 real TubeAPI stems!
    m1 = fetch_or_gen_music(
        tag="song01",
        out_wav=SONG_DIR / "song01_vocal_anthem.wav",
        existing_id="mus_b4c0482fe3921a11708317d0",
        split_stems=True,
    )

    # 2. LIVE LO-FI / CHILL HIP-HOP BEAT (82 BPM)
    m2 = fetch_or_gen_music(
        tag="song02",
        out_wav=SONG_DIR / "song02_lofi_beat.wav",
        spec={
            "mode": "instrumental_bed",
            "instrumental": True,
            "genre": "Lo-Fi Hip-Hop",
            "mood": "Warm, midnight studio, head-nodding groove",
            "bpm": 82,
            "duration_seconds": 30,
            "prompt": "Warm dusty Rhodes electric piano chords, crisp boom-bap rimshot and punchy kick drum groove, deep smooth sub-bass, subtle vinyl crackle, late-night Tokyo creative studio vibe",
        },
    )

    # 3. LIVE CINEMATIC DOCUMENTARY ORCHESTRAL SCORE (88 BPM)
    m3 = fetch_or_gen_music(
        tag="song03",
        out_wav=SONG_DIR / "song03_orchestral_score.wav",
        spec={
            "mode": "instrumental_bed",
            "instrumental": True,
            "genre": "Cinematic Orchestral",
            "mood": "Noble, dramatic, widescreen",
            "bpm": 88,
            "duration_seconds": 30,
            "prompt": "Widescreen theatrical documentary score with deep pulsing cellos, soaring violin melody, warm French horn swells, resonant orchestral percussion building to a goosebump-inducing climax",
        },
    )

    # 4. LIVE PRECISION ELECTRONIC SCORE FOR FOOTAGE ANALYSIS LAUNCH VIDEO
    m4 = fetch_or_gen_music(
        tag="qc_bed",
        out_wav=QC_AUDIO_DIR / "qc_launch_bed.wav",
        spec={
            "mode": "instrumental_bed",
            "instrumental": True,
            "genre": "Minimal Precision Electronic",
            "mood": "Sharp, intelligent, modern Apple keynote",
            "bpm": 116,
            "duration_seconds": 45,
            "prompt": "Precision minimalist modern tech launch soundtrack with crisp plucked analog arpeggios, clean sub-bass pulse, tactile micro-percussion ticks, rising harmonic chord lift around the midpoint, wide clean midrange pocket for narration",
        },
    )

    (SONG_DIR / "songs_meta.json").write_text(
        json.dumps({"song01": m1, "song02": m2, "song03": m3, "qc_bed": m4}, indent=2),
        encoding="utf-8",
    )
    print("ALL 4 LIVE TUBEAPI SONGS & STEMS READY!", flush=True)


if __name__ == "__main__":
    main()
