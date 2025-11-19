# 📚 Multimodal Comparator Training Guide

## Complete Step-by-Step Training Instructions

This comprehensive guide will walk you through the entire process of training files in the Multimodal Comparator system, from file preparation to model deployment.

---

## 🗂️ Step 1: File Preparation and Organization

### 1.1 Create Training Directory Structure

First, let's create the necessary directory structure for your training data:

```bash
# Create the main training directories
mkdir -p training_data/images/{train,validation,test}
mkdir -p training_data/text/{train,validation,test}
mkdir -p training_data/audio/{train,validation,test}
mkdir -p training_data/video/{train,validation,test}
mkdir -p training_data/medical/{train,validation,test}
mkdir -p models/trained
mkdir -p logs/training
```

### 1.2 Recommended Directory Structure

```
multimodal_comparator/
├── training_data/
│   ├── images/
│   │   ├── train/
│   │   │   ├── class1/
│   │   │   ├── class2/
│   │   │   └── classN/
│   │   ├── validation/
│   │   │   ├── class1/
│   │   │   └── class2/
│   │   └── test/
│   ├── text/
│   │   ├── train/
│   │   │   ├── documents.csv
│   │   │   └── labels.csv
│   │   ├── validation/
│   │   └── test/
│   ├── audio/
│   │   ├── train/
│   │   │   ├── speech/
│   │   │   ├── music/
│   │   │   └── environmental/
│   │   ├── validation/
│   │   └── test/
│   ├── video/
│   │   ├── train/
│   │   │   ├── action1/
│   │   │   └── action2/
│   │   ├── validation/
│   │   └── test/
│   └── medical/
│       ├── train/
│       │   ├── xrays/
│       │   ├── mri/
│       │   └── ct_scans/
│       ├── validation/
│       └── test/
├── models/
│   ├── trained/
│   ├── checkpoints/
│   └── configs/
└── logs/
    ├── training/
    └── evaluation/
```

---

## 📁 Step 2: Supported File Formats

### 2.1 Image Formats ✅
- **Standard Images**: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.webp`
- **Medical Images**: `.dicom`, `.nifti`, `.nii`, `.mha`, `.mhd`, `.dcm`
- **Vector Graphics**: `.svg`

### 2.2 Text Formats ✅
- **Documents**: `.pdf`, `.doc`, `.docx`, `.txt`, `.rtf`, `.odt`
- **Spreadsheets**: `.xls`, `.xlsx`, `.csv`
- **Presentations**: `.ppt`, `.pptx`
- **Structured Data**: `.json`, `.xml`, `.yaml`

### 2.3 Audio Formats ✅
- **Compressed**: `.mp3`, `.aac`, `.ogg`, `.m4a`, `.wma`
- **Uncompressed**: `.wav`, `.flac`
- **Professional**: `.aiff`, `.au`

### 2.4 Video Formats ✅
- **Common**: `.mp4`, `.avi`, `.mov`, `.wmv`, `.mkv`
- **Web**: `.webm`, `.flv`
- **Professional**: `.m4v`, `.3gp`

---

## 🚀 Step 3: Training Commands and Scripts

### 3.1 Quick Start Training

For immediate training with default settings:

```bash
# Navigate to the project directory
cd c:\Users\UD\df\app\multimodal_comparator

# Activate virtual environment
venv\Scripts\activate

# Install dependencies (if not already installed)
pip install -r requirements.txt

# Run quick training with auto-detection
python run_training.py --auto-detect --data-dir training_data
```

### 3.2 Advanced Training Commands

#### Image Training
```bash
# Train image classification model
python -m training.image_training \
    --train-dir training_data/images/train \
    --val-dir training_data/images/validation \
    --model-type efficientnet \
    --batch-size 32 \
    --epochs 50 \
    --learning-rate 0.001

# Train medical image analysis
python -m training.medical_training \
    --train-dir training_data/medical/train \
    --val-dir training_data/medical/validation \
    --model-type medical_cnn \
    --batch-size 16 \
    --epochs 100
```

#### Text Training
```bash
# Train text classification model
python -m training.text_training \
    --train-file training_data/text/train/documents.csv \
    --val-file training_data/text/validation/documents.csv \
    --model-type transformer \
    --max-length 512 \
    --batch-size 16 \
    --epochs 10

# Train domain-specific embeddings
python -m training.embedding_training \
    --corpus-dir training_data/text/train \
    --model-type sentence_transformer \
    --embedding-dim 768
```

#### Audio Training
```bash
# Train audio classification model
python -m training.audio_training \
    --train-dir training_data/audio/train \
    --val-dir training_data/audio/validation \
    --model-type audio_cnn \
    --sample-rate 44100 \
    --duration 10 \
    --batch-size 32

