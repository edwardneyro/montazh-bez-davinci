# Монтаж рилсов с Claude без DaVinci Resolve

Скиллы, правила и скрипты для Claude Code. Кладёте видео в папку, пишете задачу обычными словами, получаете готовый MP4 1080×1920 или файлы для CapCut.

## Что умеет

- Вырезает паузы и оговорки по расшифровке речи.
- Делает субтитры по 1-3 слова, ключевые слова жёлтым, и файл SRT.
- Делает титры с прозрачным фоном.
- Подкладывает музыку, которая сама приглушается под голос, и звуковые эффекты.
- Находит удары трека для нарезки под бит.
- Проверяет формат, громкость и safe zone.

## Установка (Windows)

1. Установите [Claude](https://claude.ai/download), [Python 3.12](https://www.python.org/downloads/) и FFmpeg (`winget install Gyan.FFmpeg`).
2. Скачайте репозиторий: **Code → Download ZIP**, распакуйте.
3. В папке репозитория выполните в PowerShell:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\ustanovka.ps1
   ```

4. Скачайте с Google Fonts шрифты [Montserrat](https://fonts.google.com/specimen/Montserrat) и [Dela Gothic One](https://fonts.google.com/specimen/Dela+Gothic+One). Файлы `Montserrat-ExtraBold.ttf` и `DelaGothicOne-Regular.ttf` положите в `fonts`.
5. Откройте папку репозитория в Claude на вкладке **Code**. Правила и скиллы подключатся сами.

При первой расшифровке скачается модель распознавания речи medium, около 1,5 ГБ.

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
| `.claude/settings.json` | запрет Claude менять исходники и удалять файлы |

## Дополнительно: HyperFrames

Для сложной анимации (кинетический текст, графики, логотипы) поставьте [Node.js](https://nodejs.org) и HyperFrames. Его скиллы в репозиторий не входят, они ставятся с сайта разработчика:

```powershell
npm install hyperframes
```

```powershell
npx hyperframes skills
```

Чужие скиллы перед использованием проверяйте через [SkillSpector](https://github.com/NVIDIA/SkillSpector).
