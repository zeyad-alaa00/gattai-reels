# One-time setup on Windows. Run from the repo root in PowerShell:
#   powershell -ExecutionPolicy Bypass -File setup\setup-windows.ps1
# Safe to run again: it skips what is already installed.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

function Say($m) { Write-Host "`n== $m" -ForegroundColor Cyan }
function Have($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }

Say "Tools: Python 3.12, ffmpeg (full build), Node.js, git, gh"
if (-not (Test-Path "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe")) { winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements }
if (-not (Have ffmpeg)) { winget install -e --id Gyan.FFmpeg --accept-package-agreements --accept-source-agreements }
if (-not (Have node))   { winget install -e --id OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements }
if (-not (Have git))    { winget install -e --id Git.Git --accept-package-agreements --accept-source-agreements }
if (-not (Have gh))     { winget install -e --id GitHub.cli --accept-package-agreements --accept-source-agreements }
Write-Host "If a tool was just installed, open a new PowerShell window and run this script again so PATH is refreshed."

Say "Python virtual environment (.venv)"
$py = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
if (-not (Test-Path .venv)) { & $py -m venv .venv }
& .venv\Scripts\python -m pip install --upgrade pip wheel | Out-Null
& .venv\Scripts\python -m pip install --prefer-binary -r requirements.txt
& .venv\Scripts\python -m playwright install chromium

Say "HyperFrames (pinned version)"
npx --yes hyperframes@0.10.59 telemetry disable | Out-Null
npx --yes hyperframes@0.10.59 doctor

Say "Folders"
foreach ($d in "footage","assets\music","assets\sfx","screens","work") { New-Item -ItemType Directory -Force $d | Out-Null }
if (-not (Test-Path capture\.env)) { Copy-Item capture\.env.example capture\.env }

Say "Check"
& .venv\Scripts\python -m reel doctor
Write-Host "`nNext: .venv\Scripts\python -m reel fetch-audio ; .venv\Scripts\python -m reel fetch-screens ; copy the .MOV files into .\footage"
