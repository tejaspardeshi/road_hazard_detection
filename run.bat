@echo off
REM Road Hazard Detection System - Windows Launcher

setlocal enabledelayedexpansion

echo ======================================
echo Road Hazard Detection System
echo ======================================

REM Check if virtual environment exists
if not exist "venv\" (
    echo.
    echo Virtual environment not found!
    echo Creating virtual environment...
    python -m venv venv
    if !errorlevel! neq 0 (
        echo Error creating virtual environment
        exit /b 1
    )
)

REM Activate virtual environment
call venv\Scripts\activate.bat
if !errorlevel! neq 0 (
    echo Error activating virtual environment
    exit /b 1
)

REM Check if dependencies are installed
python -c "import ultralytics" 2>nul
if !errorlevel! neq 0 (
    echo.
    echo Installing dependencies...
    pip install -r requirements.txt
    if !errorlevel! neq 0 (
        echo Error installing dependencies
        exit /b 1
    )
)

REM Check if model exists
if not exist "models\yolov8n.pt" (
    echo.
    echo Model not found! Downloading...
    python download_models.py --model yolov8n
    if !errorlevel! neq 0 (
        echo Error downloading model
        exit /b 1
    )
)

REM Show menu
echo.
echo ======================================
echo Select an option:
echo ======================================
echo 1. Run Detection System
echo 2. Show System Info
echo 3. Download/Update Models
echo 4. Train Model
echo 5. Open README
echo 6. Exit
echo ======================================

set /p choice="Enter your choice (1-6): "

if "%choice%"=="1" (
    echo.
    echo Starting detection system...
    python main.py %*
) else if "%choice%"=="2" (
    python main.py --info
) else if "%choice%"=="3" (
    python download_models.py --list
    set /p model="Enter model name (yolov8n/s/m/l/x): "
    python download_models.py --model !model!
) else if "%choice%"=="4" (
    echo.
    echo Setting up training...
    python train_model.py --setup-only
) else if "%choice%"=="5" (
    start README.md
) else if "%choice%"=="6" (
    exit /b 0
) else (
    echo Invalid choice!
    goto :start
)

pause
goto :start
