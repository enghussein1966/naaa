"""
Data Splitting System for the Admin Training Dashboard.
Implements stratified data splitting with deterministic hash-based allocation.
"""

import hashlib
import random
from collections import defaultdict, Counter
from typing import Dict, List, Tuple, Optional, Any, Set
from dataclasses import dataclass
from pathlib import Path
import json
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class SplitStrategy(str, Enum):
    """Data splitting strategies"""
    STRATIFIED = "stratified"  # Maintain class distribution
    RANDOM = "random"         # Pure random split
    TEMPORAL = "temporal"     # Time-based split
    USER_DEFINED = "user_defined"  # Manually specified splits

@dataclass
class SplitConfig:
    """Configuration for data splitting"""
    train_ratio: float = 0.8
    val_ratio: float = 0.1
    test_ratio: float = 0.1
    strategy: SplitStrategy = SplitStrategy.STRATIFIED
    random_seed: int = 42
    min_samples_per_split: int = 1
    ensure_minimum_per_class: bool = True
    
    def __post_init__(self):
        # Validate ratios sum to 1.0
        total = self.train_ratio + self.val_ratio + self.test_ratio
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"Split ratios must sum to 1.0, got {total}")
        
        # Validate individual ratios
        if any(r < 0 or r > 1 for r in [self.train_ratio, self.val_ratio, self.test_ratio]):
            raise ValueError("Split ratios must be between 0 and 1")

@dataclass
class SplitResult:
    """Result of data splitting operation"""
    train_files: List[str]
    val_files: List[str]
    test_files: List[str]
    
    # Statistics
    total_files: int
    train_count: int
    val_count: int
    test_count: int
    
    # Class distribution
    class_distribution: Dict[str, Dict[str, int]]  # {split: {class: count}}
    
    # Metadata
    config: SplitConfig
    deterministic_seed: str
    timestamp: str

