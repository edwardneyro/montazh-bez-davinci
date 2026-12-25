"""Проверка ролика: лист кадров с рамкой safe zone, формат и громкость.
python check.py <ролик.mp4> [--at 0.5,2,7.4]   (без --at - 8 кадров равномерно)
Результат: _временное/<имя>/check.jpg"""
import argparse
import io
import re
import subprocess
from PIL import Image, ImageDraw
from common import SAFE, duration, probe, run, workdir

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--at", default="")
a = ap.parse_args()

dur = duration(a.video)
times = [float(x) for x in a.at.split(",") if x] or [dur * (i + 0.5) / 8 for i in range(8)]
v = next(s for s in probe(a.video)["streams"] if s["codec_type"] == "video")
print(f"{v['width']}x{v['height']}, {v['r_frame_rate']} fps, {v['codec_name']}, {dur:.2f} с")

thumbs = []
for t in times:
    r = run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1",
             "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    if not r.stdout:
        print(f"Нет кадра на {t:.2f} с")
        continue
    im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
    dr = ImageDraw.Draw(im)
    dr.rectangle(SAFE, outline=(255, 0, 80), width=5)
    dr.text((20, 20), f"{t:.2f}", fill=(255, 0, 80), font_size=70)
    thumbs.append(im.resize((360, 640), Image.LANCZOS))
cols = min(4, len(thumbs))
sheet = Image.new("RGB", (cols * 366, -(-len(thumbs) // cols) * 646), (30, 30, 30))
for i, im in enumerate(thumbs):
    sheet.paste(im, (i % cols * 366, i // cols * 646))
out = workdir(a.video) / "check.jpg"
sheet.save(out, quality=88)

r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-af", "ebur128=peak=true",
                    "-vn", "-f", "null", "-"], capture_output=True)
log = r.stderr.decode("utf-8", "replace")
lufs, peak = re.findall(r"I:\s+(-?[\d.]+) LUFS", log), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)
if lufs and peak:
    print(f"Громкость {lufs[-1]} LUFS (цель -14), пик {peak[-1]} dBFS (не выше -1)")
print(f"Кадры: {out}")
