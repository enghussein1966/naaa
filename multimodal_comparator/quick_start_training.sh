#!/bin/bash
# quick_start_training.sh
# Quick Start Training Script for Multimodal Comparator

echo "🚀 Multimodal Comparator Training Quick Start"
echo "=============================================="

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to print colored output
print_status() {
    echo -e "\033[32m✅ $1\033[0m"
}

print_info() {
    echo -e "\033[34mℹ️  $1\033[0m"
}

print_error() {
    echo -e "\033[31m❌ $1\033[0m"
}

print_warning() {
    echo -e "\033[33m⚠️  $1\033[0m"
}

# Check prerequisites
echo "🔍 Checking prerequisites..."

if ! command_exists python; then
    if ! command_exists python3; then
        print_error "Python is not installed. Please install Python 3.8 or higher."
        exit 1
    else
        PYTHON_CMD="python3"
    fi
else
    PYTHON_CMD="python"
fi

# Check Python version
PYTHON_VERSION=$($PYTHON_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
if [[ $(echo "$PYTHON_VERSION < 3.8" | bc -l) -eq 1 ]]; then
    print_error "Python 3.8 or higher is required. Current version: $PYTHON_VERSION"
    exit 1
fi

print_status "Python $PYTHON_VERSION found"

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    print_error "Please run this script from the multimodal_comparator directory"
    exit 1
fi

# 1. Setup environment
echo ""
echo "📦 Setting up environment..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_info "Creating virtual environment..."
    $PYTHON_CMD -m venv venv
    print_status "Virtual environment created"
else
    print_info "Virtual environment already exists"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Upgrade pip
print_info "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
print_info "Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    print_status "Dependencies installed"
else
    print_warning "requirements.txt not found, installing basic dependencies..."
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
    pip install transformers sentence-transformers
    pip install fastapi uvicorn sqlalchemy
    pip install flask flask-socketio flask-cors
    pip install pandas numpy scipy scikit-learn
    pip install pillow opencv-python librosa soundfile
    pip install psutil pynvml
fi

# 2. Create directories
echo ""
echo "📁 Creating training directories..."

directories=(
    "training_data/images/train"
    "training_data/images/validation" 
    "training_data/images/test"
    "training_data/text/train"
    "training_data/text/validation"
    "training_data/text/test"
    "training_data/audio/train"
    "training_data/audio/validation"
    "training_data/audio/test"
    "training_data/video/train"
    "training_data/video/validation"
    "training_data/video/test"
    "training_data/medical/train"
    "training_data/medical/validation"
    "training_data/medical/test"
    "models/trained"
    "models/checkpoints"
    "models/configs"
    "logs/training"
    "logs/evaluation"
)

for dir in "${directories[@]}"; do
    mkdir -p "$dir"
done

print_status "Training directories created"

# 3. Download sample data (optional)
echo ""
echo "📥 Setting up sample data..."

read -p "Do you want to download sample training data? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Downloading sample data..."
    
    # Create sample image data
    python -c "
import os
import numpy as np
from PIL import Image
import random

# Create sample images
for split in ['train', 'validation', 'test']:
    for class_name in ['class1', 'class2', 'class3']:
        os.makedirs(f'training_data/images/{split}/{class_name}', exist_ok=True)
        
        # Generate 10 sample images per class
        num_images = 10 if split == 'train' else 5
        for i in range(num_images):
            # Create random colored image
            color = tuple(random.randint(0, 255) for _ in range(3))
            img = Image.new('RGB', (224, 224), color)
            img.save(f'training_data/images/{split}/{class_name}/sample_{i:03d}.jpg')

print('Sample image data created')
"
    
    # Create sample text data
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
        text_idx = i % len(texts)
        data.append({
            'text': texts[text_idx] + f' Sample {i}',
            'label': labels[text_idx]
        })
    
    df = pd.DataFrame(data)
    df.to_csv(f'training_data/text/{split}/documents.csv', index=False)

print('Sample text data created')
"
    
    print_status "Sample data created"
else
    print_info "Skipping sample data download"
fi

# 4. Initialize database
echo ""
echo "💾 Initializing database..."
$PYTHON_CMD -c "
try:
    from database.connection import init_database
    init_database()
    print('✅ Database initialized successfully')
except Exception as e:
    print(f'⚠️  Database initialization warning: {e}')
    print('   You may need to run this later when the database is available')
"

# 5. Check system capabilities
echo ""
echo "🔧 Checking system capabilities..."

# Check for GPU
$PYTHON_CMD -c "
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

# Read device preference
if [ -f ".device_preference" ]; then
    DEVICE_ARG=$(cat .device_preference)
else
    DEVICE_ARG="--device cpu"
fi

# 6. Start training with auto-detection
echo ""
echo "🔄 Starting training..."

# Get user preferences
read -p "Enter number of epochs (default: 10): " epochs
epochs=${epochs:-10}

read -p "Enter batch size (default: 32): " batch_size
batch_size=${batch_size:-32}

read -p "Enable training monitor? (y/n, default: y): " -n 1 -r
echo
if [[ $REPLY =~ ^[Nn]$ ]]; then
    MONITOR_ARG=""
else
    MONITOR_ARG="--monitor"
fi

# Check if training data exists
if [ -d "training_data" ] && [ "$(find training_data -name '*.jpg' -o -name '*.png' -o -name '*.csv' | head -1)" ]; then
    print_info "Starting training with the following configuration:"
    echo "  📊 Data directory: training_data"
    echo "  🔄 Epochs: $epochs"
    echo "  📦 Batch size: $batch_size"
    echo "  🖥️  Device: ${DEVICE_ARG#--device }"
    echo "  📈 Monitor: ${MONITOR_ARG:+enabled}"
    echo ""
    
    # Start training
    $PYTHON_CMD run_training.py \
        --auto-detect \
        --data-dir training_data \
        --epochs $epochs \
        --batch-size $batch_size \
        $DEVICE_ARG \
        $MONITOR_ARG \
        --log-level INFO
    
    if [ $? -eq 0 ]; then
        print_status "Training completed successfully!"
    else
        print_error "Training failed. Check the logs for details."
    fi
else
    print_warning "No training data found in training_data directory."
    print_info "Please add your data to the training_data directory and run:"
    echo "  $PYTHON_CMD run_training.py --auto-detect --data-dir training_data $DEVICE_ARG"
fi

# 7. Show next steps
echo ""
echo "🎯 Next Steps:"
echo ""
echo "1. Add your training data to the training_data directory:"
echo "   - Images: training_data/images/train/"
echo "   - Text: training_data/text/train/"
echo "   - Audio: training_data/audio/train/"
echo "   - Video: training_data/video/train/"
echo ""
echo "2. Start training with custom parameters:"
echo "   $PYTHON_CMD run_training.py --auto-detect --data-dir training_data"
echo ""
echo "3. Monitor training progress:"
echo "   $PYTHON_CMD run_training_monitor.py --port 8080"
echo "   Then visit: http://localhost:8080"
echo ""
echo "4. Test trained models:"
echo "   $PYTHON_CMD -m models.test_model --model-path models/trained/latest.pth"
echo ""
echo "5. Use models in the main application:"
echo "   $PYTHON_CMD main.py"
echo ""

if [[ $MONITOR_ARG == "--monitor" ]]; then
    print_status "Training monitor is running at: http://localhost:8080"
fi

print_status "Quick start setup completed!"
echo ""
echo "📚 For detailed instructions, see: TRAINING_GUIDE.md"
echo "🆘 For troubleshooting, see: TROUBLESHOOTING.md"