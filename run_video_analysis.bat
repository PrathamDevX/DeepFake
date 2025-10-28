@echo off
echo.
echo ================================================
echo      Deepfake Video Analysis Tool
echo ================================================
echo.

REM Change to the deepfake directory
cd /d "C:\dev\deepfake"

REM Activate virtual environment if it exists
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else (
    echo No virtual environment found, using system Python...
)

echo.
echo Starting video analysis...
echo.

REM Run the analysis script
python analyze_videos.py

echo.
echo ================================================
echo Analysis complete! Press any key to exit...
echo ================================================
pause > nul