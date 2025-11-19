@echo off
REM quick_start_training.bat
REM Windows Quick Start Training Script for Multimodal Comparator

echo 🚀 Multimodal Comparator Training Quick Start
echo ==============================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Check if we're in the right directory
if not exist "main.py" (
    echo ❌ Please run this script from the multimodal_comparator directory
    pause
    exit /b 1
)

echo ✅ Python found

REM 1. Setup environment
echo.
echo 📦 Setting up environment...

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo ℹ️  Creating virtual environment...
    python -m venv venv
    echo ✅ Virtual environment created
) else (
    echo ℹ️  Virtual environment already exists
)

REM Activate virtual environment
echo ℹ️  Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ℹ️  Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo ℹ️  Installing dependencies...
if exist "requirements.txt" (
    pip install -r requirements.txt
    echo ✅ Dependencies installed
) else (
    echo ⚠️  requirements.txt not found, installing basic dependencies...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
    pip install transformers sentence-transformers
    pip install fastapi uvicorn sqlalchemy
    pip install flask flask-socketio flask-cors
    pip install pandas numpy scipy scikit-learn
    pip install pillow opencv-python librosa soundfile
    pip install psutil
)

REM 2. Create directories
echo.
echo 📁 Creating training directories...

mkdir training_data\images\train 2>nul
mkdir training_data\images\validation 2>nul
mkdir training_data\images\test 2>nul
mkdir training_data\text\train 2>nul
mkdir training_data\text\validation 2>nul
mkdir training_data\text\test 2>nul
mkdir training_data\audio\train 2>nul
mkdir training_data\audio\validation 2>nul
mkdir training_data\audio\test 2>nul
mkdir training_data\video\train 2>nul
mkdir training_data\video\validation 2>nul
mkdir training_data\video\test 2>nul
mkdir training_data\medical\train 2>nul
mkdir training_data\medical\validation 2>nul
mkdir training_data\medical\test 2>nul
mkdir models\trained 2>nul
mkdir models\checkpoints 2>nul
mkdir models\configs 2>nul
mkdir logs\training 2>nul
mkdir logs\evaluation 2>nul

echo ✅ Training directories created

REM 3. Setup sample data
echo.
set /p create_sample="Do you want to create sample training data? (y/n): "
if /i "%create_sample%"=="y" (
    echo ℹ️  Creating sample data...
    
    REM Create sample image data
    python -c "
import os
import numpy as np
from PIL import Image
import random

# Create sample images
for split in ['train', 'validation', 'test']:
    for class_name in ['class1', 'class2', 'class3']:
        os.makedirs(f'training_data/images/{split}/{class_name}', exist_ok=True)
        
        # Generate sample images
        num_images = 10 if split == 'train' else 5
        for i in range(num_images):
            # Create random colored image
            color = tuple(random.randint(0, 255) for _ in range(3))
            img = Image.new('RGB', (224, 224), color)
            img.save(f'training_data/images/{split}/{class_name}/sample_{i:03d}.jpg')

print('Sample image data created')
"
    
    REM Create sample text data
    python -c "
import pandas as pd
import os

# Create sample text data
for split in ['train', 'validation', 'test']:
    os.makedirs(f'training_data/text/{split}', exist_ok=True)
    
    # Generate sample text data
    texts = [
        'This is a positive example of text classification.',
        'This is a negative example for sentiment analysis.',
        'Medical record shows normal blood pressure readings.',
        'Patient reports chest pain and shortness of breath.',
        'Research paper discusses machine learning applications.'
    ]
    
    labels = [1, 0, 1, 0, 1]
    
    # Create dataset
    data = []
    num_samples = 50 if split == 'train' else 20
    for i in range(num_samples):
        text_idx = i %% len(texts)
        data.append({
            'text': texts[text_idx] + f' Sample {i}',
            'label': labels[text_idx]
        })
    
    df = pd.DataFrame(data)
    df.to_csv(f'training_data/text/{split}/documents.csv', index=False)

print('Sample text data created')
"
    
    echo ✅ Sample data created
) else (
    echo ℹ️  Skipping sample data creation
)

REM 4. Initialize database
echo.
echo 💾 Initializing database...
python -c "
try:
    from database.connection import init_database
    init_database()
    print('✅ Database initialized successfully')
except Exception as e:
    print(f'⚠️  Database initialization warning: {e}')
    print('   You may need to run this later when the database is available')
"

REM 5. Check system capabilities
echo.
echo 🔧 Checking system capabilities...

python -c "
import torch
if torch.cuda.is_available():
    print(f'✅ CUDA available with {torch.cuda.device_count()} GPU(s)')
    print(f'   GPU: {torch.cuda.get_device_name(0)}')
    device_arg = '--device cuda'
else:
    print('ℹ️  CUDA not available, will use CPU training')
    device_arg = '--device cpu'

# Save device preference
with open('.device_preference', 'w') as f:
    f.write(device_arg)
"

REM Read device preference
if exist ".device_preference" (
    set /p DEVICE_ARG=<.device_preference
) else (
    set DEVICE_ARG=--device cpu
)

REM 6. Get user preferences and start training
echo.
echo 🔄 Training Configuration...

set /p epochs="Enter number of epochs (default: 10): "
if "%epochs%"=="" set epochs=10

set /p batch_size="Enter batch size (default: 32): "
if "%batch_size%"=="" set batch_size=32

set /p enable_monitor="Enable training monitor? (y/n, default: y): "
if /i "%enable_monitor%"=="n" (
    set MONITOR_ARG=
) else (
    set MONITOR_ARG=--monitor
)

REM Check if training data exists
if exist "training_data" (
    echo ℹ️  Starting training with the following configuration:
    echo   📊 Data directory: training_data
    echo   🔄 Epochs: %epochs%
    echo   📦 Batch size: %batch_size%
    echo   🖥️  Device: %DEVICE_ARG:~9%
    if not "%MONITOR_ARG%"=="" echo   📈 Monitor: enabled
    echo.
    
    REM Start training
    python run_training.py --auto-detect --data-dir training_data --epochs %epochs% --batch-size %batch_size% %DEVICE_ARG% %MONITOR_ARG% --log-level INFO
    
    if errorlevel 1 (
        echo ❌ Training failed. Check the logs for details.
    ) else (
        echo ✅ Training completed successfully!
    )
) else (
    echo ⚠️  No training data found in training_data directory.
    echo ℹ️  Please add your data to the training_data directory and run:
    echo   python run_training.py --auto-detect --data-dir training_data %DEVICE_ARG%
)

REM 7. Show next steps
echo.
echo 🎯 Next Steps:
echo.
echo 1. Add your training data to the training_data directory:
echo    - Images: training_data\images\train\
echo    - Text: training_data\text\train\
echo    - Audio: training_data\audio\train\
echo    - Video: training_data\video\train\
echo.
echo 2. Start training with custom parameters:
echo    python run_training.py --auto-detect --data-dir training_data
echo.
echo 3. Monitor training progress:
echo    python run_training_monitor.py --port 8080
echo    Then visit: http://localhost:8080
echo.
echo 4. Test trained models:
echo    python -m models.test_model --model-path models\trained\latest.pth
echo.
echo 5. Use models in the main application:
echo    python main.py
echo.

if not "%MONITOR_ARG%"=="" (
    echo ✅ Training monitor is running at: http://localhost:8080
)

echo ✅ Quick start setup completed!
echo.
echo 📚 For detailed instructions, see: TRAINING_GUIDE.md
echo 🆘 For troubleshooting, check the logs in logs\training\

pause