@echo off
echo 🚀 Starting Deepfake Detection App...
echo ===================================

:: Check if virtual environment exists
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
)

:: Activate virtual environment
call .venv\Scripts\activate.bat

:: Install requirements if needed
echo Installing/updating requirements...
pip install -r requirements_app.txt --quiet

:: Start the Streamlit app
echo.
echo 🌐 Starting web application...
echo Open your browser to: http://localhost:8501
echo.
echo Press Ctrl+C to stop the application
echo.

streamlit run app/deepfake_detector_app.py --server.port 8501 --server.address localhost

pause