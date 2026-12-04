"""Inspect non-vocal stems of both reference videos + extract clean aura-drop bed for Video 07."""
from __future__ import annotations

import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from demucs.apply import apply_model
from demucs.pretrained import get_model

UPLOADS = Path(r"C:\Users\konra\.gemini\antigravity-cli\brain\0a4d3e88-b5d0-4fe4-af6c-150032dc5bb3\.user_uploaded")
OUT_DIR = Path(r"C:\Projekte\marketing-video-forge\campaigns\uploader-free-launch\viral_omni\audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def extract_pcm(mp4: Path, sr: int = 44100) -> np.ndarray:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(mp4), "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
        stderr=subprocess.DEVNULL,
    )
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def main() -> None:
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Loading htdemucs on {device}...", flush=True)
    model = get_model("htdemucs").to(device)
    model.eval()
    sr = model.samplerate
    voc_idx = model.sources.index("vocals")

    for label, fn in [
        ("ref_A_aura_ai", "uploaded_media_0_1796348167509.mp4"),
        ("ref_B_reality_drama", "uploaded_media_0_1796348221827.mp4"),
    ]:
        src = UPLOADS / fn
        stereo = extract_pcm(src, sr=sr)
        wav = torch.from_numpy(stereo.T.copy()).unsqueeze(0).to(device)
        ref = wav.mean(dim=1, keepdim=True)
        std = ref.std(dim=-1, keepdim=True) + 1e-8
        wav_norm = (wav - ref.mean(dim=-1, keepdim=True)) / std
        with torch.no_grad():
            sources = apply_model(model, wav_norm, shifts=1, split=True, overlap=0.25, progress=False)
        voc = (sources[0, voc_idx] * std[0] + ref.mean(dim=-1)[0]).cpu().numpy().T
        no_voc = stereo - voc
        voc_rms = float(np.sqrt(np.mean(voc ** 2)))
        bg_rms = float(np.sqrt(np.mean(no_voc ** 2)))
        print(f"{label}: voc_rms={voc_rms:.4f}, no_voc_rms={bg_rms:.4f}, ratio={bg_rms/(voc_rms+1e-9):.2f}")
        if label == "ref_A_aura_ai":
            # Save 48kHz stereo instrumental bed for Video 07!
            tmp44 = OUT_DIR / "aura_ref_inst_44k.wav"
            out48 = OUT_DIR / "aura_drop_bed_48k.wav"
            sf.write(str(tmp44), np.clip(no_voc, -0.99, 0.99), sr, subtype="PCM_24")
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(tmp44), "-ar", "48000", "-ac", "2", str(out48)],
                check=True,
            )
            tmp44.unlink(missing_ok=True)
            print(f"  -> Saved clean 48kHz aura drop bed: {out48}")


if __name__ == "__main__":
    main()