class DataSplitter:
    """Handles stratified data splitting with deterministic allocation"""
    
    def __init__(self, config: SplitConfig = None):
        self.config = config or SplitConfig()
        
    def split_dataset(
        self,
        files: List[str],
        labels: List[str],
        file_identifiers: Optional[List[str]] = None
    ) -> SplitResult:
        """
        Split dataset into train/val/test sets with stratification.
        
        Args:
            files: List of file paths
            labels: List of corresponding labels/classes
            file_identifiers: Optional list of unique identifiers for deterministic splitting
        
        Returns:
            SplitResult with split files and statistics
        """
        if len(files) != len(labels):
            raise ValueError("Number of files must match number of labels")
        
        if file_identifiers and len(file_identifiers) != len(files):
            raise ValueError("Number of file identifiers must match number of files")
        
        # Use filenames as identifiers if not provided
        if file_identifiers is None:
            file_identifiers = [Path(f).name for f in files]
        
        # Create file info tuples
        file_info = list(zip(files, labels, file_identifiers))
        
        # Split based on strategy
        if self.config.strategy == SplitStrategy.STRATIFIED:
            return self._stratified_split(file_info)
        elif self.config.strategy == SplitStrategy.RANDOM:
            return self._random_split(file_info)
        elif self.config.strategy == SplitStrategy.TEMPORAL:
            return self._temporal_split(file_info)
        else:
            raise ValueError(f"Unsupported split strategy: {self.config.strategy}")
    
    def split_by_hash(
        self,
        files: List[str],
        labels: List[str],
        hash_function: str = "md5"
    ) -> SplitResult:
        """
        Split dataset using deterministic hash-based allocation.
        Files with same content will always go to same split.
        
        Args:
            files: List of file paths
            labels: List of corresponding labels/classes
            hash_function: Hash function to use ('md5', 'sha1', 'sha256')
        
        Returns:
            SplitResult with split files and statistics
        """
        # Calculate file hashes for deterministic splitting
        file_hashes = []
        for file_path in files:
            file_hash = self._calculate_file_hash(file_path, hash_function)
            file_hashes.append(file_hash)
        
        return self.split_dataset(files, labels, file_hashes)
    
    def validate_split_balance(
        self,
        labels: List[str],
        split_assignments: List[str]
    ) -> Dict[str, Any]:
        """
        Validate that split maintains good class balance.
        
        Args:
            labels: List of class labels
            split_assignments: List of split assignments ('train', 'val', 'test')
        
        Returns:
            Dictionary with balance statistics and warnings
        """
        # Count class distribution per split
        class_counts = defaultdict(lambda: defaultdict(int))
        for label, split in zip(labels, split_assignments):
            class_counts[split][label] += 1
        
        # Calculate balance metrics
        balance_stats = {}
        warnings = []
        
        # Overall class distribution
        total_class_counts = Counter(labels)
        
        for class_label, total_count in total_class_counts.items():
            class_stats = {}
            
            for split in ['train', 'val', 'test']:
                split_count = class_counts[split][class_label]
                expected_count = total_count * getattr(self.config, f"{split}_ratio")
                
                class_stats[split] = {
                    'count': split_count,
                    'expected': expected_count,
                    'ratio': split_count / total_count if total_count > 0 else 0,
                    'deviation': abs(split_count - expected_count) / expected_count if expected_count > 0 else 0
                }
                
                # Check for problems
                if split_count == 0 and expected_count > 0.5:
                    warnings.append(f"Class '{class_label}' missing from {split} split")
                elif class_stats[split]['deviation'] > 0.3:  # More than 30% deviation
                    warnings.append(f"Class '{class_label}' poorly balanced in {split} split")
            
            balance_stats[class_label] = class_stats
        
        return {
            'balance_stats': balance_stats,
            'warnings': warnings,
            'total_classes': len(total_class_counts),
            'class_distribution': dict(total_class_counts)
        }
    
    def _stratified_split(self, file_info: List[Tuple[str, str, str]]) -> SplitResult:
        """Perform stratified splitting maintaining class distribution"""
        # Group files by class
        class_groups = defaultdict(list)
        for file_path, label, identifier in file_info:
            class_groups[label].append((file_path, identifier))
        
        train_files, val_files, test_files = [], [], []
        class_distribution = {'train': {}, 'val': {}, 'test': {}}
        
        # Split each class proportionally
        for class_label, class_files in class_groups.items():
            n_files = len(class_files)
            
            # Calculate split sizes
            n_train = max(self.config.min_samples_per_split, 
                         int(n_files * self.config.train_ratio))
            n_val = max(self.config.min_samples_per_split, 
                       int(n_files * self.config.val_ratio))
            n_test = n_files - n_train - n_val
            
            # Ensure minimum samples if required
            if self.config.ensure_minimum_per_class:
                if n_test < self.config.min_samples_per_split and n_files >= 3:
                    # Adjust splits to ensure minimum in each
                    n_test = self.config.min_samples_per_split
                    remaining = n_files - n_test
                    n_train = max(self.config.min_samples_per_split,
                                 int(remaining * self.config.train_ratio / 
                                     (self.config.train_ratio + self.config.val_ratio)))
                    n_val = remaining - n_train
            
            # Sort files by identifier for deterministic ordering
            class_files.sort(key=lambda x: x[1])  # Sort by identifier
            
            # Use deterministic hash-based assignment
            split_assignments = self._assign_files_deterministically(
                [f[1] for f in class_files], n_train, n_val, n_test
            )
            
            # Assign files to splits
            for (file_path, identifier), split in zip(class_files, split_assignments):
                if split == 'train':
                    train_files.append(file_path)
                elif split == 'val':
                    val_files.append(file_path)
                else:  # test
                    test_files.append(file_path)
            
            # Record class distribution
            split_counts = Counter(split_assignments)
            class_distribution['train'][class_label] = split_counts.get('train', 0)
            class_distribution['val'][class_label] = split_counts.get('val', 0)
            class_distribution['test'][class_label] = split_counts.get('test', 0)
        
        return self._create_split_result(
            train_files, val_files, test_files, class_distribution
        )
    
    def _random_split(self, file_info: List[Tuple[str, str, str]]) -> SplitResult:
        """Perform random splitting"""
        # Set random seed for reproducibility
        random.seed(self.config.random_seed)
        
        # Shuffle files
        file_info_copy = file_info.copy()
        random.shuffle(file_info_copy)
        
        # Calculate split indices
        n_total = len(file_info_copy)
        n_train = int(n_total * self.config.train_ratio)
        n_val = int(n_total * self.config.val_ratio)
        
        # Split files
        train_info = file_info_copy[:n_train]
        val_info = file_info_copy[n_train:n_train + n_val]
        test_info = file_info_copy[n_train + n_val:]
        
        # Extract file paths and calculate class distribution
        train_files = [f[0] for f in train_info]
        val_files = [f[0] for f in val_info]
        test_files = [f[0] for f in test_info]
        
        class_distribution = {
            'train': Counter(f[1] for f in train_info),
            'val': Counter(f[1] for f in val_info),
            'test': Counter(f[1] for f in test_info)
        }
        
        return self._create_split_result(
            train_files, val_files, test_files, class_distribution
        )
    
    def _temporal_split(self, file_info: List[Tuple[str, str, str]]) -> SplitResult:
        """Perform temporal splitting (assumes files are ordered by time)"""
        # Calculate split indices
        n_total = len(file_info)
        n_train = int(n_total * self.config.train_ratio)
        n_val = int(n_total * self.config.val_ratio)
        
        # Split chronologically
        train_info = file_info[:n_train]
        val_info = file_info[n_train:n_train + n_val]
        test_info = file_info[n_train + n_val:]
        
        # Extract file paths and calculate class distribution
        train_files = [f[0] for f in train_info]
        val_files = [f[0] for f in val_info]
        test_files = [f[0] for f in test_info]
        
        class_distribution = {
            'train': Counter(f[1] for f in train_info),
            'val': Counter(f[1] for f in val_info),
            'test': Counter(f[1] for f in test_info)
        }
        
        return self._create_split_result(
            train_files, val_files, test_files, class_distribution
        )
    
    def _assign_files_deterministically(
        self,
        identifiers: List[str],
        n_train: int,
        n_val: int,
        n_test: int
    ) -> List[str]:
        """Assign files to splits using deterministic hash-based method"""
        # Create deterministic assignments based on hash of identifier
        assignments = []
        
        for identifier in identifiers:
            # Create hash of identifier + config for determinism
            hash_input = f"{identifier}_{self.config.random_seed}_{self.config.train_ratio}_{self.config.val_ratio}"
            hash_value = int(hashlib.md5(hash_input.encode()).hexdigest(), 16)
            
            # Normalize hash to [0, 1)
            normalized_hash = (hash_value % 1000000) / 1000000.0
            
            # Assign based on thresholds
            if normalized_hash < self.config.train_ratio:
                assignments.append('train')
            elif normalized_hash < self.config.train_ratio + self.config.val_ratio:
                assignments.append('val')
            else:
                assignments.append('test')
        
        # Adjust assignments to meet exact counts
        actual_counts = Counter(assignments)
        
        # If we need to adjust counts, use a more precise method
        if (actual_counts['train'] != n_train or 
            actual_counts['val'] != n_val or 
            actual_counts['test'] != n_test):
            
            # Sort by hash value for consistent ordering
            hash_values = []
            for identifier in identifiers:
                hash_input = f"{identifier}_{self.config.random_seed}"
                hash_value = int(hashlib.md5(hash_input.encode()).hexdigest(), 16)
                hash_values.append((hash_value, identifier))
            
            hash_values.sort()
            
            # Assign based on position in sorted list
            new_assignments = []
            for i, (_, identifier) in enumerate(hash_values):
                if i < n_train:
                    new_assignments.append('train')
                elif i < n_train + n_val:
                    new_assignments.append('val')
                else:
                    new_assignments.append('test')
            
            # Create mapping back to original order
            identifier_to_assignment = {
                identifier: assignment 
                for (_, identifier), assignment in zip(hash_values, new_assignments)
            }
            
            assignments = [identifier_to_assignment[identifier] for identifier in identifiers]
        
        return assignments
    
    def _calculate_file_hash(self, file_path: str, algorithm: str = "md5") -> str:
        """Calculate hash of file content"""
        if algorithm.lower() == "md5":
            hash_obj = hashlib.md5()
        elif algorithm.lower() == "sha1":
            hash_obj = hashlib.sha1()
        elif algorithm.lower() == "sha256":
            hash_obj = hashlib.sha256()
        else:
            raise ValueError(f"Unsupported hash algorithm: {algorithm}")
        
        try:
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except Exception as e:
            logger.warning(f"Failed to calculate hash for {file_path}: {e}")
            # Fallback to filename hash
            return hashlib.md5(Path(file_path).name.encode()).hexdigest()
    
    def _create_split_result(
        self,
        train_files: List[str],
        val_files: List[str],
        test_files: List[str],
        class_distribution: Dict[str, Dict[str, int]]
    ) -> SplitResult:
        """Create SplitResult object"""
        from datetime import datetime
        
        # Generate deterministic seed for this split
        config_str = f"{self.config.train_ratio}_{self.config.val_ratio}_{self.config.test_ratio}_{self.config.random_seed}"
        deterministic_seed = hashlib.md5(config_str.encode()).hexdigest()[:16]
        
        return SplitResult(
            train_files=train_files,
            val_files=val_files,
            test_files=test_files,
            total_files=len(train_files) + len(val_files) + len(test_files),
            train_count=len(train_files),
            val_count=len(val_files),
            test_count=len(test_files),
            class_distribution=class_distribution,
            config=self.config,
            deterministic_seed=deterministic_seed,
            timestamp=datetime.utcnow().isoformat()
        )

