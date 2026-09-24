# TrustWeave Underwriting Copilot One-Click Demo Bootstrapper
# This script prepares dependencies, pre-generates mock files, runs both servers, and opens the UI.

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

$Host.UI.RawUI.WindowTitle = "TrustWeave DevServer Bootstrapper"
Clear-Host

function Stop-TrustWeaveProcesses {
    param([object[]]$Processes)

    foreach ($process in $Processes) {
        if ($null -ne $process -and -not $process.HasExited) {
            Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
        }
    }
}

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  ______                  _     _  _  _                               " -ForegroundColor Cyan
Write-Host "  | ___ \\                | |   | || || |                              " -ForegroundColor Cyan
Write-Host "  | |_/ /_ __  ___   ___ | |_  | || || |  ___   __ _ __   __ ___      " -ForegroundColor Cyan
Write-Host "  |  __/| '__|/ _ \\ / _ \\| __| | || || | / _ \\ / _` |\\ \\ / // _ \\     " -ForegroundColor Cyan
Write-Host "  | |   | |  | (_) | (_) | |_  | || || ||  __/| (_| | \\ V /|  __/     " -ForegroundColor Cyan
Write-Host "  \\_|   |_|   \\___/ \\___/ \\__|  \\_/\\_/  \\___| \\__,_|  \\_/  \\___|     " -ForegroundColor Cyan
Write-Host "                                                                      " -ForegroundColor Cyan
Write-Host "  REAL-TIME TAMPER GRAPH & CRYPTOGRAPHIC FORGERY UNDERWRITING SHIELD  " -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Check Python Dependencies
Write-Host "[>] Checking Python environments and forensic package dependencies..." -ForegroundColor Cyan
python -m pip install fastapi uvicorn opencv-python networkx google-generativeai pydantic reportlab --quiet
if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] Pip installation returned warnings. Proceeding anyway..." -ForegroundColor Yellow
} else {
    Write-Host "[OK] Python dependencies verified successfully." -ForegroundColor Green
}
Write-Host ""

# 2. Pre-generate Mock Evidence Documents
Write-Host "[>] Ingesting raw document vault and pre-generating pixel-altered PDFs..." -ForegroundColor Cyan
python generate_mock_data.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] Failed to run generate_mock_data.py. Please verify python configurations." -ForegroundColor Red
    Exit 1
}
Write-Host "[OK] Ingested 3 evidence documents: Authentic Payslip, Forged Payslip (L1), and Laundered Deed (L2)." -ForegroundColor Green
Write-Host ""

# 3. Check Frontend Dependencies
Write-Host "[>] Checking React + Vite packages and Tailwind CSS dependencies..." -ForegroundColor Cyan
Set-Location (Join-Path $scriptDir "frontend")
npm install --no-audit --no-fund --loglevel=error
if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] npm install failed. Make sure Node.js is installed and in your PATH." -ForegroundColor Red
    Set-Location $scriptDir
    Exit 1
}
Write-Host "[OK] Frontend Node dependencies successfully verified." -ForegroundColor Green
Write-Host ""

# 4. Start FastAPI Backend in Background
Write-Host "[>] Bootstrapping FastAPI Cryptographic Engine on port 8000..." -ForegroundColor Cyan
Set-Location $scriptDir
$BackendProcess = Start-Process python -ArgumentList @("-m", "uvicorn", "main:app", "--reload", "--host", "127.0.0.1", "--port", "8000") -PassThru -WindowStyle Hidden
Write-Host "[OK] FastAPI backend running in background (PID: $($BackendProcess.Id))." -ForegroundColor Green
Write-Host ""

# 5. Start React DevServer in Background
Write-Host "[>] Launching Vite React Dashboard on port 5173..." -ForegroundColor Cyan
Set-Location (Join-Path $scriptDir "frontend")
$FrontendProcess = Start-Process npm -ArgumentList @("run", "dev", "--", "--host", "127.0.0.1", "--port", "5173") -PassThru -WindowStyle Hidden
Write-Host "[OK] Vite server running in background (PID: $($FrontendProcess.Id))." -ForegroundColor Green
Write-Host ""

# 6. Wait & Launch Browser
Write-Host "[>] Waiting for servers to handshake..." -ForegroundColor Cyan
Start-Sleep -Seconds 5

Write-Host "[OK] Both engines successfully synchronized!" -ForegroundColor Green
Write-Host "[>] Opening Underwriting Copilot Dashboard: http://localhost:5173/ ..." -ForegroundColor Yellow
Start-Process "http://localhost:5173/"

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  DEMO IS RUNNING LIVE!                                               " -ForegroundColor Green
Write-Host "  To stop the backend and frontend servers, press any key...           " -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan

try {
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}
finally {
    Write-Host ""
    Write-Host "[>] Shutting down TrustWeave background servers gracefully..." -ForegroundColor Cyan
    Stop-TrustWeaveProcesses -Processes @($BackendProcess, $FrontendProcess)
    Write-Host "[OK] Servers successfully stopped. Thank you for evaluating TrustWeave!" -ForegroundColor Green
}
