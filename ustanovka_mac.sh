#!/bin/bash
# Установка на Mac с чипом Apple: Python, FFmpeg, Node.js, пакеты, модель распознавания речи, HyperFrames.
# Запуск: bash ustanovka_mac.sh
# Повторный запуск безопасен: то, что уже есть, не переустанавливается.
set -u
cd "$(dirname "$0")" || exit 1

stop() { echo "Стоп: $1"; exit 1; }

[ "$(uname -s)" = "Darwin" ] || stop "этот файл для Mac. На Windows запускайте ustanovka.ps1"
# sysctl видит чип Apple, даже если Терминал запущен через Rosetta
[ "$(sysctl -n hw.optional.arm64 2>/dev/null)" = "1" ] || stop "нужен Mac с чипом Apple (M1 и новее). Для Intel нет нужных пакетов."
macos=$(sw_vers -productVersion | cut -d. -f1)
[ "$macos" -ge 14 ] || stop "нужна macOS 14 или новее, у вас $(sw_vers -productVersion)"
[ "$macos" -ge 15 ] || echo "На macOS 14 Homebrew может долго собирать программы. Лучше обновиться до macOS 15 или новее."

brew=/opt/homebrew/bin/brew
if [ ! -x "$brew" ]; then
    echo "Сначала поставьте Homebrew: откройте https://brew.sh, скопируйте оттуда команду в Терминал."
    echo "Потом запустите этот файл ещё раз."
    exit 1
fi
eval "$("$brew" shellenv)"

# ffmpeg-full, потому что в обычном ffmpeg из Homebrew нет libass, а без неё нет субтитров
for formula in python@3.12 ffmpeg-full node; do
    if "$brew" list --formula "$formula" >/dev/null 2>&1; then
        echo "$formula уже есть"
    else
        echo "Ставлю $formula"
        "$brew" install "$formula" || stop "не удалось поставить $formula"
    fi
done
export PATH="$("$brew" --prefix ffmpeg-full)/bin:$PATH"
ffmpeg -hide_banner -h filter=ass 2>/dev/null | grep -q "Filter ass" || stop "в FFmpeg нет субтитров (фильтр ass)"

echo "Пакеты Python"
if [ ! -x .venv/bin/python ]; then
    "$("$brew" --prefix python@3.12)/bin/python3.12" -m venv .venv || stop "не удалось создать .venv"
fi
.venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt || stop "не поставились пакеты Python"

echo "Модель распознавания речи medium (1,5 ГБ, скачивается один раз)"
.venv/bin/python -c "from faster_whisper import download_model; download_model('medium')" || stop "не скачалась модель"

echo "HyperFrames"
npm ci --no-audit --no-fund || stop "не поставился HyperFrames"

if [ ! -d "/Applications/Google Chrome.app" ]; then
    echo "Для рендера HyperFrames нужен Google Chrome: https://www.google.com/chrome/"
fi
echo "Готово."
