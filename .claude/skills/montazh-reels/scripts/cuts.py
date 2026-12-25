"""Список кусков, которые остаются в ролике: паузы и оговорки вырезаны.
python cuts.py <words.json> [--gap 0.35] [--drop 12-15,40]
--drop: номера слов из transcribe.py, которые надо выкинуть (оговорки, повторы).
Результат: cuts.json рядом с words.json, кадры при 25 fps, конец куска не включается."""
import argparse
from pathlib import Path
from common import FPS, load, save

ap = argparse.ArgumentParser()
ap.add_argument("words")
ap.add_argument("--gap", type=float, default=0.35, help="пауза длиннее этого вырезается, с")
ap.add_argument("--before", type=float, default=0.08, help="запас перед словом, с")
ap.add_argument("--after", type=float, default=0.12, help="запас после слова, с")
ap.add_argument("--drop", default="")
a = ap.parse_args()

words = load(a.words)
drop = set()
for part in filter(None, a.drop.split(",")):
    lo, _, hi = part.partition("-")
    drop.update(range(int(lo), int(hi or lo) + 1))

groups = []
for i in range(len(words)):
    if i in drop:
        continue
    if groups and groups[-1][-1] == i - 1 and words[i]["s"] - words[i - 1]["e"] <= a.gap:
        groups[-1].append(i)
    else:
        groups.append([i])

cuts = []
for g in groups:
    first, last = g[0], g[-1]
    s = words[first]["s"] - a.before
    e = words[last]["e"] + a.after
    if first > 0:
        s = max(s, words[first - 1]["e"])            # не захватить хвост соседнего слова
    if last + 1 < len(words):
        e = min(e, words[last + 1]["s"])
    fs, fe = max(0, round(s * FPS)), round(e * FPS)
    if cuts:
        fs = max(fs, cuts[-1]["end"])
    if fe > fs:
        cuts.append({"start": fs, "end": fe, "text": " ".join(words[i]["w"] for i in g)})

out = Path(a.words).with_name("cuts.json")
save(out, cuts)
t = 0
for c in cuts:
    n = c["end"] - c["start"]
    print(f"{t / FPS:6.2f} с  ({n / FPS:4.2f} с)  {c['text']}")
    t += n
print(f"\n{len(cuts)} кусков, итог {t / FPS:.1f} с -> {out}")
