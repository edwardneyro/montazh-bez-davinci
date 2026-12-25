"""Сборка готового MP4: 1080x1920, 25 fps, H.264, звук -14 LUFS.
python build.py <видео> <cuts.json> --out "Готовое/ролик.mp4"
  [--subs subs.ass]            субтитры
  [--overlay titr.mov@0]       титр с альфой, начиная с секунды (можно несколько)
  [--music трек.mp3] [--music-db -18] [--music-from 12.5]   музыка сама приглушается под голос
  [--sfx whoosh.wav@2.4@-6]    звук: файл@секунда@дБ (можно несколько)
  [--punch 1.12]               чётные куски крупнее: прячет склейки одного дубля (1 = выключить)
  [--face-x 0.5] [--eyes-y 0.38]  где лицо в горизонтальном исходнике и на какой высоте глаза
  [--lut look.cube]            LUT на исходник
  [--preview]                  быстрый черновик
Готовые файлы не перезаписываются: получится имя _v2, _v3..."""
import argparse
import shutil
from pathlib import Path
from common import FPS, H, W, duration, has_audio, load, new_path, run, workdir

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("cuts")
ap.add_argument("--out", required=True)
ap.add_argument("--subs")
ap.add_argument("--overlay", action="append", default=[])
ap.add_argument("--music")
ap.add_argument("--music-db", type=float, default=-18)
ap.add_argument("--music-from", type=float, default=0)
ap.add_argument("--sfx", action="append", default=[])
ap.add_argument("--punch", type=float, default=1.12)
ap.add_argument("--face-x", type=float, default=0.5)
ap.add_argument("--eyes-y", type=float, default=0.38)
ap.add_argument("--lut")
ap.add_argument("--preview", action="store_true")
a = ap.parse_args()

if not has_audio(a.video):
    raise SystemExit("В видео нет звука: сборка идёт по голосу.")
cuts = load(a.cuts)
if any(y["start"] < x["end"] for x, y in zip(cuts, cuts[1:])):
    raise SystemExit("Куски в cuts.json должны идти по порядку исходника и не пересекаться.")
total = sum(c["end"] - c["start"] for c in cuts) / FPS
d = workdir(a.video)
src = lambda p: str(Path(p).resolve())
inputs, count = ["-i", src(a.video)], 1


def add_input(*args):
    global count
    inputs.extend(args)
    count += 1
    return count - 1


# --- картинка
f = []
sel = "+".join(f"between(n,{c['start']},{c['end'] - 1})" for c in cuts)
chain = f"[0:v]fps={FPS},select='{sel}',setpts=N/{FPS}/TB"
if a.lut:
    shutil.copyfile(a.lut, d / "look.cube")          # имя без двоеточий и кириллицы для фильтра
    chain += ",lut3d=look.cube"
chain += (f",scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={W}:{H}:x='min(max(iw*{a.face_x}-{W / 2},0),iw-{W})',setsar=1,format=yuv420p")
odd, pos = [], 0
for i, c in enumerate(cuts):
    n = c["end"] - c["start"]
    if i % 2:
        odd.append(f"between(n,{pos},{pos + n - 1})")
    pos += n
if a.punch > 1 and odd:
    zw, zh = round(W * a.punch / 2) * 2, round(H * a.punch / 2) * 2
    f.append(chain + ",split[wide][z0]")
    # зум вокруг глаз: их высота в кадре не меняется
    f.append(f"[z0]scale={zw}:{zh}:flags=lanczos,crop={W}:{H}:{(zw - W) // 2}:{round((zh - H) * a.eyes_y)}[zoom]")
    f.append(f"[wide][zoom]overlay=enable='{'+'.join(odd)}'[v]")
else:
    f.append(chain + "[v]")
v = "v"
if a.subs:
    if Path(a.subs).resolve() != (d / "subs.ass").resolve():
        shutil.copyfile(a.subs, d / "subs.ass")
    fonts = d / "fonts"
    fonts.mkdir(exist_ok=True)
    from common import find_font
    shutil.copyfile(find_font("Montserrat-ExtraBold.ttf"), fonts / "Montserrat-ExtraBold.ttf")
    f.append(f"[{v}]ass=subs.ass:fontsdir=fonts[vs]")
    v = "vs"
for n, item in enumerate(a.overlay):
    path, _, at = item.rpartition("@")
    k = add_input("-i", src(path))
    f.append(f"[{k}:v]fps={FPS},setpts=PTS-STARTPTS+{float(at)}/TB[o{n}]")
    f.append(f"[{v}][o{n}]overlay=eof_action=pass[vo{n}]")
    v = f"vo{n}"

# --- звук
f.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(cuts)}"
         + "".join(f"[s{i}]" for i in range(len(cuts))))
for i, c in enumerate(cuts):
    s, e = c["start"] / FPS, c["end"] / FPS          # 8 мс фейды убирают щелчки на склейках
    f.append(f"[s{i}]atrim={s}:{e},asetpts=PTS-STARTPTS,apad=whole_dur={e - s},"
             f"afade=t=in:d=0.008,afade=t=out:st={e - s - 0.008:.3f}:d=0.008[a{i}]")
f.append("".join(f"[a{i}]" for i in range(len(cuts))) + f"concat=n={len(cuts)}:v=0:a=1[voice]")
mix = ["voice"]
if a.music:
    k = add_input("-stream_loop", "-1", "-ss", str(a.music_from), "-i", src(a.music))
    f.append("[voice]asplit[voice1][key]")
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},"
             f"volume={a.music_db}dB,afade=t=out:st={max(0, total - 1.5):.2f}:d=1.5[m0]")
    f.append("[m0][key]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=400[music]")
    mix = ["voice1", "music"]
for n, item in enumerate(a.sfx):
    path, at, db = item.rsplit("@", 2)
    k = add_input("-i", src(path))
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={float(db)}dB,"
             f"adelay={round(float(at) * 1000)}:all=1[x{n}]")
    mix.append(f"x{n}")
f.append("".join(f"[{m}]" for m in mix)
         + f"amix=inputs={len(mix)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")

(d / "filter.txt").write_text(";\n".join(f), encoding="utf-8")
out = new_path(a.out)
quality = ["-preset", "ultrafast", "-crf", "28"] if a.preview else ["-preset", "slow", "-crf", "17"]
run(["ffmpeg", "-v", "error", "-stats", "-n", *inputs, "-/filter_complex", "filter.txt",
     "-map", f"[{v}]", "-map", "[aout]", "-t", f"{total:.3f}", "-r", FPS, "-c:v", "libx264", *quality,
     "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
     "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], cwd=d)
print(f"Готово: {out}  ({duration(out):.2f} с, {len(cuts)} кусков)")
