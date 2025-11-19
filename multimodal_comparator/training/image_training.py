"""
Image Training Module for Multimodal Comparator
Specialized training for image classification and feature extraction
"""

import os
import argparse
import logging
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional
import json

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms, models
from PIL import Image
import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from tqdm import tqdm

# Import from existing processors
import sys
sys.path.append(str(Path(__file__).parent.parent))

try:
    from src.processors.image_processor import ImageProcessor
except ImportError:
    print("Warning: Could not import ImageProcessor, using basic implementation")
    ImageProcessor = None

logger = logging.getLogger(__name__)

class ImageDataset(Dataset):
    """Custom dataset for image training"""
    
    def __init__(self, data_dir: Path, transform=None, class_to_idx=None):
        self.data_dir = data_dir
        self.transform = transform
        self.samples = []
        self.classes = []
        self.class_to_idx = class_to_idx or {}
        
        self._load_samples()
    
    def _load_samples(self):
        """Load image samples from directory structure"""
        if not self.data_dir.exists():
            raise FileNotFoundError(f"Data directory not found: {self.data_dir}")
        
        # Get class directories
        class_dirs = [d for d in self.data_dir.iterdir() if d.is_dir()]
        
        if not class_dirs:
            # No class structure, treat as single class or regression
            image_files = []
            for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff']:
                image_files.extend(self.data_dir.glob(f'*{ext}'))
                image_files.extend(self.data_dir.glob(f'*{ext.upper()}'))
            
            for img_path in image_files:
                self.samples.append((img_path, 0))  # Default class 0
            
            self.classes = ['default']
            self.class_to_idx = {'default': 0}
        else:
            # Standard class structure
            if not self.class_to_idx:
                self.classes = sorted([d.name for d in class_dirs])
                self.class_to_idx = {cls: idx for idx, cls in enumerate(self.classes)}
            else:
                self.classes = list(self.class_to_idx.keys())
            
            for class_dir in class_dirs:
                if class_dir.name not in self.class_to_idx:
                    continue
                
                class_idx = self.class_to_idx[class_dir.name]
                
                # Find all image files in class directory
                image_files = []
                for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff']:
                    image_files.extend(class_dir.glob(f'*{ext}'))
                    image_files.extend(class_dir.glob(f'*{ext.upper()}'))
                
                for img_path in image_files:
                    self.samples.append((img_path, class_idx))
        
        logger.info(f"Loaded {len(self.samples)} samples from {len(self.classes)} classes")
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        img_path, label = self.samples[idx]
        
        try:
            # Load image
            image = Image.open(img_path).convert('RGB')
            
            # Apply transforms
            if self.transform:
                image = self.transform(image)
            
            return image, label
        except Exception as e:
            logger.error(f"Error loading image {img_path}: {e}")
            # Return a black image as fallback
            if self.transform:
                return self.transform(Image.new('RGB', (224, 224), (0, 0, 0))), label
            else:
                return Image.new('RGB', (224, 224), (0, 0, 0)), label

