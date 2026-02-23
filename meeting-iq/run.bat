@echo off
REM Simple launcher for MeetingIQ Dashboard
echo.
echo ==========================================
echo   MeetingIQ Dashboard - Starting...
echo ==========================================
echo.

REM Create venv if doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate.bat

REM Install minimal requirements if needed
python -c "import streamlit" 2>nul
if errorlevel 1 (
    echo Installing required packages...
    pip install streamlit pandas plotly -q
)

REM Run dashboard
echo.
echo Opening dashboard at http://localhost:8501
echo (Press Ctrl+C to stop)
echo.
streamlit run app/main.py
