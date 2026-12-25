"""Расшифровка речи с таймкодом каждого слова.
python transcribe.py <видео или аудио> [--model medium] [--lang ru]
Результат: _временное/<имя>/words.json и пронумерованный текст в терминале."""
import argparse
import wave

import numpy as np
from common import run, save, workdir

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("--model", default="medium", help="small быстрее, medium точнее")
ap.add_argument("--lang", default="ru")
a = ap.parse_args()

from faster_whisper import WhisperModel

d = workdir(a.src)
wav = d / "voice.wav"
run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-vn", "-ac", "1", "-ar", "16000", wav])

# WAV читаем сами: свежий PyAV несовместим с декодером внутри faster-whisper
with wave.open(str(wav)) as wf:
    audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768

model = WhisperModel(a.model, device="cpu", compute_type="int8")
segments, _ = model.transcribe(audio, language=a.lang, word_timestamps=True, vad_filter=True)
words = []
for w in (w for s in segments for w in s.words if w.word.strip()):
    text = w.word.strip()
    if words and len(text) > 1 and text[0] == "-":    # «бизнес» + «-леди» = одно слово
        words[-1]["w"] += text
        words[-1]["e"] = round(w.end, 3)
    else:
        words.append({"w": text, "s": round(w.start, 3), "e": round(w.end, 3)})
save(d / "words.json", words)

line = []
for i, w in enumerate(words):
    line.append(f"[{i}]{w['w']}")
    if w["w"][-1] in ".!?" or len(line) >= 12:
        print(f"{words[i - len(line) + 1]['s']:7.2f}  " + " ".join(line))
        line = []
if line:
    print(" ".join(line))
print(f"\n{len(words)} слов -> {d / 'words.json'}")
