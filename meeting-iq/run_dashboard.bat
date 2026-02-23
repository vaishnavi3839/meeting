@echo off
REM Windows batch script to run Streamlit dashboard
echo ========================================
echo   MeetingIQ Dashboard Launcher
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [1/3] Creating virtual environment...
    python -m venv venv
    echo.
    echo [2/3] Installing dependencies (this may take a few minutes)...
    call venv\Scripts\activate.bat
    pip install streamlit pandas plotly opencv-python mediapipe -q
    echo.
    echo Installing additional packages...
    pip install transformers torch torchaudio spacy networkx scikit-learn numpy -q
) else (
    echo [1/2] Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Quick check for essential packages
python -c "import streamlit" 2>nul
if errorlevel 1 (
    echo Installing Streamlit...
    pip install streamlit pandas plotly -q
)

echo.
echo [2/2] Starting Streamlit dashboard...
echo.
echo ========================================
echo   Dashboard will open at:
echo   http://localhost:8501
echo ========================================
echo.
echo Press Ctrl+C to stop the server
echo.

streamlit run app/main.py

pause
