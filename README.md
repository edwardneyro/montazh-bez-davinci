# Монтаж рилсов с Claude без монтажной программы

Скиллы, правила и скрипты для Claude Code. Кладёте видео в папку, пишете задачу обычными словами, получаете готовый MP4 1080×1920 или файлы для CapCut.

## Что умеет

- Вырезает паузы и оговорки по расшифровке речи.
- Делает субтитры по 1-3 слова, ключевые слова жёлтым, и файл SRT.
- Делает титры с прозрачным фоном.
- Подкладывает музыку, которая сама приглушается под голос, и звуковые эффекты.
- Находит удары трека для нарезки под бит.
- Проверяет формат, громкость и safe zone.

## Установка (Windows)

1. Установите [Claude](https://claude.ai/download).
2. Скачайте репозиторий: **Code → Download ZIP**, распакуйте.
3. В папке репозитория выполните в PowerShell:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\ustanovka.ps1
   ```

4. Откройте папку репозитория в Claude на вкладке **Code**. Правила и скиллы подключатся сами.

## Установка (Mac)

> Версия для Mac новая, на настоящем Mac её ещё не проверяли. Если что-то не сработает, напишите в [Issues](https://github.com/edwardneyro/montazh-bez-davinci/issues).

Нужен Mac с чипом Apple (M1 и новее) и macOS 14 или новее, лучше 15+. На Mac с Intel не работает.

1. Установите [Claude](https://claude.ai/download) и [Homebrew](https://brew.sh).
2. Скачайте репозиторий: **Code → Download ZIP**, распакуйте.
3. Откройте программу «Терминал», напишите `cd` и пробел, перетащите в окно распакованную папку и нажмите Enter.
4. Выполните:

   ```bash
   bash ustanovka_mac.sh
   ```

5. Откройте папку репозитория в Claude на вкладке **Code**.

## Что скачивает установка

Установка сама скачает с официальных источников то, чего нет на компьютере:

| Что | Откуда |
|---|---|
| Python 3.12, FFmpeg, Node.js | winget на Windows, Homebrew на Mac |
| Пакеты Python из `requirements.txt` | PyPI, в папку `.venv` |
| Модель распознавания речи medium, 1,5 ГБ | Hugging Face |
| HyperFrames 0.8.174 | npm, в папку `node_modules` |

В самом репозитории их нет: GitHub не принимает файлы больше 100 МБ. Шрифты Montserrat ExtraBold и Dela Gothic One уже лежат в `fonts` (лицензия OFL).

## Как пользоваться

Положите видео в `Исходники`, музыку в `Музыка`, звуки в `SFX` и напишите, например:

> Сделай рилс из интервью.mp4: вырежи паузы и оговорки, субтитры, заголовок «Как я начал бизнес», музыка тихо под голос. Сначала покажи кадры.

Результат появится в `Готовое`. Исходники не изменяются.

## Состав

| Путь | Что это |
|---|---|
| `CLAUDE.md` | правила монтажа: формат, safe zone, текст, темп |
| `.claude/skills/montazh-reels` | рилс из видео с речью |
| `.claude/skills/titry-reels` | титры и каталог из 20 стилей |
| `.claude/skills/ritm-spidramp` | монтаж под музыку и спидрамп |
| остальные папки в `.claude/skills` | 28 скиллов HyperFrames для моушн-графики |
| `.claude/settings.json` | запрет Claude менять исходники и удалять файлы |

## Моушн-графика: HyperFrames

Для сложной анимации (кинетический текст, графики, карты, логотипы) используется HyperFrames. Его ставит установка, для рендера нужен [Google Chrome](https://www.google.com/chrome/).

В `.claude/skills` лежат 28 скиллов [HyperFrames](https://github.com/heygen-com/hyperframes) (HeyGen, лицензия Apache 2.0, текст в `.claude/skills/HYPERFRAMES-LICENSE.txt`), скопированы без изменений. Главные: `hyperframes`, `motion-graphics`, `hyperframes-animation`, `music-to-video`, `embedded-captions`.

Скиллы проверены [SkillSpector](https://github.com/NVIDIA/SkillSpector) без LLM: 20 из 28 получили «DO NOT INSTALL». Среди открытых серьёзных находок вредного кода нет, но часть файлов сканер прочитал не полностью. Скилл `media-use` ищет ключи в файле `.env` и может отправлять текст и звук в платные сервисы (HeyGen, OpenAI, ElevenLabs и другие).
