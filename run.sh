#!/bin/bash
# Road Hazard Detection System - Linux/Mac Launcher

set -e

echo "======================================"
echo "Road Hazard Detection System"
echo "======================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "Virtual environment not found!"
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import ultralytics" 2>/dev/null; then
    echo ""
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Check if model exists
if [ ! -f "models/yolov8n.pt" ]; then
    echo ""
    echo "Model not found! Downloading..."
    python download_models.py --model yolov8n
fi

# Show menu
echo ""
echo "======================================"
echo "Select an option:"
echo "======================================"
echo "1. Run Detection System"
echo "2. Show System Info"
echo "3. Download/Update Models"
echo "4. Train Model"
echo "5. Open README"
echo "6. Exit"
echo "======================================"

read -p "Enter your choice (1-6): " choice

case $choice in
    1)
        echo ""
        echo "Starting detection system..."
        python main.py "$@"
        ;;
    2)
        python main.py --info
        ;;
    3)
        python download_models.py --list
        read -p "Enter model name (yolov8n/s/m/l/x): " model
        python download_models.py --model "$model"
        ;;
    4)
        echo ""
        echo "Setting up training..."
        python train_model.py --setup-only
        ;;
    5)
        if command -v xdg-open > /dev/null; then
            xdg-open README.md
        elif command -v open > /dev/null; then
            open README.md
        else
            echo "Please open README.md manually"
        fi
        ;;
    6)
        exit 0
        ;;
    *)
        echo "Invalid choice!"
        ;;
esac