class DatasetSplitManager:
    """Manages dataset splits with persistence and validation"""
    
    def __init__(self, base_path: str = "training_data"):
        self.base_path = Path(base_path)
        self.splits_dir = self.base_path / "_splits"
        self.splits_dir.mkdir(exist_ok=True)
    
    def create_split(
        self,
        dataset_id: str,
        files: List[str],
        labels: List[str],
        config: SplitConfig = None
    ) -> SplitResult:
        """Create and save a dataset split"""
        splitter = DataSplitter(config or SplitConfig())
        result = splitter.split_dataset(files, labels)
        
        # Save split configuration and results
        self._save_split_result(dataset_id, result)
        
        return result
    
    def load_split(self, dataset_id: str) -> Optional[SplitResult]:
        """Load saved split result"""
        split_file = self.splits_dir / f"{dataset_id}.json"
        
        if not split_file.exists():
            return None
        
        try:
            with open(split_file, 'r') as f:
                data = json.load(f)
            
            # Reconstruct SplitResult
            config = SplitConfig(**data['config'])
            result = SplitResult(
                train_files=data['train_files'],
                val_files=data['val_files'],
                test_files=data['test_files'],
                total_files=data['total_files'],
                train_count=data['train_count'],
                val_count=data['val_count'],
                test_count=data['test_count'],
                class_distribution=data['class_distribution'],
                config=config,
                deterministic_seed=data['deterministic_seed'],
                timestamp=data['timestamp']
            )
            
            return result
        
        except Exception as e:
            logger.error(f"Failed to load split for dataset {dataset_id}: {e}")
            return None
    
    def validate_split_integrity(self, dataset_id: str) -> Dict[str, Any]:
        """Validate that split files still exist and are accessible"""
        split_result = self.load_split(dataset_id)
        if not split_result:
            return {'valid': False, 'error': 'Split not found'}
        
        validation_result = {
            'valid': True,
            'missing_files': [],
            'file_count_mismatch': False,
            'splits': {}
        }
        
        # Check each split
        for split_name in ['train', 'val', 'test']:
            files = getattr(split_result, f"{split_name}_files")
            missing = []
            
            for file_path in files:
                if not Path(file_path).exists():
                    missing.append(file_path)
            
            validation_result['splits'][split_name] = {
                'total_files': len(files),
                'missing_files': len(missing),
                'missing_list': missing
            }
            
            validation_result['missing_files'].extend(missing)
        
        # Check if total counts match
        expected_total = split_result.train_count + split_result.val_count + split_result.test_count
        if expected_total != split_result.total_files:
            validation_result['file_count_mismatch'] = True
            validation_result['valid'] = False
        
        if validation_result['missing_files']:
            validation_result['valid'] = False
        
        return validation_result
    
    def regenerate_split(
        self,
        dataset_id: str,
        files: List[str],
        labels: List[str],
        preserve_config: bool = True
    ) -> SplitResult:
        """Regenerate split, optionally preserving original configuration"""
        config = SplitConfig()
        
        if preserve_config:
            existing_split = self.load_split(dataset_id)
            if existing_split:
                config = existing_split.config
        
        return self.create_split(dataset_id, files, labels, config)
    
    def get_split_statistics(self, dataset_id: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive statistics for a dataset split"""
        split_result = self.load_split(dataset_id)
        if not split_result:
            return None
        
        # Calculate class balance statistics
        all_labels = []
        split_assignments = []
        
        for split_name in ['train', 'val', 'test']:
            for class_label, count in split_result.class_distribution[split_name].items():
                all_labels.extend([class_label] * count)
                split_assignments.extend([split_name] * count)
        
        splitter = DataSplitter(split_result.config)
        balance_stats = splitter.validate_split_balance(all_labels, split_assignments)
        
        return {
            'split_info': {
                'dataset_id': dataset_id,
                'total_files': split_result.total_files,
                'train_count': split_result.train_count,
                'val_count': split_result.val_count,
                'test_count': split_result.test_count,
                'created_at': split_result.timestamp
            },
            'configuration': {
                'strategy': split_result.config.strategy,
                'train_ratio': split_result.config.train_ratio,
                'val_ratio': split_result.config.val_ratio,
                'test_ratio': split_result.config.test_ratio,
                'random_seed': split_result.config.random_seed
            },
            'class_distribution': split_result.class_distribution,
            'balance_analysis': balance_stats
        }
    
    def _save_split_result(self, dataset_id: str, result: SplitResult):
        """Save split result to JSON file"""
        split_file = self.splits_dir / f"{dataset_id}.json"
        
        # Convert to serializable format
        data = {
            'train_files': result.train_files,
            'val_files': result.val_files,
            'test_files': result.test_files,
            'total_files': result.total_files,
            'train_count': result.train_count,
            'val_count': result.val_count,
            'test_count': result.test_count,
            'class_distribution': result.class_distribution,
            'config': {
                'train_ratio': result.config.train_ratio,
                'val_ratio': result.config.val_ratio,
                'test_ratio': result.config.test_ratio,
                'strategy': result.config.strategy,
                'random_seed': result.config.random_seed,
                'min_samples_per_split': result.config.min_samples_per_split,
                'ensure_minimum_per_class': result.config.ensure_minimum_per_class
            },
            'deterministic_seed': result.deterministic_seed,
            'timestamp': result.timestamp
        }
        
        try:
            with open(split_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save split for dataset {dataset_id}: {e}")

# Global split manager instance
_split_manager: Optional[DatasetSplitManager] = None

def get_split_manager(base_path: str = "training_data") -> DatasetSplitManager:
    """Get global split manager instance"""
    global _split_manager
    if _split_manager is None:
        _split_manager = DatasetSplitManager(base_path)
    return _split_manager

# Export commonly used items
__all__ = [
    'DataSplitter', 'DatasetSplitManager', 'SplitConfig', 'SplitResult', 'SplitStrategy',
    'get_split_manager'
]