# Train speech recognition
python -m training.speech_training \
    --train-dir training_data/audio/train/speech \
    --val-dir training_data/audio/validation/speech \
    --model-type whisper_fine_tune
```

#### Video Training
```bash
# Train video action recognition
python -m training.video_training \
    --train-dir training_data/video/train \
    --val-dir training_data/video/validation \
    --model-type video_cnn \
    --frames-per-clip 16 \
    --batch-size 8

# Train video content analysis
python -m training.video_analysis \
    --train-dir training_data/video/train \
    --model-type multimodal_transformer \
    --extract-frames \
    --extract-audio
```

### 3.3 Multi-Modal Training
```bash
# Train cross-modal embeddings
python -m training.multimodal_training \
    --image-dir training_data/images/train \
    --text-dir training_data/text/train \
    --audio-dir training_data/audio/train \
    --model-type clip_extended \
    --embedding-dim 512 \
    --batch-size 16

# Train medical multimodal model
python -m training.medical_multimodal \
    --medical-images training_data/medical/train \
    --clinical-notes training_data/text/train/clinical \
    --model-type medical_fusion
```

---

## 📊 Step 4: Monitoring Training Progress

### 4.1 Real-Time Monitoring

#### Using the Web Interface
```bash
# Start the training monitor web interface
python run_training_monitor.py --port 8080

# Access via browser: http://localhost:8080
```

#### Using Command Line
```bash
# Monitor training logs in real-time
tail -f logs/training/training_$(date +%Y%m%d).log

# Monitor GPU usage (if available)
nvidia-smi -l 1

# Monitor system resources
htop
```

#### Using TensorBoard
```bash
# Start TensorBoard for training visualization
tensorboard --logdir logs/training --port 6006

# Access via browser: http://localhost:6006
```

### 4.2 Training Progress Commands

```bash
# Check training status
python -m training.check_status --job-id <training_job_id>

# List all training jobs
python -m training.list_jobs

# Get detailed training metrics
python -m training.get_metrics --job-id <training_job_id>

# Resume interrupted training
python -m training.resume --checkpoint-path models/checkpoints/latest.pth
```

### 4.3 Progress Indicators to Watch

**Training Metrics:**
- Loss (should decrease over time)
- Accuracy (should increase over time)
- Learning rate (may decay over time)
- Validation metrics (should improve without overfitting)

**System Metrics:**
- GPU utilization (should be >80% for optimal training)
- Memory usage (should not exceed available RAM/VRAM)
- CPU usage (should be balanced)
- Disk I/O (for data loading)

---

## 🐛 Step 5: Debugging and Troubleshooting

### 5.1 Common Issues and Solutions

#### Issue: "CUDA out of memory"
```bash
# Solution 1: Reduce batch size
python -m training.image_training --batch-size 8  # instead of 32

# Solution 2: Enable gradient accumulation
python -m training.image_training \
    --batch-size 8 \
    --gradient-accumulation-steps 4

# Solution 3: Use CPU training
python -m training.image_training --device cpu
```

#### Issue: "Module not found" errors
```bash
# Check Python path
echo $PYTHONPATH

# Add project to Python path
export PYTHONPATH="${PYTHONPATH}:/path/to/multimodal_comparator"

# Or install in development mode
pip install -e .
```

#### Issue: "Permission denied" for file access
```bash
# On Windows:
icacls training_data /grant Users:F /T

# On Linux/macOS:
chmod -R 755 training_data/
chown -R $USER:$USER training_data/
```

#### Issue: Training very slow
```bash
# Enable mixed precision training
python -m training.image_training --mixed-precision

# Increase number of data loading workers
python -m training.image_training --num-workers 8

# Use faster data format
python -m training.convert_data --format hdf5 --input training_data/
```

### 5.2 Debug Commands

```bash
# Enable debug logging
python -m training.image_training --log-level DEBUG

# Run training with profiler
python -m training.image_training --profile --profile-dir logs/profiling

# Test data loading
python -m training.test_dataloader --data-dir training_data/images/train

# Validate model architecture
python -m training.validate_model --model-type efficientnet --input-shape 224,224,3

# Check dataset integrity
python -m training.check_dataset --data-dir training_data/ --check-corruption
```

### 5.3 Performance Optimization

```bash
# Optimize data loading
python -m training.optimize_data \
    --input-dir training_data/ \
    --output-dir training_data_optimized/ \
    --format tfrecord

# Benchmark different configurations
python -m training.benchmark \
    --model-types efficientnet,resnet,vit \
    --batch-sizes 16,32,64 \
    --data-dir training_data/images/
