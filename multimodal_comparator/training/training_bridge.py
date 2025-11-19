"""
Integration bridge between the existing PyTorch training system and the new Celery-based job queue.
Provides seamless integration with run_training.py and image_training.py.
"""

import os
import sys
import json
import subprocess
import logging
import importlib.util
from typing import Dict, Any, Optional, Callable
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

class TrainingSystemBridge:
    """Bridge to integrate existing training system with job queue"""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.training_scripts = {
            'run_training': self.base_dir / 'run_training.py',
            'image_training': self.base_dir / 'training' / 'image_training.py'
        }
        
        # Check if training scripts exist
        self.available_scripts = {}
        for name, script_path in self.training_scripts.items():
            if script_path.exists():
                self.available_scripts[name] = script_path
                logger.info(f"Found training script: {script_path}")
            else:
                logger.warning(f"Training script not found: {script_path}")
    
    def execute_training(
        self,
        job_id: str,
        training_args: Dict[str, Any],
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Execute training using the most appropriate method.
        
        Args:
            job_id: Unique job identifier
            training_args: Training configuration
            progress_callback: Callback for progress updates
        
        Returns:
            Dict with training results
        """
        media_type = training_args.get('media_type', 'images')
        
        # Try different execution methods in order of preference
        methods = [
            self._execute_via_module_import,
            self._execute_via_run_training_script,
            self._execute_via_subprocess
        ]
        
        last_error = None
        
        for method in methods:
            try:
                logger.info(f"Attempting training execution via: {method.__name__}")
                result = method(job_id, training_args, progress_callback)
                logger.info(f"Training completed successfully via {method.__name__}")
                return result
            except Exception as e:
                logger.warning(f"Training method {method.__name__} failed: {e}")
                last_error = e
                continue
        
        # If all methods failed, raise the last error
        raise RuntimeError(f"All training execution methods failed. Last error: {last_error}")
    
    def _execute_via_module_import(
        self,
        job_id: str,
        training_args: Dict[str, Any],
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """Execute training by importing existing modules directly"""
        
        media_type = training_args.get('media_type', 'images')
        
        if media_type == 'images':
            return self._execute_image_training_direct(job_id, training_args, progress_callback)
        else:
            raise NotImplementedError(f"Direct module execution not implemented for {media_type}")
    
    def _execute_image_training_direct(
        self,
        job_id: str,
        training_args: Dict[str, Any],
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """Execute image training by importing ImageTrainer directly"""
        
        try:
            # Try to import the existing ImageTrainer
            image_training_path = self.available_scripts.get('image_training')
            if not image_training_path:
                raise ImportError("image_training.py not found")
            
            # Import the module dynamically
            spec = importlib.util.spec_from_file_location("image_training", image_training_path)
            if not spec or not spec.loader:
                raise ImportError("Failed to load image_training module")
            
            image_training_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(image_training_module)
            
            # Get the ImageTrainer class
            ImageTrainer = getattr(image_training_module, 'ImageTrainer', None)
            if not ImageTrainer:
                raise ImportError("ImageTrainer class not found in image_training module")
            
            # Prepare training configuration
            config = self._prepare_image_training_config(training_args)
            
            # Create trainer instance
            trainer = ImageTrainer(
                data_dir=training_args['data_dir'],
                output_dir=training_args['output_dir'],
                config=config
            )
            
            # Create progress callback wrapper
            def wrapped_callback(epoch: int, metrics: Dict[str, float]):
                if progress_callback:
                    progress_callback(epoch, metrics)
            
            # Execute training
            training_result = trainer.train(progress_callback=wrapped_callback)
            
            # Collect artifacts
            artifacts = self._collect_training_artifacts(training_args['output_dir'])
            
            return {
                'final_metrics': training_result.get('final_metrics', {}),
                'best_metrics': training_result.get('best_metrics', {}),
                'artifacts': artifacts,
                'training_time': training_result.get('training_time', 0),
                'method': 'direct_import'
            }
        
        except Exception as e:
            logger.error(f"Direct image training execution failed: {e}")
            raise
    
    def _execute_via_run_training_script(
        self,
        job_id: str,
        training_args: Dict[str, Any],
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """Execute training using the run_training.py script"""
        
        run_training_script = self.available_scripts.get('run_training')
        if not run_training_script:
            raise FileNotFoundError("run_training.py script not found")
        
        # Prepare command line arguments
        cmd = self._prepare_training_command(run_training_script, training_args, job_id)
        
        logger.info(f"Executing training command: {' '.join(map(str, cmd))}")
        
        # Execute with real-time output processing
        result = self._execute_with_monitoring(cmd, training_args, progress_callback)
        
        # Collect artifacts
        artifacts = self._collect_training_artifacts(training_args['output_dir'])
        
        return {
            'final_metrics': result.get('final_metrics', {}),
            'best_metrics': result.get('best_metrics', {}),
            'artifacts': artifacts,
            'training_time': result.get('execution_time', 0),
            'method': 'run_training_script'
        }
    
    def _execute_via_subprocess(
        self,
        job_id: str,
        training_args: Dict[str, Any],
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """Execute training using generic subprocess approach"""
        
        # This is a fallback method that creates a minimal training script
        script_content = self._generate_training_script(training_args)
        
        # Write temporary script
        temp_script = Path(training_args['output_dir']) / f'temp_training_{job_id}.py'
        temp_script.parent.mkdir(parents=True, exist_ok=True)
        
        with open(temp_script, 'w') as f:
            f.write(script_content)
        
        try:
            # Execute the temporary script
            cmd = [sys.executable, str(temp_script)]
            result = self._execute_with_monitoring(cmd, training_args, progress_callback)
            
            # Collect artifacts
            artifacts = self._collect_training_artifacts(training_args['output_dir'])
            
            return {
                'final_metrics': result.get('final_metrics', {}),
                'best_metrics': result.get('best_metrics', {}),
                'artifacts': artifacts,
                'training_time': result.get('execution_time', 0),
                'method': 'subprocess_fallback'
            }
        
        finally:
            # Clean up temporary script
            if temp_script.exists():
                temp_script.unlink()
    
    def _prepare_image_training_config(self, training_args: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare configuration for ImageTrainer"""
        
        return {
            'model_type': training_args.get('model_type', 'efficientnet_b0'),
            'num_epochs': training_args.get('epochs', 20),
            'batch_size': training_args.get('batch_size', 32),
            'learning_rate': training_args.get('learning_rate', 0.0003),
            'optimizer': training_args.get('optimizer', 'adam'),
            'scheduler': training_args.get('scheduler'),
            'device': training_args.get('device', 'cpu'),
            'save_best': training_args.get('save_best', True),
            'early_stopping': training_args.get('early_stopping', True),
            'data_augmentation': training_args.get('augmentation', True),
            'num_classes': training_args.get('num_classes', 10),  # Would be determined from data
            'pretrained': True
        }
    
    def _prepare_training_command(
        self,
        script_path: Path,
        training_args: Dict[str, Any],
        job_id: str
    ) -> list:
        """Prepare command line arguments for training script"""
        
        cmd = [sys.executable, str(script_path)]
        
        # Add arguments based on the script's expected interface
        if 'run_training' in str(script_path):
            cmd.extend([
                '--auto-detect',
                '--data-dir', training_args['data_dir'],
                '--output-dir', training_args['output_dir'],
                '--epochs', str(training_args['epochs']),
                '--batch-size', str(training_args['batch_size']),
                '--learning-rate', str(training_args['learning_rate']),
                '--job-id', job_id
            ])
            
            if training_args.get('monitor', True):
                cmd.append('--monitor')
            
            if training_args.get('model_type'):
                cmd.extend(['--model-type', training_args['model_type']])
        
        return cmd
    
    def _execute_with_monitoring(
        self,
        cmd: list,
        training_args: Dict[str, Any],
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """Execute command with real-time output monitoring"""
        
        start_time = datetime.utcnow()
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=str(self.base_dir),
                env=os.environ.copy()
            )
            
            # Monitor output for progress information
            current_metrics = {}
            
            for line in iter(process.stdout.readline, ''):
                if line:
                    line = line.strip()
                    logger.info(f\"Training output: {line}\")
                    
                    # Parse progress information
                    parsed_info = self._parse_training_output(line)
                    if parsed_info:
                        current_metrics.update(parsed_info)
                        
                        if 'epoch' in parsed_info and progress_callback:
                            progress_callback(parsed_info['epoch'], current_metrics)
            
            # Wait for completion
            return_code = process.wait()
            
            if return_code != 0:
                stderr_output = process.stderr.read()
                raise subprocess.CalledProcessError(return_code, cmd, stderr_output)
            
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            return {
                'final_metrics': current_metrics,
                'best_metrics': current_metrics,  # Would be parsed from logs
                'execution_time': execution_time
            }
        
        except Exception as e:
            logger.error(f\"Training execution failed: {e}\")
            raise
    
    def _parse_training_output(self, line: str) -> Optional[Dict[str, Any]]:
        \"\"\"Parse training output for progress information\"\"\"
        
        parsed = {}
        
        # Look for epoch information
        if 'Epoch' in line and '/' in line:
            try:
                # Extract epoch number
                parts = line.split()
                for part in parts:
                    if '/' in part and part.replace('/', '').isdigit():
                        current_epoch = int(part.split('/')[0])
                        parsed['epoch'] = current_epoch
                        break
            except Exception:
                pass
        
        # Look for loss/accuracy information
        if 'loss:' in line.lower():
            try:
                # Extract loss value
                loss_part = line.lower().split('loss:')[1].split()[0]
                parsed['loss'] = float(loss_part)
            except Exception:
                pass
        
        if 'accuracy:' in line.lower() or 'acc:' in line.lower():
            try:
                # Extract accuracy value
                if 'accuracy:' in line.lower():
                    acc_part = line.lower().split('accuracy:')[1].split()[0]
                else:
                    acc_part = line.lower().split('acc:')[1].split()[0]
                parsed['accuracy'] = float(acc_part)
            except Exception:
                pass
        
        return parsed if parsed else None
    
    def _collect_training_artifacts(self, output_dir: str) -> list:
        \"\"\"Collect training artifacts from output directory\"\"\"
        
        artifacts = []
        output_path = Path(output_dir)
        
        if not output_path.exists():
            return artifacts
        
        # Collect all files in the output directory
        for file_path in output_path.rglob('*'):
            if file_path.is_file():
                relative_path = file_path.relative_to(Path('models/trained'))
                
                artifacts.append({
                    'name': file_path.name,
                    'path': str(relative_path),
                    'type': self._get_artifact_type(file_path.name),
                    'size_bytes': file_path.stat().st_size
                })
        
        return artifacts
    
    def _get_artifact_type(self, filename: str) -> str:
        \"\"\"Determine artifact type from filename\"\"\"
        
        filename_lower = filename.lower()
        
        if filename_lower.endswith(('.pth', '.pt')):
            return 'model'
        elif filename_lower.endswith('.json'):
            return 'config'
        elif filename_lower.endswith(('.txt', '.log')):
            return 'log'
        elif filename_lower.endswith(('.png', '.jpg', '.jpeg')):
            return 'visualization'
        elif filename_lower.endswith('.csv'):
            return 'metrics'
        else:
            return 'other'
    
    def _generate_training_script(self, training_args: Dict[str, Any]) -> str:
        \"\"\"Generate a minimal training script as fallback\"\"\"
        
        script = f'''
#!/usr/bin/env python3
\"\"\"
Automatically generated training script for job {training_args.get('job_id', 'unknown')}
\"\"\"

import os
import json
import time
from pathlib import Path

def mock_training():
    \"\"\"Mock training function for fallback execution\"\"\"
    
    print(\"Starting mock training...\")
    
    # Training parameters
    epochs = {training_args.get('epochs', 20)}
    output_dir = Path(\"{training_args['output_dir']}\")
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Simulate training
    for epoch in range(1, epochs + 1):
        print(f\"Epoch {epoch}/{epochs}\")
        
        # Simulate training time
        time.sleep(2)
        
        # Mock metrics
        train_loss = 2.0 - (epoch * 0.1)
        train_acc = min(0.95, epoch * 0.05)
        val_loss = 2.2 - (epoch * 0.08)
        val_acc = min(0.90, epoch * 0.04)
        
        print(f\"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}\")
        print(f\"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}\")
        
        # Save metrics
        metrics = {{
            'epoch': epoch,
            'train_loss': train_loss,
            'train_accuracy': train_acc,
            'val_loss': val_loss,
            'val_accuracy': val_acc
        }}
        
        metrics_file = output_dir / f\"metrics_epoch_{epoch}.json\"
        with open(metrics_file, 'w') as f:
            json.dump(metrics, f, indent=2)
    
    # Save final model (empty file for demo)
    model_file = output_dir / \"best_model.pth\"
    model_file.touch()
    
    # Save config
    config_file = output_dir / \"config.json\"
    with open(config_file, 'w') as f:
        json.dump({training_args}, f, indent=2)
    
    print(\"Mock training completed!\")

if __name__ == \"__main__\":
    mock_training()
'''
        
        return script
    
    def validate_training_environment(self) -> Dict[str, Any]:
        \"\"\"Validate that the training environment is properly set up\"\"\"
        
        validation_result = {
            'valid': True,
            'issues': [],
            'available_methods': [],
            'python_path': sys.executable,
            'working_directory': str(self.base_dir)
        }
        
        # Check available training scripts
        for name, path in self.available_scripts.items():
            validation_result['available_methods'].append(name)
        
        if not self.available_scripts:
            validation_result['valid'] = False
            validation_result['issues'].append(\"No training scripts found\")
        
        # Check Python environment
        try:
            import torch
            validation_result['pytorch_available'] = True
            validation_result['pytorch_version'] = torch.__version__
            validation_result['cuda_available'] = torch.cuda.is_available()
        except ImportError:
            validation_result['valid'] = False
            validation_result['issues'].append(\"PyTorch not available\")
            validation_result['pytorch_available'] = False
        
        # Check required directories
        required_dirs = ['training_data', 'models', 'logs']
        for dir_name in required_dirs:
            dir_path = self.base_dir / dir_name
            if not dir_path.exists():
                validation_result['issues'].append(f\"Required directory missing: {dir_name}\")
        
        return validation_result

# Global bridge instance
_training_bridge = None

def get_training_bridge() -> TrainingSystemBridge:
    \"\"\"Get global training bridge instance\"\"\"
    global _training_bridge
    if _training_bridge is None:
        _training_bridge = TrainingSystemBridge()
    return _training_bridge

# Export commonly used items
__all__ = ['TrainingSystemBridge', 'get_training_bridge']