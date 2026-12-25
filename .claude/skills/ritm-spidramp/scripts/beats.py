"""Реальные удары трека: бочка (30-150 Гц), хлопок или малый (1.5-5 кГц), темп и громкость по секундам.
python beats.py <трек>
Результат: _временное/<имя>/beats.json. Резать по ударам отсюда, а не по ровной сетке BPM."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "montazh-reels" / "scripts"))
import librosa
import numpy as np
from common import run, save, workdir

ap = argparse.ArgumentParser()
ap.add_argument("music")
ap.add_argument("--strong", type=float, default=0.8, help="порог сильного удара, 0-1")
a = ap.parse_args()

HOP, SR = 128, 22050
d = workdir(a.music)
run(["ffmpeg", "-v", "error", "-y", "-i", a.music, "-ac", "1", "-ar", SR, d / "music.wav"])
y, _ = librosa.load(str(d / "music.wav"), sr=SR)
S = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP))
freq = librosa.fft_frequencies(sr=SR, n_fft=2048)
t = librosa.frames_to_time(np.arange(S.shape[1]), sr=SR, hop_length=HOP)


def hits(lo, hi):
    e = np.log1p(S[(freq >= lo) & (freq < hi)].sum(0))
    x = np.maximum(0, np.diff(e, prepend=e[0]))
    x = x / (np.percentile(x, 99.5) + 1e-9)
    p = librosa.util.peak_pick(x, pre_max=8, post_max=8, pre_avg=20, post_avg=20, delta=0.25, wait=20)
    return [{"t": round(float(t[i]), 3), "force": round(min(1.0, float(x[i])), 2)} for i in p]


kick, snare = hits(30, 150), hits(1500, 5000)
tempo = float(np.atleast_1d(librosa.feature.tempo(y=y, sr=SR))[0])
rms = [round(float(20 * np.log10(np.sqrt(np.mean(y[i:i + SR] ** 2)) + 1e-6)), 1) for i in range(0, len(y), SR)]
save(d / "beats.json", {"tempo": round(tempo, 1), "kick": kick, "snare": snare, "rms_db_per_second": rms})

strong = [h["t"] for h in kick if h["force"] >= a.strong]
print(f"Темп около {tempo:.0f} BPM, бочек {len(kick)} (сильных {len(strong)}), хлопков {len(snare)}")
print("Сильные бочки, с:", strong[:40])
print("Громкость по секундам, дБ:", rms)
print(d / "beats.json")
