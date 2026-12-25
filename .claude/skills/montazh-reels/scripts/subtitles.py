"""Субтитры по 1-3 слова: Montserrat ExtraBold, белый и жёлтый, мягкая тень, БЕЗ обводки.
python subtitles.py <words.json> <cuts.json> [--yellow "бизнес,деньги"] [--hide 0-2.4]
--yellow: ключевые слова, каждое выйдет отдельной жёлтой плашкой.
--hide: отрезки готового ролика (с), где на экране крупный титр и субтитры не нужны.
Результат: subs.ass (для build.py) и subs.srt (для CapCut и соцсетей)."""
import argparse
from pathlib import Path
from PIL import ImageFont
from common import FPS, H, MAX_W, W, find_font, load

SIZE, Y = 96, 1344

ap = argparse.ArgumentParser()
ap.add_argument("words")
ap.add_argument("cuts")
ap.add_argument("--yellow", default="")
ap.add_argument("--hide", default="")
ap.add_argument("--chars", type=int, default=16, help="предел букв на плашку")
a = ap.parse_args()

norm = lambda s: s.lower().strip(" .,!?:;«»\"()-–—…").replace("ё", "е")
yellow = {norm(x) for x in a.yellow.split(",") if x.strip()}
hide = [tuple(map(float, x.split("-"))) for x in a.hide.split(",") if x.strip()]
font = ImageFont.truetype(find_font("Montserrat-ExtraBold.ttf"), SIZE)

# слова в таймкодах готового ролика
timed, offset = [], 0
words = load(a.words)
for n, c in enumerate(load(a.cuts)):
    s0, e0 = c["start"] / FPS, c["end"] / FPS
    for w in words:
        if s0 <= (w["s"] + w["e"]) / 2 < e0:
            timed.append({"w": w["w"], "cut": n, "s": offset + max(w["s"], s0) - s0,
                          "e": offset + min(w["e"], e0) - s0})
    offset += e0 - s0

groups = []
for w in timed:
    key = norm(w["w"]) in yellow
    g = groups[-1] if groups else None
    if (g and not key and not g["key"] and len(g["words"]) < 3 and g["cut"] == w["cut"]
            and w["s"] - g["e"] < 0.4 and g["words"][-1][-1] not in ".,!?:;…"
            and len(" ".join(g["words"] + [w["w"]])) <= a.chars):
        g["words"].append(w["w"])
        g["e"] = w["e"]
    else:
        groups.append({"words": [w["w"]], "s": w["s"], "e": w["e"], "key": key, "cut": w["cut"]})
for i, g in enumerate(groups):                       # плашка держится до следующей, если пауза короткая
    nxt = groups[i + 1]["s"] if i + 1 < len(groups) else offset
    g["e"] = nxt if nxt - g["e"] < 0.4 else g["e"] + 0.2
groups = [g for g in groups if not any(s < g["e"] and g["s"] < e for s, e in hide)]


def ts(t, sep="."):
    ms = max(0, round(t * 1000))
    h, m, s, ms = ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000
    return f"{h}:{m:02}:{s:02}.{ms // 10:02}" if sep == "." else f"{h:02}:{m:02}:{s:02},{ms:03}"


head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Montserrat ExtraBold,{SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ass, srt = [], []
for i, g in enumerate(groups, 1):
    plain = " ".join(g["words"])
    text = plain.strip(" .,:;…").replace("{", "(").replace("}", ")")
    size = min(SIZE, int(SIZE * MAX_W / 1.08 / max(1, font.getlength(text))))   # запас под «поп»
    size = round(size * 1.219)                       # libass считает кегль по высоте строки, а не по em
    pop = r"\fscx70\fscy70\t(0,120,\fscx108\fscy108)\t(120,240,\fscx100\fscy100)"
    t0, t1 = ts(g["s"]), ts(g["e"])
    color = r"\c&H00D9FF&" if g["key"] else r"\c&HFFFFFF&"
    # тень - отдельный размытый слой: обводки у букв нет
    ass.append(rf"Dialogue: 0,{t0},{t1},Sub,,0,0,0,,{{\pos({W // 2},{Y + 6})\fs{size}\blur10\c&H000000&\alpha&H50&{pop}}}{text}")
    ass.append(rf"Dialogue: 1,{t0},{t1},Sub,,0,0,0,,{{\pos({W // 2},{Y})\fs{size}{color}{pop}}}{text}")
    srt.append(f"{i}\n{ts(g['s'], ',')} --> {ts(g['e'], ',')}\n{plain}\n")

d = Path(a.cuts).parent
(d / "subs.ass").write_text(head + "\n".join(ass) + "\n", encoding="utf-8")
(d / "subs.srt").write_text("\n".join(srt), encoding="utf-8")
print(f"{len(groups)} плашек, жёлтых {sum(g['key'] for g in groups)} -> {d / 'subs.ass'}, {d / 'subs.srt'}")
missing = yellow - {norm(w["w"]) for w in timed}
if missing:
    print("Не нашёл в речи:", ", ".join(sorted(missing)))
