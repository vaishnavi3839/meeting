# PowerShell script to fix and run MeetingIQ Dashboard
# Run this script: .\fix_and_run.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  MeetingIQ Dashboard - Setup & Run" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if we're in the right directory
if (-not (Test-Path "app\main.py")) {
    Write-Host "ERROR: Please run this script from the meeting-iq folder!" -ForegroundColor Red
    Write-Host "Current directory: $(Get-Location)" -ForegroundColor Yellow
    exit 1
}

# Check if virtual environment exists
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "[1/3] Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment!" -ForegroundColor Red
        exit 1
    }
}

# Activate virtual environment
Write-Host "[2/3] Activating virtual environment..." -ForegroundColor Yellow
try {
    & .\venv\Scripts\Activate.ps1
} catch {
    Write-Host "Execution policy error. Running: Set-ExecutionPolicy..." -ForegroundColor Yellow
    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
    & .\venv\Scripts\Activate.ps1
}

# Check if streamlit is installed
Write-Host "[3/3] Checking and installing required packages..." -ForegroundColor Yellow
python -c "import streamlit" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing Streamlit, Pandas, and Plotly..." -ForegroundColor Yellow
    python -m pip install streamlit pandas plotly --quiet
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to install packages!" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Starting Dashboard..." -ForegroundColor Green
Write-Host "  URL: http://localhost:8501" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Run Streamlit
streamlit run app/main.py
