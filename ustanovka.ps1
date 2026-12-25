# Ставит всё для монтажа: Python, FFmpeg, Node.js, пакеты, модель распознавания речи, HyperFrames.
# Повторный запуск безопасен: то, что уже есть, не переустанавливается.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

function Update-SessionPath {
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}
function Test-Tool($name) {
    # python из WindowsApps - заглушка магазина, а не Python
    $c = Get-Command $name -ErrorAction SilentlyContinue
    return [bool]($c -and $c.Source -notlike '*\WindowsApps\python*')
}
function Assert-Ok($what) {
    if ($LASTEXITCODE) { Write-Host "Ошибка: $what (код $LASTEXITCODE)"; exit 1 }
}

$programs = [ordered]@{ python = 'Python.Python.3.12'; ffmpeg = 'Gyan.FFmpeg'; node = 'OpenJS.NodeJS.LTS' }
foreach ($name in $programs.Keys) {
    if (Test-Tool $name) { Write-Host "$name уже есть"; continue }
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        Write-Host "Нет winget. Обновите «Установщик приложений» в Microsoft Store или поставьте $name вручную."
        exit 1
    }
    Write-Host "Ставлю $name. Если winget спросит о лицензии, прочитайте и ответьте."
    winget install --exact --id $programs[$name] --source winget
    Update-SessionPath
    if (-not (Test-Tool $name)) { Write-Host "$name пока не виден. Откройте новое окно PowerShell и запустите установку ещё раз."; exit 1 }
}

Write-Host 'Пакеты Python'
if (-not (Test-Path '.venv')) { python -m venv .venv; Assert-Ok 'создание .venv' }
& .\.venv\Scripts\python.exe -m pip install --disable-pip-version-check -q -r requirements.txt
Assert-Ok 'пакеты Python'

Write-Host 'Модель распознавания речи medium (1,5 ГБ, скачивается один раз)'
& .\.venv\Scripts\python.exe -c "from faster_whisper import download_model; download_model('medium')"
Assert-Ok 'модель распознавания речи'

Write-Host 'HyperFrames'
npm.cmd ci --no-audit --no-fund
Assert-Ok 'HyperFrames'

if (-not (Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe")) {
    Write-Host 'Для рендера HyperFrames нужен Google Chrome: https://www.google.com/chrome/'
}
Write-Host 'Готово.'
