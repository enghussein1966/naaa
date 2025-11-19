"""
Sample Manager for Medical AI Training
Manages training samples, datasets, and data augmentation
"""

import os
import json
import numpy as np
from typing import Dict, Any, List, Tuple, Optional
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SampleManager:
    """
    Manages medical training samples and datasets
    """
    
    def __init__(self, samples_dir: str = "./samples"):
        """
        Initialize sample manager
        
        Args:
            samples_dir: Directory containing samples
        """
        self.samples_dir = Path(samples_dir)
        self.samples_dir.mkdir(parents=True, exist_ok=True)
        
        # Sample categories
        self.categories = {
            'xray': self.samples_dir / 'xray',
            'mri': self.samples_dir / 'mri',
            'ct': self.samples_dir / 'ct',
            'ecg': self.samples_dir / 'ecg',
            'lab_reports': self.samples_dir / 'lab_reports',
            'genomic_sequences': self.samples_dir / 'genomic_sequences'
        }
        
        # Create category directories
        for category_dir in self.categories.values():
            category_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("Sample Manager initialized")
    
    def generate_sample_xray_data(self, num_samples: int = 100) -> Dict[str, Any]:
        """
        Generate sample X-ray training data
        
        Args:
            num_samples: Number of samples to generate
            
        Returns:
            Generation results
        """
        try:
            logger.info(f"Generating {num_samples} X-ray samples")
            
            samples = []
            for i in range(num_samples):
                # Simulate X-ray image (256x256)
                image = np.random.rand(256, 256) * 255
                label = np.random.choice(['Normal', 'Pneumonia', 'COVID-19', 'Tuberculosis'])
                
                sample = {
                    'id': f'xray_{i:04d}',
                    'image_shape': image.shape,
                    'label': label,
                    'file_path': str(self.categories['xray'] / f'sample_{i:04d}.npy')
                }
                
                # Save sample
                np.save(sample['file_path'], image)
                samples.append(sample)
            
            # Save metadata
            metadata_file = self.categories['xray'] / 'metadata.json'
            with open(metadata_file, 'w') as f:
                json.dump(samples, f, indent=2)
            
            logger.info(f"Generated {num_samples} X-ray samples")
            
            return {
                'success': True,
                'num_samples': num_samples,
                'category': 'xray',
                'metadata_file': str(metadata_file)
            }
            
        except Exception as e:
            logger.error(f"Error generating X-ray samples: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_sample_mri_data(self, num_samples: int = 50) -> Dict[str, Any]:
        """
        Generate sample MRI training data
        
        Args:
            num_samples: Number of samples to generate
            
        Returns:
            Generation results
        """
        try:
            logger.info(f"Generating {num_samples} MRI samples")
            
            samples = []
            for i in range(num_samples):
                # Simulate 3D MRI volume (64x64x64)
                volume = np.random.rand(64, 64, 64) * 255
                mask = np.random.randint(0, 3, (64, 64, 64))  # 0: background, 1: brain, 2: tumor
                
                sample = {
                    'id': f'mri_{i:04d}',
                    'volume_shape': volume.shape,
                    'mask_shape': mask.shape,
                    'has_tumor': bool(np.any(mask == 2)),
                    'image_path': str(self.categories['mri'] / f'volume_{i:04d}.npy'),
                    'mask_path': str(self.categories['mri'] / f'mask_{i:04d}.npy')
                }
                
                # Save sample
                np.save(sample['image_path'], volume)
                np.save(sample['mask_path'], mask)
                samples.append(sample)
            
            # Save metadata
            metadata_file = self.categories['mri'] / 'metadata.json'
            with open(metadata_file, 'w') as f:
                json.dump(samples, f, indent=2)
            
            logger.info(f"Generated {num_samples} MRI samples")
            
            return {
                'success': True,
                'num_samples': num_samples,
                'category': 'mri',
                'metadata_file': str(metadata_file)
            }
            
        except Exception as e:
            logger.error(f"Error generating MRI samples: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_sample_ecg_data(self, num_samples: int = 200) -> Dict[str, Any]:
        """
        Generate sample ECG training data
        
        Args:
            num_samples: Number of samples to generate
            
        Returns:
            Generation results
        """
        try:
            logger.info(f"Generating {num_samples} ECG samples")
            
            samples = []
            labels = ['Normal', 'AFib', 'VTach', 'Bradycardia', 'Tachycardia']
            
            for i in range(num_samples):
                # Simulate 12-lead ECG (12 leads x 5000 samples)
                ecg_signal = np.random.randn(12, 5000)
                label = np.random.choice(labels)
                
                sample = {
                    'id': f'ecg_{i:04d}',
                    'signal_shape': ecg_signal.shape,
                    'label': label,
                    'duration_seconds': 10,
                    'sampling_rate': 500,
                    'file_path': str(self.categories['ecg'] / f'signal_{i:04d}.npy')
                }
                
                # Save sample
                np.save(sample['file_path'], ecg_signal)
                samples.append(sample)
            
            # Save metadata
            metadata_file = self.categories['ecg'] / 'metadata.json'
            with open(metadata_file, 'w') as f:
                json.dump(samples, f, indent=2)
            
            logger.info(f"Generated {num_samples} ECG samples")
            
            return {
                'success': True,
                'num_samples': num_samples,
                'category': 'ecg',
                'metadata_file': str(metadata_file)
            }
            
        except Exception as e:
            logger.error(f"Error generating ECG samples: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_sample_lab_reports(self, num_samples: int = 150) -> Dict[str, Any]:
        """
        Generate sample lab report data
        
        Args:
            num_samples: Number of samples to generate
            
        Returns:
            Generation results
        """
        try:
            logger.info(f"Generating {num_samples} lab report samples")
            
            samples = []
            
            for i in range(num_samples):
                # Simulate lab values
                report = {
                    'id': f'lab_{i:04d}',
                    'patient_id': f'P{i:06d}',
                    'cbc': {
                        'wbc': round(np.random.uniform(4.0, 11.0), 2),
                        'rbc': round(np.random.uniform(4.5, 6.0), 2),
                        'hemoglobin': round(np.random.uniform(12.0, 18.0), 2),
                        'platelets': round(np.random.uniform(150, 400), 0)
                    },
                    'liver': {
                        'alt': round(np.random.uniform(7, 56), 1),
                        'ast': round(np.random.uniform(10, 40), 1),
                        'bilirubin': round(np.random.uniform(0.1, 1.2), 2)
                    },
                    'kidney': {
                        'creatinine': round(np.random.uniform(0.6, 1.2), 2),
                        'bun': round(np.random.uniform(7, 20), 1),
                        'egfr': round(np.random.uniform(60, 120), 0)
                    }
                }
                
                # Save report
                report_file = self.categories['lab_reports'] / f'report_{i:04d}.json'
                with open(report_file, 'w') as f:
                    json.dump(report, f, indent=2)
                
                samples.append({
                    'id': report['id'],
                    'file_path': str(report_file)
                })
            
            # Save metadata
            metadata_file = self.categories['lab_reports'] / 'metadata.json'
            with open(metadata_file, 'w') as f:
                json.dump(samples, f, indent=2)
            
            logger.info(f"Generated {num_samples} lab report samples")
            
            return {
                'success': True,
                'num_samples': num_samples,
                'category': 'lab_reports',
                'metadata_file': str(metadata_file)
            }
            
        except Exception as e:
            logger.error(f"Error generating lab reports: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_sample_genomic_data(self, num_samples: int = 30) -> Dict[str, Any]:
        """
        Generate sample genomic sequence data
        
        Args:
            num_samples: Number of samples to generate
            
        Returns:
            Generation results
        """
        try:
            logger.info(f"Generating {num_samples} genomic samples")
            
            samples = []
            bases = ['A', 'T', 'G', 'C']
            
            for i in range(num_samples):
                # Simulate DNA sequence
                sequence_length = 10000
                sequence = ''.join(np.random.choice(bases, sequence_length))
                
                # Simulate variants
                num_variants = np.random.randint(5, 20)
                variants = []
                for v in range(num_variants):
                    pos = np.random.randint(0, sequence_length)
                    ref = sequence[pos]
                    alt = np.random.choice([b for b in bases if b != ref])
                    variants.append({
                        'position': pos,
                        'ref': ref,
                        'alt': alt,
                        'quality': round(np.random.uniform(30, 99), 1)
                    })
                
                sample = {
                    'id': f'genomic_{i:04d}',
                    'sequence_length': sequence_length,
                    'num_variants': num_variants,
                    'sequence_file': str(self.categories['genomic_sequences'] / f'sequence_{i:04d}.txt'),
                    'variants_file': str(self.categories['genomic_sequences'] / f'variants_{i:04d}.json')
                }
                
                # Save sequence
                with open(sample['sequence_file'], 'w') as f:
                    f.write(sequence)
                
                # Save variants
                with open(sample['variants_file'], 'w') as f:
                    json.dump(variants, f, indent=2)
                
                samples.append(sample)
            
            # Save metadata
            metadata_file = self.categories['genomic_sequences'] / 'metadata.json'
            with open(metadata_file, 'w') as f:
                json.dump(samples, f, indent=2)
            
            logger.info(f"Generated {num_samples} genomic samples")
            
            return {
                'success': True,
                'num_samples': num_samples,
                'category': 'genomic_sequences',
                'metadata_file': str(metadata_file)
            }
            
        except Exception as e:
            logger.error(f"Error generating genomic samples: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_all_samples(self) -> Dict[str, Any]:
        """
        Generate all sample types
        
        Returns:
            Generation summary
        """
        results = {
            'xray': self.generate_sample_xray_data(100),
            'mri': self.generate_sample_mri_data(50),
            'ecg': self.generate_sample_ecg_data(200),
            'lab_reports': self.generate_sample_lab_reports(150),
            'genomic': self.generate_sample_genomic_data(30)
        }
        
        total_samples = sum(r.get('num_samples', 0) for r in results.values() if r.get('success'))
        
        return {
            'success': True,
            'total_samples': total_samples,
            'results': results,
            'message': f'Generated {total_samples} samples across all categories'
        }


# Example usage
if __name__ == "__main__":
    manager = SampleManager()
    result = manager.generate_all_samples()
    print(json.dumps(result, indent=2))
