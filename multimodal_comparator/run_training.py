#!/usr/bin/env python3
"""
Main Training Runner for Multimodal Comparator
Supports automatic detection and training of multiple file types
"""

import os
import sys
import argparse
import asyncio
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

# Add project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

from core.config import get_config
from core.logging import get_logger
from database.connection import get_db, init_database
from backend.services.training_service import TrainingService

logger = get_logger(__name__)

class TrainingRunner:
    """Main training runner for multimodal files"""
    
    def __init__(self):
        self.config = get_config()
        self.training_service = TrainingService()
        
        # File type detection
        self.file_extensions = {
            'images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.dicom', '.nii'],
            'text': ['.txt', '.pdf', '.doc', '.docx', '.csv', '.json', '.xml'],
            'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'],
            'video': ['.mp4', '.avi', '.mov', '.wmv', '.mkv', '.webm']
        }
    
    def detect_file_types(self, data_dir: Path) -> Dict[str, List[str]]:
        """Automatically detect file types in directory"""
        detected_files = {
            'images': [],
            'text': [],
            'audio': [],
            'video': []
        }
        
        for file_path in data_dir.rglob('*'):
            if file_path.is_file():
                ext = file_path.suffix.lower()
                for file_type, extensions in self.file_extensions.items():
                    if ext in extensions:
                        detected_files[file_type].append(str(file_path))
                        break
        
        return detected_files
    
    async def run_training(self, args):
        """Run training based on arguments"""
        try:
            # Initialize database
            init_database()
            
            data_dir = Path(args.data_dir)
            if not data_dir.exists():
                raise FileNotFoundError(f"Data directory not found: {data_dir}")
            
            # Auto-detect file types if enabled
            if args.auto_detect:
                detected_files = self.detect_file_types(data_dir)
                logger.info(f"Auto-detected files: {detected_files}")
                
                # Train each file type
                for file_type, files in detected_files.items():
                    if files:
                        await self.train_file_type(file_type, files, args)
            else:
                # Train specific file type
                if args.file_type:
                    files = self.get_files_by_type(data_dir, args.file_type)
                    await self.train_file_type(args.file_type, files, args)
                else:
                    raise ValueError("Either --auto-detect or --file-type must be specified")
            
            logger.info("Training completed successfully!")
            
        except Exception as e:
            logger.error(f"Training failed: {e}")
            raise
    
    async def train_file_type(self, file_type: str, files: List[str], args):
        """Train models for specific file type"""
        if not files:
            logger.warning(f"No {file_type} files found")
            return
        
        logger.info(f"Training {file_type} model with {len(files)} files")
        
        # Prepare training config
        config = {
            'file_type': file_type,
            'epochs': args.epochs,
            'batch_size': args.batch_size,
            'learning_rate': args.learning_rate,
            'model_type': args.model_type or self.get_default_model_type(file_type),
            'duplicate_detection': args.check_duplicates,
            'augmentation': args.augmentation,
            'mixed_precision': args.mixed_precision,
            'device': args.device
        }
        
        # Start training session
        with get_db() as db:
            session_name = f"{file_type}_training_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            training_session = await self.training_service.start_training_session(
                files, config, db, session_name
            )
            
            logger.info(f"Training session {training_session.id} completed with status: {training_session.status}")
    
    def get_default_model_type(self, file_type: str) -> str:
        """Get default model type for file type"""
        defaults = {
            'images': 'efficientnet_b0',
            'text': 'sentence_transformer',
            'audio': 'audio_cnn',
            'video': 'video_cnn'
        }
        return defaults.get(file_type, 'auto')
    
    def get_files_by_type(self, data_dir: Path, file_type: str) -> List[str]:
        """Get files of specific type from directory"""
        extensions = self.file_extensions.get(file_type, [])
        files = []
        
        for ext in extensions:
            files.extend([str(p) for p in data_dir.rglob(f'*{ext}')])
        
        return files

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Multimodal Comparator Training Runner')
    
    # Data arguments
    parser.add_argument('--data-dir', type=str, required=True,
                       help='Directory containing training data')
    parser.add_argument('--auto-detect', action='store_true',
                       help='Automatically detect and train all file types')
    parser.add_argument('--file-type', type=str, choices=['images', 'text', 'audio', 'video'],
                       help='Specific file type to train')
    
    # Training arguments
    parser.add_argument('--epochs', type=int, default=10,
                       help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=32,
                       help='Training batch size')
    parser.add_argument('--learning-rate', type=float, default=0.001,
                       help='Learning rate')
    parser.add_argument('--model-type', type=str,
                       help='Model type to use (auto-detected if not specified)')
    
    # Data processing arguments
    parser.add_argument('--check-duplicates', action='store_true',
                       help='Check for duplicate files')
    parser.add_argument('--augmentation', action='store_true',
                       help='Enable data augmentation')
    
    # Hardware arguments
    parser.add_argument('--device', type=str, default='auto',
                       choices=['auto', 'cpu', 'cuda'],
                       help='Training device')
    parser.add_argument('--mixed-precision', action='store_true',
                       help='Enable mixed precision training')
    
    # Monitoring arguments
    parser.add_argument('--monitor', action='store_true',
                       help='Start training monitor web interface')
    parser.add_argument('--monitor-port', type=int, default=8080,
                       help='Training monitor port')
    
    # Logging arguments
    parser.add_argument('--log-level', type=str, default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Logging level')
    
    args = parser.parse_args()
    
    # Configure logging
    logging.basicConfig(level=getattr(logging, args.log_level))
    
    # Create and run training runner
    runner = TrainingRunner()
    
    # Start monitor if requested
    if args.monitor:
        from training.monitor import start_training_monitor
        import threading
        monitor_thread = threading.Thread(
            target=start_training_monitor,
            args=(args.monitor_port,),
            daemon=True
        )
        monitor_thread.start()
        logger.info(f"Training monitor started at http://localhost:{args.monitor_port}")
    
    # Run training
    asyncio.run(runner.run_training(args))

if __name__ == "__main__":
    main()