```

---

## 💾 Step 6: Model Saving and Reuse

### 6.1 Automatic Model Saving

Models are automatically saved during training:

```
models/
├── trained/
│   ├── image_classifier_20240913_142530.pth
│   ├── text_embedder_20240913_143015.pth
│   └── audio_classifier_20240913_143520.pth
├── checkpoints/
│   ├── latest.pth
│   ├── best_accuracy.pth
│   └── epoch_050.pth
└── configs/
    ├── image_classifier_config.json
    └── text_embedder_config.json
```

### 6.2 Manual Model Saving

```bash
# Save model manually during training
python -c "
import torch
from training.models import YourModel

model = YourModel()
# ... train model ...
torch.save({
    'model_state_dict': model.state_dict(),
    'optimizer_state_dict': optimizer.state_dict(),
    'epoch': epoch,
    'loss': loss,
    'config': config
}, 'models/trained/my_model.pth')
"
```

### 6.3 Loading and Using Trained Models

#### In Python Scripts
```python
import torch
from training.models import ImageClassifier
from core.config import get_config

# Load trained model
config = get_config()
model = ImageClassifier(config)
checkpoint = torch.load('models/trained/image_classifier_latest.pth')
model.load_state_dict(checkpoint['model_state_dict'])
model.eval()

# Use for inference
import numpy as np
from PIL import Image

image = Image.open('test_image.jpg')
prediction = model.predict(image)
print(f"Prediction: {prediction}")
```

#### Via API
```bash
# Deploy model via API
python -m api.deploy_model \
    --model-path models/trained/image_classifier_latest.pth \
    --model-type image_classifier \
    --port 8080

# Test API
curl -X POST -F "file=@test_image.jpg" http://localhost:8080/predict
```

#### In Multimodal Comparator GUI
```python
# In the main application
from main import MultimodalComparator

app = MultimodalComparator()

# Load custom trained model
app.load_custom_model(
    model_path='models/trained/image_classifier_latest.pth',
    model_type='image_classifier'
)

# Use in comparisons
result = app.compare_files('image1.jpg', 'image2.jpg', use_custom_model=True)
```

### 6.4 Model Management Commands

```bash
# List all trained models
python -m models.list_models

# Test model performance
python -m models.test_model \
    --model-path models/trained/image_classifier_latest.pth \
    --test-dir training_data/images/test

# Convert model format
python -m models.convert \
    --input models/trained/model.pth \
    --output models/trained/model.onnx \
    --format onnx

# Optimize model for inference
python -m models.optimize \
    --input models/trained/model.pth \
    --output models/trained/model_optimized.pth \
    --quantization int8

# Model versioning
python -m models.version \
    --model-path models/trained/image_classifier_latest.pth \
    --version v1.2.0 \
    --description "Improved accuracy on medical images"
```

---

## 🔧 Step 7: Configuration and Customization

### 7.1 Training Configuration Files

Create custom training configurations:

```yaml
# config/image_training.yaml
model:
  type: "efficientnet_b0"
  num_classes: 10
  pretrained: true

training:
  batch_size: 32
  learning_rate: 0.001
  epochs: 50
  optimizer: "adam"
  scheduler: "cosine"

data:
  image_size: [224, 224]
  augmentation:
    - "random_flip"
    - "random_rotation"
    - "color_jitter"
  normalization:
    mean: [0.485, 0.456, 0.406]
    std: [0.229, 0.224, 0.225]

hardware:
  device: "auto"  # auto, cpu, cuda
  mixed_precision: true
  num_workers: 4
```

```yaml
# config/text_training.yaml
model:
  type: "bert"
  model_name: "bert-base-uncased"
  num_classes: 5
  max_length: 512

training:
  batch_size: 16
  learning_rate: 2e-5
  epochs: 10
  warmup_steps: 500
  weight_decay: 0.01

data:
  text_column: "text"
  label_column: "label"
  preprocessing:
    - "lowercase"
    - "remove_punctuation"
    - "remove_stopwords"
```

### 7.2 Using Custom Configurations

```bash
# Train with custom config
python -m training.image_training --config config/image_training.yaml

# Override specific parameters
python -m training.image_training \
    --config config/image_training.yaml \
    --batch-size 64 \
    --learning-rate 0.0001
```

---

## 📋 Step 8: Complete Training Examples

### 8.1 Medical Image Classification Example

```bash
# 1. Prepare data
mkdir -p training_data/medical/xrays/{normal,pneumonia,covid}

# 2. Copy your X-ray images to appropriate folders
# normal/: normal_001.jpg, normal_002.jpg, ...
# pneumonia/: pneumonia_001.jpg, pneumonia_002.jpg, ...
# covid/: covid_001.jpg, covid_002.jpg, ...

# 3. Start training
python -m training.medical_training \
    --train-dir training_data/medical/xrays \
    --model-type medical_resnet \
    --batch-size 16 \
    --epochs 100 \
    --learning-rate 0.0001 \
    --augmentation-level high \
    --class-weights balanced

