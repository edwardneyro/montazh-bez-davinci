"""Крупный титр с прозрачным фоном (ProRes 4444) для build.py --overlay или для CapCut.
python title.py --line "КАК Я НАЧАЛ@0" --line "БИЗНЕС@0.5@yellow" --dur 2.4 --out _временное/titr.mov
--line: текст@секунда появления[@yellow]. Каждая строка появляется на своём слове.
Появление: растёт только прозрачность, 4 кадра; в конце титр гаснет за 3 кадра. Тень мягкая, обводки нет."""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "montazh-reels" / "scripts"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from common import FPS, H, MAX_W, SAFE, W, WHITE, YELLOW, find_font, new_path

FADE_IN, FADE_OUT = 4, 3

ap = argparse.ArgumentParser()
ap.add_argument("--line", action="append", required=True)
ap.add_argument("--dur", type=float, required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--font", default="DelaGothicOne-Regular.ttf")
ap.add_argument("--size", type=int, default=190, help="предельный кегль, широкие строки уменьшатся сами")
ap.add_argument("--y", type=int, default=1120, help="центр блока по высоте; 1120 обычно ниже лица")
ap.add_argument("--gap", type=int, default=26)
a = ap.parse_args()

path = find_font(a.font)
rows = []
for item in a.line:
    parts = item.split("@")
    text, at = parts[0], float(parts[1]) if len(parts) > 1 else 0.0
    color = YELLOW if parts[2:] == ["yellow"] else WHITE
    size = a.size
    while ImageFont.truetype(path, size).getlength(text) > MAX_W:
        size -= 2
    font = ImageFont.truetype(path, size)
    x0, y0, x1, y1 = font.getbbox(text)
    rows.append((text, round(at * FPS), color, font, (x0, y0, x1, y1)))

height = sum(r[4][3] - r[4][1] for r in rows) + a.gap * (len(rows) - 1)
y = a.y - height / 2
if y < SAFE[1] or y + height > SAFE[3]:
    sys.exit(f"Титр выходит за safe zone: y {y:.0f}-{y + height:.0f}, можно {SAFE[1]}-{SAFE[3]}")

layers = []
for text, k0, color, font, (x0, y0, x1, y1) in rows:
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).text((W / 2 - (x0 + x1) / 2, y - y0), text, font=font, fill=255)
    y += y1 - y0 + a.gap
    glyph = np.asarray(m, np.float32) / 255
    wide = np.asarray(m.filter(ImageFilter.GaussianBlur(34)), np.float32) / 255 * 0.45
    near = np.asarray(m.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255 * 0.35
    layers.append((k0, np.array(color, np.float32) / 255, glyph, np.maximum(wide, np.roll(near, 6, 0))))


def frame(k, total):
    """Прямая альфа; складываем премультиплаем, иначе проявляющиеся буквы темнеют."""
    rgb, alpha = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    on = [(min(1, (k - k0 + 1) / FADE_IN), c, g, s) for k0, c, g, s in layers if k >= k0]
    for o, _, _, s in on:
        alpha = alpha + s * o * (1 - alpha)
    for o, c, g, _ in on:
        m = g * o
        rgb = rgb * (1 - m[..., None]) + c * m[..., None]
        alpha = m + alpha * (1 - m)
    rgb = rgb / np.maximum(alpha, 1e-6)[..., None]
    alpha = alpha * min(1, (total - k) / (FADE_OUT + 1))
    return (np.dstack([rgb, alpha]).clip(0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


total = round(a.dur * FPS)
out = new_path(a.out)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444",
                      "-pix_fmt", "yuva444p10le", str(out)], stdin=subprocess.PIPE)
for k in range(total):
    p.stdin.write(frame(k, total))
p.stdin.close()
if p.wait():
    sys.exit("ffmpeg не смог записать титр")
print(f"Титр: {out}  ({total / FPS:.2f} с)")
