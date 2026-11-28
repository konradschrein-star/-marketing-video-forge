"""Beat grid + energy map of a track -> beats.json (beat times, downbeats, per-second RMS, onset peaks)."""
import json, sys
import numpy as np, librosa
path, out = sys.argv[1], sys.argv[2]
y, sr = librosa.load(path, sr=22050, mono=True)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")
onset_env = librosa.onset.onset_strength(y=y, sr=sr)
times = librosa.times_like(onset_env, sr=sr)
rms = librosa.feature.rms(y=y)[0]; rt = librosa.times_like(rms, sr=sr)
per_sec = [float(np.mean(rms[(rt >= s) & (rt < s + 1)])) for s in range(int(len(y) / sr))]
# low-band (kick) energy per beat
S = np.abs(librosa.stft(y)); freqs = librosa.fft_frequencies(sr=sr)
low = S[freqs < 150].sum(axis=0); st = librosa.times_like(low, sr=sr)
kick = [float(low[np.argmin(np.abs(st - b))]) for b in beats]
peaks = librosa.util.peak_pick(onset_env, pre_max=10, post_max=10, pre_avg=20, post_avg=20, delta=0.5, wait=10)
json.dump({"tempo": float(np.atleast_1d(tempo)[0]), "beats": [round(float(b), 3) for b in beats],
           "kick_per_beat": [round(k / max(kick), 3) for k in kick],
           "rms_per_second": [round(v / max(per_sec), 3) for v in per_sec],
           "onset_peaks": [round(float(times[p]), 3) for p in peaks]}, open(out, "w"), indent=1)
print("tempo", tempo, "beats", len(beats))
print("rms/sec:", " ".join(f"{i}:{v/max(per_sec):.2f}" for i, v in enumerate(per_sec)))
