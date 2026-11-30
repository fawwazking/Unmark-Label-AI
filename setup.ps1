param([switch]$Dev)
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $venvPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $venvPython)) {
        if (Get-Command py -ErrorAction SilentlyContinue) {
            & py -3 -m venv (Join-Path $PSScriptRoot '.venv')
        } else {
            & python -m venv (Join-Path $PSScriptRoot '.venv')
        }
        if ($LASTEXITCODE -ne 0) { throw 'Python 3.14 diperlukan. Pasang Python terlebih dahulu, lalu ulangi setup.' }
    }
    & $venvPython -c "import sys; assert sys.version_info[:2] == (3, 14), 'Gunakan Python 3.14 untuk lockfile ini.'"
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment harus menggunakan Python 3.14.' }
    $requirementFile = if (Test-Path -LiteralPath 'requirements.lock') { 'requirements.lock' } elseif ($Dev) { 'requirements-dev.txt' } else { 'requirements.txt' }
    & $venvPython -m pip install -r $requirementFile
    if ($LASTEXITCODE -ne 0) { throw 'Pemasangan dependency Python gagal.' }
    if ($Dev) {
        & $venvPython -m pip install -r 'requirements-dev.txt'
        if ($LASTEXITCODE -ne 0) { throw 'Pemasangan dependency pengujian gagal.' }
    }
    & $venvPython 'scripts\install_exiftool.py'
    if ($LASTEXITCODE -ne 0) { throw 'Pemasangan ExifTool gagal.' }
    Write-Output 'Setup selesai. Jalankan .\start.ps1 untuk membuka Unmark.'
} finally { Pop-Location }
