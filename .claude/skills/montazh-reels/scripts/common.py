"""Общее для всех скриптов: формат кадра, safe zone, пути, запуск ffmpeg."""
import json
import os
import subprocess
import sys
from pathlib import Path

W, H, FPS = 1080, 1920, 25
SAFE = (60, 220, 950, 1490)          # x0, y0, x1, y1: сюда помещается вся важная графика
MAX_W = 820                          # предел ширины текста при центровке по x = 540
YELLOW, WHITE = (255, 217, 0), (255, 255, 255)

ROOT = Path(__file__).resolve().parents[4]
TMP = ROOT / "_временное"

if sys.platform == "darwin":          # приложение Claude на Mac может не видеть программы Homebrew
    os.environ["PATH"] = os.pathsep.join(["/opt/homebrew/opt/ffmpeg-full/bin", "/opt/homebrew/bin",
                                          os.environ.get("PATH", "")])

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8")


def workdir(name):
    d = TMP / Path(name).stem
    d.mkdir(parents=True, exist_ok=True)
    return d


def new_path(p):
    """Никогда не перезаписываем: если файл есть, берём имя _v2, _v3 и так далее. В «Исходники» не пишем."""
    p = Path(p).resolve()
    if "исходники" in [x.lower() for x in p.parts]:
        sys.exit("Стоп: в папку «Исходники» ничего не сохраняем.")
    p.parent.mkdir(parents=True, exist_ok=True)
    q, n = p, 2
    while q.exists():
        q, n = p.with_name(f"{p.stem}_v{n}{p.suffix}"), n + 1
    return q


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], **kw)
    if r.returncode:
        sys.exit(f"Ошибка: {cmd[0]} завершился с кодом {r.returncode}")
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
            capture_output=True)
    return json.loads(r.stdout.decode("utf-8"))


def duration(path):
    return float(probe(path)["format"]["duration"])


def has_audio(path):
    return any(s["codec_type"] == "audio" for s in probe(path)["streams"])


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def find_font(filename):
    """Ищет файл шрифта в fonts/ репозитория, затем среди шрифтов Windows."""
    for d in (ROOT / "fonts",
              Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts",
              Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"):
        if (d / filename).is_file():
            return str(d / filename)
    sys.exit(f"Нет шрифта {filename}. Скачайте с Google Fonts и положите в {ROOT / 'fonts'}")
