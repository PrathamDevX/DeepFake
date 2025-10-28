@echo off
echo Starting Video Deepfake Detector...
echo.

cd /d "C:\dev\deepfake"

echo Activating virtual environment...
call .venv\Scripts\activate

echo Starting Streamlit app...
streamlit run app/streamlit_app.py --server.port 8501 --server.maxUploadSize 200

pause