# 4. Monitor progress
tensorboard --logdir logs/training/medical_training

# 5. Test trained model
python -m models.test_model \
    --model-path models/trained/medical_resnet_latest.pth \
    --test-dir training_data/medical/test \
    --generate-report
```

### 8.2 Audio Classification Example

```bash
# 1. Prepare audio data
mkdir -p training_data/audio/{speech,music,noise}

# 2. Start training
python -m training.audio_training \
    --train-dir training_data/audio \
    --model-type audio_transformer \
    --sample-rate 16000 \
    --duration 5 \
    --batch-size 32 \
    --epochs 50

# 3. Fine-tune on specific domain
python -m training.audio_fine_tune \
    --base-model models/trained/audio_transformer_latest.pth \
    --domain-data training_data/audio/medical_sounds \
    --epochs 20 \
    --learning-rate 1e-5
```

### 8.3 Multimodal Training Example

```bash
# 1. Prepare multimodal dataset
mkdir -p training_data/multimodal/{images,captions}

# 2. Create caption files (CSV format)
# images,captions
# image_001.jpg,"A chest X-ray showing normal lung structure"
# image_002.jpg,"MRI scan of brain with visible tumor"

# 3. Train multimodal model
python -m training.multimodal_training \
    --image-dir training_data/multimodal/images \
    --caption-file training_data/multimodal/captions.csv \
    --model-type clip_medical \
    --embedding-dim 512 \
    --batch-size 16 \
    --epochs 30

# 4. Test cross-modal retrieval
python -m models.test_multimodal \
    --model-path models/trained/clip_medical_latest.pth \
    --query-type text \
    --query "chest X-ray with pneumonia" \
    --search-dir training_data/multimodal/images
```

---

## 🎯 Step 9: Best Practices and Tips

### 9.1 Data Preparation Best Practices

1. **Quality Over Quantity**: Ensure high-quality, diverse training data
2. **Balanced Datasets**: Maintain balanced class distributions
3. **Data Validation**: Check for corrupted files and inconsistent labels
4. **Proper Splits**: Use 70% train, 15% validation, 15% test splits
5. **Data Augmentation**: Use appropriate augmentation for your domain

### 9.2 Training Best Practices

1. **Start Small**: Begin with a subset of data for quick validation
2. **Monitor Overfitting**: Watch validation metrics closely
3. **Learning Rate**: Start with recommended values, then fine-tune
4. **Early Stopping**: Implement early stopping to prevent overfitting
5. **Checkpointing**: Save models regularly during training

### 9.3 Performance Optimization Tips

1. **Batch Size**: Find the optimal batch size for your hardware
2. **Mixed Precision**: Use mixed precision training for speed and memory
3. **Data Loading**: Optimize data loading with multiple workers
4. **Model Architecture**: Choose appropriate model size for your task
5. **Hardware Utilization**: Ensure full GPU utilization during training

---

## 🚀 Step 10: Quick Start Script

Here's a complete script to get you started immediately:

```bash
#!/bin/bash
# quick_start_training.sh

echo "🚀 Multimodal Comparator Training Quick Start"
echo "=============================================="

# 1. Setup environment
echo "📦 Setting up environment..."
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Create directories
echo "📁 Creating training directories..."
mkdir -p training_data/{images,text,audio,video}/train
mkdir -p training_data/{images,text,audio,video}/validation
mkdir -p training_data/{images,text,audio,video}/test
mkdir -p models/{trained,checkpoints,configs}
mkdir -p logs/{training,evaluation}

# 3. Download sample data (optional)
echo "📥 Downloading sample data..."
python -m training.download_sample_data --output training_data/

# 4. Start training with auto-detection
echo "🔄 Starting training..."
python run_training.py \
    --auto-detect \
    --data-dir training_data \
    --epochs 10 \
    --batch-size 32 \
    --monitor

echo "✅ Training started! Check progress at http://localhost:8080"
```

Save this as `quick_start_training.sh` and run:

```bash
chmod +x quick_start_training.sh
./quick_start_training.sh
```

---

## 📞 Support and Resources

### Documentation
- **API Documentation**: `http://localhost:8000/docs` (when backend is running)
- **Model Documentation**: `/docs/models/`
- **Training Examples**: `/examples/training/`

### Troubleshooting
- **Common Issues**: Check `TROUBLESHOOTING.md`
- **FAQ**: Check `FAQ.md`
- **Community**: GitHub Issues and Discussions

### Performance Monitoring
- **TensorBoard**: `http://localhost:6006`
- **Training Monitor**: `http://localhost:8080`
- **System Metrics**: `htop`, `nvidia-smi`

---

This comprehensive guide provides everything you need to successfully train models in the Multimodal Comparator system. Start with the Quick Start script and gradually explore more advanced features as needed.

**Happy Training! 🎉**