class ImageTrainer:
    """Image training class with modern architectures"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.device = torch.device(config.get('device', 'cuda' if torch.cuda.is_available() else 'cpu'))
        
        # Initialize model
        self.model = self._create_model()
        self.model.to(self.device)
        
        # Initialize optimizer and scheduler
        self.optimizer = self._create_optimizer()
        self.scheduler = self._create_scheduler()
        self.criterion = nn.CrossEntropyLoss()
        
        # Training state
        self.best_accuracy = 0.0
        self.training_history = []
        
        logger.info(f"Initialized ImageTrainer with device: {self.device}")
    
    def _create_model(self) -> nn.Module:
        """Create model based on configuration"""
        model_type = self.config.get('model_type', 'efficientnet_b0')
        num_classes = self.config.get('num_classes', 10)
        pretrained = self.config.get('pretrained', True)
        
        if model_type == 'efficientnet_b0':
            model = models.efficientnet_b0(pretrained=pretrained)
            model.classifier[1] = nn.Linear(model.classifier[1].in_features, num_classes)
            
        elif model_type == 'resnet50':
            model = models.resnet50(pretrained=pretrained)
            model.fc = nn.Linear(model.fc.in_features, num_classes)
            
        elif model_type == 'vit_b_16':
            model = models.vit_b_16(pretrained=pretrained)
            model.heads.head = nn.Linear(model.heads.head.in_features, num_classes)
            
        elif model_type == 'mobilenet_v3_large':
            model = models.mobilenet_v3_large(pretrained=pretrained)
            model.classifier[3] = nn.Linear(model.classifier[3].in_features, num_classes)
            
        else:
            raise ValueError(f"Unsupported model type: {model_type}")
        
        return model
    
    def _create_optimizer(self) -> optim.Optimizer:
        """Create optimizer"""
        optimizer_type = self.config.get('optimizer', 'adam')
        learning_rate = self.config.get('learning_rate', 0.001)
        weight_decay = self.config.get('weight_decay', 1e-4)
        
        if optimizer_type == 'adam':
            return optim.Adam(self.model.parameters(), lr=learning_rate, weight_decay=weight_decay)
        elif optimizer_type == 'sgd':
            momentum = self.config.get('momentum', 0.9)
            return optim.SGD(self.model.parameters(), lr=learning_rate, momentum=momentum, weight_decay=weight_decay)
        elif optimizer_type == 'adamw':
            return optim.AdamW(self.model.parameters(), lr=learning_rate, weight_decay=weight_decay)
        else:
            raise ValueError(f"Unsupported optimizer: {optimizer_type}")
    
    def _create_scheduler(self) -> Optional[optim.lr_scheduler._LRScheduler]:
        """Create learning rate scheduler"""
        scheduler_type = self.config.get('scheduler', None)
        
        if scheduler_type == 'cosine':
            T_max = self.config.get('epochs', 50)
            return optim.lr_scheduler.CosineAnnealingLR(self.optimizer, T_max=T_max)
        elif scheduler_type == 'step':
            step_size = self.config.get('step_size', 10)
            gamma = self.config.get('gamma', 0.1)
            return optim.lr_scheduler.StepLR(self.optimizer, step_size=step_size, gamma=gamma)
        elif scheduler_type == 'plateau':
            return optim.lr_scheduler.ReduceLROnPlateau(self.optimizer, mode='max', patience=5)
        
        return None
    
    def _get_transforms(self, train: bool = True) -> transforms.Compose:
        """Get data transforms"""
        image_size = self.config.get('image_size', [224, 224])
        normalize = transforms.Normalize(
            mean=self.config.get('mean', [0.485, 0.456, 0.406]),
            std=self.config.get('std', [0.229, 0.224, 0.225])
        )
        
        if train and self.config.get('augmentation', True):
            return transforms.Compose([
                transforms.Resize((image_size[0] + 32, image_size[1] + 32)),
                transforms.RandomCrop(image_size),
                transforms.RandomHorizontalFlip(p=0.5),
                transforms.RandomRotation(degrees=10),
                transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
                transforms.ToTensor(),
                normalize
            ])
        else:
            return transforms.Compose([
                transforms.Resize(image_size),
                transforms.ToTensor(),
                normalize
            ])
    
    def train(self, train_dir: Path, val_dir: Path) -> Dict[str, Any]:
        """Train the model"""
        # Create datasets
        train_transform = self._get_transforms(train=True)
        val_transform = self._get_transforms(train=False)
        
        train_dataset = ImageDataset(train_dir, transform=train_transform)
        val_dataset = ImageDataset(val_dir, transform=val_transform, class_to_idx=train_dataset.class_to_idx)
        
        # Update config with actual number of classes
        self.config['num_classes'] = len(train_dataset.classes)
        self.config['class_names'] = train_dataset.classes
        
        # Recreate model if number of classes changed
        if hasattr(self.model, 'classifier'):
            if isinstance(self.model.classifier, nn.Sequential):
                self.model.classifier[-1] = nn.Linear(self.model.classifier[-1].in_features, len(train_dataset.classes))
            else:
                self.model.classifier = nn.Linear(self.model.classifier.in_features, len(train_dataset.classes))
        elif hasattr(self.model, 'fc'):
            self.model.fc = nn.Linear(self.model.fc.in_features, len(train_dataset.classes))
        
        self.model.to(self.device)
        
        # Create data loaders
        batch_size = self.config.get('batch_size', 32)
        num_workers = self.config.get('num_workers', 4)
        
        train_loader = DataLoader(
            train_dataset, 
            batch_size=batch_size, 
            shuffle=True, 
            num_workers=num_workers,
            pin_memory=True if self.device.type == 'cuda' else False
        )
        
        val_loader = DataLoader(
            val_dataset, 
            batch_size=batch_size, 
            shuffle=False, 
            num_workers=num_workers,
            pin_memory=True if self.device.type == 'cuda' else False
        )
        
        logger.info(f"Training set: {len(train_dataset)} samples")
        logger.info(f"Validation set: {len(val_dataset)} samples")
        logger.info(f"Classes: {train_dataset.classes}")
        
        # Training loop
        epochs = self.config.get('epochs', 50)
        
        for epoch in range(epochs):
            # Training phase
            train_loss, train_acc = self._train_epoch(train_loader, epoch)
            
            # Validation phase
            val_loss, val_acc = self._validate_epoch(val_loader, epoch)
            
            # Update scheduler
            if self.scheduler:
                if isinstance(self.scheduler, optim.lr_scheduler.ReduceLROnPlateau):
                    self.scheduler.step(val_acc)
                else:
                    self.scheduler.step()
            
            # Save best model
            if val_acc > self.best_accuracy:
                self.best_accuracy = val_acc
                self._save_checkpoint(epoch, 'best')
            
            # Save regular checkpoint
            if (epoch + 1) % 10 == 0:
                self._save_checkpoint(epoch, f'epoch_{epoch+1:03d}')
            
            # Log progress
            logger.info(f"Epoch {epoch+1}/{epochs} - "
                       f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}, "
                       f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}")
            
            # Store history
            self.training_history.append({
                'epoch': epoch + 1,
                'train_loss': train_loss,
                'train_accuracy': train_acc,
                'val_loss': val_loss,
                'val_accuracy': val_acc,
                'learning_rate': self.optimizer.param_groups[0]['lr']
            })
        
        # Save final model
        self._save_checkpoint(epochs - 1, 'final')
        
        return {
            'best_accuracy': self.best_accuracy,
            'training_history': self.training_history,
            'class_names': train_dataset.classes,
            'class_to_idx': train_dataset.class_to_idx
        }
    
    def _train_epoch(self, train_loader: DataLoader, epoch: int) -> Tuple[float, float]:
        """Train for one epoch"""
        self.model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        
        pbar = tqdm(train_loader, desc=f"Training Epoch {epoch+1}")
        
        for batch_idx, (data, target) in enumerate(pbar):
            data, target = data.to(self.device), target.to(self.device)
            
            self.optimizer.zero_grad()
            output = self.model(data)
            loss = self.criterion(output, target)
            loss.backward()
            self.optimizer.step()
            
            running_loss += loss.item()
            _, predicted = torch.max(output.data, 1)
            total += target.size(0)
            correct += (predicted == target).sum().item()
            
            # Update progress bar
            pbar.set_postfix({
                'Loss': f'{running_loss/(batch_idx+1):.4f}',
                'Acc': f'{100.*correct/total:.2f}%'
            })
        
        epoch_loss = running_loss / len(train_loader)
        epoch_acc = correct / total
        
        return epoch_loss, epoch_acc
    
    def _validate_epoch(self, val_loader: DataLoader, epoch: int) -> Tuple[float, float]:
        """Validate for one epoch"""
        self.model.eval()
        running_loss = 0.0
        correct = 0
        total = 0
        
        with torch.no_grad():
            pbar = tqdm(val_loader, desc=f"Validation Epoch {epoch+1}")
            
            for batch_idx, (data, target) in enumerate(pbar):
                data, target = data.to(self.device), target.to(self.device)
                
                output = self.model(data)
                loss = self.criterion(output, target)
                
                running_loss += loss.item()
                _, predicted = torch.max(output.data, 1)
                total += target.size(0)
                correct += (predicted == target).sum().item()
                
                # Update progress bar
                pbar.set_postfix({
                    'Loss': f'{running_loss/(batch_idx+1):.4f}',
                    'Acc': f'{100.*correct/total:.2f}%'
                })
        
        epoch_loss = running_loss / len(val_loader)
        epoch_acc = correct / total
        
        return epoch_loss, epoch_acc
    
    def _save_checkpoint(self, epoch: int, suffix: str):
        """Save model checkpoint"""
        models_dir = Path('models/trained')
        models_dir.mkdir(parents=True, exist_ok=True)
        
        checkpoint = {
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'best_accuracy': self.best_accuracy,
            'config': self.config,
            'training_history': self.training_history
        }
        
        if self.scheduler:
            checkpoint['scheduler_state_dict'] = self.scheduler.state_dict()
        
        checkpoint_path = models_dir / f"image_model_{suffix}.pth"
        torch.save(checkpoint, checkpoint_path)
        
        logger.info(f"Saved checkpoint: {checkpoint_path}")

def main():
    """Main training function"""
    parser = argparse.ArgumentParser(description='Image Training for Multimodal Comparator')
    
    # Data arguments
    parser.add_argument('--train-dir', type=str, required=True, help='Training data directory')
    parser.add_argument('--val-dir', type=str, required=True, help='Validation data directory')
    
    # Model arguments
    parser.add_argument('--model-type', type=str, default='efficientnet_b0',
                       choices=['efficientnet_b0', 'resnet50', 'vit_b_16', 'mobilenet_v3_large'],
                       help='Model architecture')
    parser.add_argument('--pretrained', action='store_true', default=True, help='Use pretrained weights')
    
    # Training arguments
    parser.add_argument('--epochs', type=int, default=50, help='Number of epochs')
    parser.add_argument('--batch-size', type=int, default=32, help='Batch size')
    parser.add_argument('--learning-rate', type=float, default=0.001, help='Learning rate')
    parser.add_argument('--optimizer', type=str, default='adam', choices=['adam', 'sgd', 'adamw'])
    parser.add_argument('--scheduler', type=str, default='cosine', choices=['cosine', 'step', 'plateau'])
    
    # Data arguments
    parser.add_argument('--image-size', type=int, nargs=2, default=[224, 224], help='Image size [H W]')
    parser.add_argument('--augmentation', action='store_true', default=True, help='Enable data augmentation')
    parser.add_argument('--num-workers', type=int, default=4, help='Number of data loading workers')
    
    # Hardware arguments
    parser.add_argument('--device', type=str, default='auto', choices=['auto', 'cpu', 'cuda'])
    
    args = parser.parse_args()
    
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Prepare config
    config = {
        'model_type': args.model_type,
        'pretrained': args.pretrained,
        'epochs': args.epochs,
        'batch_size': args.batch_size,
        'learning_rate': args.learning_rate,
        'optimizer': args.optimizer,
        'scheduler': args.scheduler,
        'image_size': args.image_size,
        'augmentation': args.augmentation,
        'num_workers': args.num_workers,
        'device': args.device if args.device != 'auto' else ('cuda' if torch.cuda.is_available() else 'cpu')
    }
    
    logger.info(f"Training configuration: {config}")
    
    # Create trainer and start training
    trainer = ImageTrainer(config)
    
    train_dir = Path(args.train_dir)
    val_dir = Path(args.val_dir)
    
    if not train_dir.exists():
        raise FileNotFoundError(f"Training directory not found: {train_dir}")
    if not val_dir.exists():
        raise FileNotFoundError(f"Validation directory not found: {val_dir}")
    
    # Start training
    results = trainer.train(train_dir, val_dir)
    
    logger.info(f"Training completed! Best accuracy: {results['best_accuracy']:.4f}")
    
    # Save training results
    results_path = Path('models/trained/image_training_results.json')
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    logger.info(f"Training results saved to: {results_path}")

if __name__ == "__main__":
    main()