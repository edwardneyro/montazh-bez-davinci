# Проверяет программы и ставит пакеты Python в папку .venv внутри репозитория.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$need = @{ python = 'Python.Python.3.12'; ffmpeg = 'Gyan.FFmpeg' }
$missing = $need.Keys | Where-Object { -not (Get-Command $_ -ErrorAction SilentlyContinue) }
if ($missing) {
    Write-Host 'Не хватает программ. Установите их и откройте новое окно PowerShell:'
    foreach ($m in $missing) { Write-Host "  winget install $($need[$m])" }
    exit 1
}

if (-not (Test-Path '.venv')) { python -m venv .venv }
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE) { exit $LASTEXITCODE }

$dirs = @("$PSScriptRoot\fonts", "$env:LOCALAPPDATA\Microsoft\Windows\Fonts", "$env:WINDIR\Fonts")
foreach ($f in 'Montserrat-ExtraBold.ttf', 'DelaGothicOne-Regular.ttf') {
    if (-not ($dirs | Where-Object { Test-Path "$_\$f" })) {
        Write-Host "Нет шрифта ${f}: скачайте с fonts.google.com и положите в папку fonts"
    }
}
Write-Host 'Готово.'
