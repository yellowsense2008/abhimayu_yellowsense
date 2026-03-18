@echo off
echo ========================================================================
echo Bilingual TTS System - Windows Setup
echo ========================================================================
echo.

cd /d D:\SYSPIN\tts_competition

echo Step 1: Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    echo Make sure Python 3.8+ is installed
    pause
    exit /b 1
)
echo   ✅ Virtual environment created
echo.

echo Step 2: Activating virtual environment...
call venv\Scripts\activate.bat
echo   ✅ Virtual environment activated
echo.

echo Step 3: Installing PyTorch with CUDA support...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
if errorlevel 1 (
    echo ERROR: Failed to install PyTorch
    pause
    exit /b 1
)
echo   ✅ PyTorch installed
echo.

echo Step 4: Installing other dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo   ✅ Dependencies installed
echo.

echo Step 5: Verifying installation...
python -c "import torch; print('PyTorch version:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None')"
echo.

echo ========================================================================
echo ✅ SETUP COMPLETE!
echo ========================================================================
echo.
echo Next steps:
echo   1. Update config.yaml with your data paths
echo   2. Run: python train.py --language english --epochs 10
echo   3. Run: python api_server.py
echo.
echo For detailed instructions, see:
echo   - QUICKSTART.md (quick start guide)
echo   - README.md (full documentation)
echo.
echo ========================================================================
pause
