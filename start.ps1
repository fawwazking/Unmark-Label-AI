$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $venvPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $venvPython)) { throw 'Jalankan .\setup.ps1 terlebih dahulu.' }
    Write-Output 'Unmark: http://127.0.0.1:8501 (Ctrl+C untuk berhenti)'
    & $venvPython -m streamlit run (Join-Path $PSScriptRoot 'app.py') --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
} finally { Pop-Location }
