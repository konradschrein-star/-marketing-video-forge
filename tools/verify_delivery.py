"""L0 Deterministic Verifier for marketing-video-forge deliverables.
Checks codec, resolution, fps, pix_fmt, AAC audio, EBU R128 loudness (~ -14 LUFS), +faststart,
and builds an 8-frame visual QA contact sheet for human/agent inspection.
"""
import json, os, re, subprocess, sys
from pathlib import Path

def verify_mp4(mp4_path: Path, qa_dir: Path, timestamps: list[tuple[str, float]]):
    qa_dir.mkdir(parents=True, exist_ok=True)
    pr = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,bit_rate,channels,sample_rate",
        "-of", "json", str(mp4_path)
    ]).decode()
    d = json.loads(pr)
    vol = subprocess.run(
        ["ffmpeg", "-i", str(mp4_path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        capture_output=True, text=True
    ).stderr
    m_i = re.search(r"I:\s*([-\d.]+)\s*LUFS", vol)
    with open(mp4_path, "rb") as fh:
        faststart = b"moov" in fh.read(131072)

    tag = mp4_path.stem
    frames = []
    for label, ts in timestamps:
        out_jpg = qa_dir / f"{tag}_{label}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", "-q:v", "2", str(out_jpg)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        frames.append(out_jpg)

    cols = 4 if len(frames) >= 8 else max(1, len(frames))
    inputs = []
    for fp in frames:
        inputs.extend(["-i", str(fp)])
    scale = ";".join(f"[{i}:v]scale=540:540[v{i}]" for i in range(len(frames)))
    labels = "".join(f"[v{i}]" for i in range(len(frames)))
    layout = "|".join(f"{(i % cols) * 540}_{(i // cols) * 540}" for i in range(len(frames)))
    sheet = qa_dir / f"{tag}_sheet.jpg"
    subprocess.run([
        "ffmpeg", "-y", *inputs,
        "-filter_complex", f"{scale};{labels}xstack=inputs={len(frames)}:layout={layout}",
        "-q:v", "2", str(sheet)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return {
        "file": str(mp4_path),
        "size_mb": round(int(d["format"]["size"]) / 1e6, 2),
        "duration_s": round(float(d["format"]["duration"]), 2),
        "lufs": float(m_i.group(1)) if m_i else None,
        "faststart": faststart,
        "streams": d["streams"],
        "sheet": str(sheet),
    }

if __name__ == "__main__":
    p = Path(sys.argv[1])
    qa = Path(sys.argv[2])
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode().strip())
    stamps = [(f"f{i+1:02d}", max(0.05, min(dur - 0.1, dur * (i + 0.5) / 8.0))) for i in range(8)]
    print(json.dumps(verify_mp4(p, qa, stamps), indent=2))
