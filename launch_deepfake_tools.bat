@echo off
echo.
echo ================================================
echo      Deepfake Detection System
echo ================================================
echo.
echo Choose an option:
echo [1] Analyze videos in video folder
echo [2] Start Streamlit web app
echo [3] Exit
echo.
set /p choice="Enter your choice (1-3): "

REM Change to the deepfake directory
cd /d "C:\dev\deepfake"

REM Activate virtual environment if it exists
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else (
    echo No virtual environment found, using system Python...
)

if "%choice%"=="1" (
    echo.
    echo Starting video analysis...
    echo.
    python analyze_videos.py
) else if "%choice%"=="2" (
    echo.
    echo Starting Streamlit web app...
    echo Open your browser to http://localhost:8501
    echo.
    streamlit run app/streamlit_app.py
) else if "%choice%"=="3" (
    exit
) else (
    echo Invalid choice. Please run the script again.
)

echo.
echo ================================================
echo Press any key to exit...
echo ================================================
pause > nul