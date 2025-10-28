@echo off
echo Installing CUDA-enabled PyTorch for GPU training...
echo.

REM Check if virtual environment is activated
if "%VIRTUAL_ENV%"=="" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
)

echo Uninstalling potentially conflicting packages...
python -m pip uninstall torch torchvision torchaudio stable-baselines3 facenet-pytorch -y

echo.
echo Installing compatible PyTorch with CUDA 11.8...
python -m pip install torch==2.2.2+cu118 torchvision==0.17.2+cu118 torchaudio==2.2.2+cu118 --extra-index-url https://download.pytorch.org/whl/cu118

echo.
echo Installing compatible dependencies...
python -m pip install "numpy<2.0,>=1.24.0"
python -m pip install "Pillow<10.3.0,>=10.2.0"
python -m pip install facenet-pytorch
python -m pip install "stable-baselines3<2.7"

echo.
echo Verifying installation...
python -c "import torch; print(f'PyTorch version: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA device count: {torch.cuda.device_count()}' if torch.cuda.is_available() else 'No CUDA devices found')"

echo.
python -c "try: import facenet_pytorch; print('facenet-pytorch: OK'); except: print('facenet-pytorch: FAILED')"

echo.
echo Installation complete!
echo If CUDA is still not available, you may need to:
echo 1. Install NVIDIA GPU drivers
echo 2. Install CUDA toolkit from https://developer.nvidia.com/cuda-downloads
echo 3. Restart your computer
pause