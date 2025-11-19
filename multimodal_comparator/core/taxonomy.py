"""
Taxonomy Management System for the Admin Training Dashboard.
Handles versioned taxonomy storage, validation, and API operations.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import logging

logger = logging.getLogger(__name__)

class TaxonomyValidationError(Exception):
    """Raised when taxonomy validation fails"""
    pass

class TaxonomyVersionError(Exception):
    """Raised when taxonomy version conflicts occur"""
    pass

@dataclass
class TaxonomyLabel:
    """Individual taxonomy label with metadata"""
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    aliases: List[str] = None
    deprecated: bool = False
    parent: Optional[str] = None
    
    def __post_init__(self):
        if self.aliases is None:
            self.aliases = []
        if self.display_name is None:
            self.display_name = self.name.replace('_', ' ').title()

@dataclass
class TaxonomyGroup:
    """Taxonomy group containing related labels"""
    name: str
    display_name: str
    description: str
    labels: Dict[str, TaxonomyLabel]
    color: Optional[str] = None
    icon: Optional[str] = None
    
    def add_label(self, label: TaxonomyLabel) -> None:
        """Add a label to this group"""
        self.labels[label.name] = label
    
    def remove_label(self, label_name: str) -> bool:
        """Remove a label from this group"""
        return self.labels.pop(label_name, None) is not None
    
    def get_label_names(self) -> List[str]:
        """Get all label names in this group"""
        return list(self.labels.keys())
    
    def get_active_labels(self) -> Dict[str, TaxonomyLabel]:
        """Get only non-deprecated labels"""
        return {name: label for name, label in self.labels.items() if not label.deprecated}

@dataclass
class TaxonomyMetadata:
    """Metadata for taxonomy version"""
    version: int
    created_at: str
    created_by: Optional[str] = None
    description: Optional[str] = None
    changelog: List[str] = None
    checksum: Optional[str] = None
    
    def __post_init__(self):
        if self.changelog is None:
            self.changelog = []

class TaxonomyManager:
    """Manages taxonomy versions, validation, and persistence"""
    
    def __init__(self, taxonomy_dir: str = "config"):
        self.taxonomy_dir = Path(taxonomy_dir)
        self.taxonomy_dir.mkdir(exist_ok=True)
        
        self.current_taxonomy: Optional['Taxonomy'] = None
        self.taxonomy_file = self.taxonomy_dir / "taxonomy.json"
        self.backup_dir = self.taxonomy_dir / "backups"
        self.backup_dir.mkdir(exist_ok=True)
        
        # Validation rules
        self.validation_rules = {
            'max_label_length': 50,
            'max_group_name_length': 30,
            'allowed_label_chars': r'^[a-z0-9_]+$',
            'allowed_group_chars': r'^[a-z0-9_]+$',
            'reserved_words': {'test', 'train', 'val', 'data', 'admin', 'system'},
            'max_groups': 20,
            'max_labels_per_group': 100
        }
    
    def load_taxonomy(self, version: Optional[int] = None) -> 'Taxonomy':
        """Load taxonomy from file, optionally specific version"""
        if version is None:
            # Load current taxonomy
            if self.taxonomy_file.exists():
                with open(self.taxonomy_file, 'r') as f:
                    data = json.load(f)
                self.current_taxonomy = Taxonomy.from_dict(data)
            else:
                # Create default taxonomy
                self.current_taxonomy = self._create_default_taxonomy()
                self.save_taxonomy(self.current_taxonomy)
        else:
            # Load specific version from backup
            backup_file = self.backup_dir / f"taxonomy_v{version}.json"
            if backup_file.exists():
                with open(backup_file, 'r') as f:
                    data = json.load(f)
                taxonomy = Taxonomy.from_dict(data)
                return taxonomy
            else:
                raise TaxonomyVersionError(f"Taxonomy version {version} not found")
        
        return self.current_taxonomy
    
    def save_taxonomy(self, taxonomy: 'Taxonomy', backup: bool = True) -> None:
        """Save taxonomy to file with optional backup"""
        # Validate before saving
        self._validate_taxonomy(taxonomy)
        
        # Update checksum
        taxonomy_dict = taxonomy.to_dict()
        taxonomy.metadata.checksum = self._calculate_checksum(taxonomy_dict)
        taxonomy_dict = taxonomy.to_dict()  # Refresh with new checksum
        
        # Backup current version if exists
        if backup and self.taxonomy_file.exists():
            self._backup_current_taxonomy()
        
        # Save new version
        with open(self.taxonomy_file, 'w') as f:
            json.dump(taxonomy_dict, f, indent=2, default=str)
        
        # Update current taxonomy
        self.current_taxonomy = taxonomy
        
        logger.info(f"Saved taxonomy version {taxonomy.metadata.version}")
    
    def create_new_version(self, changes: Dict[str, Any], created_by: str = None) -> 'Taxonomy':
        """Create new taxonomy version with changes"""
        if self.current_taxonomy is None:
            self.load_taxonomy()
        
        # Create new taxonomy based on current
        new_taxonomy = self.current_taxonomy.copy()
        new_taxonomy.metadata.version += 1
        new_taxonomy.metadata.created_at = datetime.utcnow().isoformat()
        new_taxonomy.metadata.created_by = created_by
        new_taxonomy.metadata.changelog = []
        
        # Apply changes
        changelog = []
        
        if 'groups' in changes:
            for group_name, group_changes in changes['groups'].items():
                if group_name not in new_taxonomy.groups:
                    # New group
                    if 'labels' in group_changes:
                        labels = {
                            name: TaxonomyLabel(name=name, **label_data) 
                            for name, label_data in group_changes['labels'].items()
                        }
                    else:
                        labels = {}
                    
                    new_group = TaxonomyGroup(
                        name=group_name,
                        display_name=group_changes.get('display_name', group_name.replace('_', ' ').title()),
                        description=group_changes.get('description', ''),
                        labels=labels,
                        color=group_changes.get('color'),
                        icon=group_changes.get('icon')
                    )
                    new_taxonomy.groups[group_name] = new_group
                    changelog.append(f"Added group: {group_name}")
                else:
                    # Update existing group
                    group = new_taxonomy.groups[group_name]
                    
                    if 'labels' in group_changes:
                        for label_name, label_data in group_changes['labels'].items():
                            if label_name not in group.labels:
                                # New label
                                group.labels[label_name] = TaxonomyLabel(name=label_name, **label_data)
                                changelog.append(f"Added label: {group_name}.{label_name}")
                            else:
                                # Update existing label
                                label = group.labels[label_name]
                                for key, value in label_data.items():
                                    if hasattr(label, key):
                                        setattr(label, key, value)
                                changelog.append(f"Updated label: {group_name}.{label_name}")
        
        if 'remove_labels' in changes:
            for group_name, label_names in changes['remove_labels'].items():
                if group_name in new_taxonomy.groups:
                    for label_name in label_names:
                        if new_taxonomy.groups[group_name].remove_label(label_name):
                            changelog.append(f"Removed label: {group_name}.{label_name}")
        
        if 'remove_groups' in changes:
            for group_name in changes['remove_groups']:
                if group_name in new_taxonomy.groups:
                    del new_taxonomy.groups[group_name]
                    changelog.append(f"Removed group: {group_name}")
        
        new_taxonomy.metadata.changelog = changelog
        
        # Save new version
        self.save_taxonomy(new_taxonomy)
        
        return new_taxonomy
    
    def get_taxonomy_history(self) -> List[Dict[str, Any]]:
        """Get history of all taxonomy versions"""
        history = []
        
        # Get all backup files
        backup_files = list(self.backup_dir.glob("taxonomy_v*.json"))
        backup_files.sort(key=lambda x: int(x.stem.split('_v')[1]))
        
        for backup_file in backup_files:
            try:
                with open(backup_file, 'r') as f:
                    data = json.load(f)
                    history.append({
                        'version': data['metadata']['version'],
                        'created_at': data['metadata']['created_at'],
                        'created_by': data['metadata'].get('created_by'),
                        'description': data['metadata'].get('description'),
                        'changelog': data['metadata'].get('changelog', []),
                        'file': str(backup_file)
                    })
            except Exception as e:
                logger.warning(f"Failed to read backup file {backup_file}: {e}")
        
        # Add current version
        if self.current_taxonomy:
            history.append({
                'version': self.current_taxonomy.metadata.version,
                'created_at': self.current_taxonomy.metadata.created_at,
                'created_by': self.current_taxonomy.metadata.created_by,
                'description': self.current_taxonomy.metadata.description,
                'changelog': self.current_taxonomy.metadata.changelog,
                'file': str(self.taxonomy_file),
                'is_current': True
            })
        
        return history
    
    def rollback_to_version(self, version: int, created_by: str = None) -> 'Taxonomy':
        """Rollback to a specific taxonomy version"""
        # Load the target version
        target_taxonomy = self.load_taxonomy(version)
        
        # Create new version based on target
        new_taxonomy = target_taxonomy.copy()
        new_taxonomy.metadata.version = self.current_taxonomy.metadata.version + 1
        new_taxonomy.metadata.created_at = datetime.utcnow().isoformat()
        new_taxonomy.metadata.created_by = created_by
        new_taxonomy.metadata.changelog = [f"Rolled back to version {version}"]
        
        # Save as new version
        self.save_taxonomy(new_taxonomy)
        
        return new_taxonomy
    
    def validate_label_path(self, group: str, label: str) -> Tuple[bool, Optional[str]]:
        """Validate if a group/label combination exists"""
        if self.current_taxonomy is None:
            self.load_taxonomy()
        
        if group not in self.current_taxonomy.groups:
            return False, f"Group '{group}' does not exist"
        
        if label not in self.current_taxonomy.groups[group].labels:
            return False, f"Label '{label}' does not exist in group '{group}'"
        
        label_obj = self.current_taxonomy.groups[group].labels[label]
        if label_obj.deprecated:
            return False, f"Label '{label}' in group '{group}' is deprecated"
        
        return True, None
    
    def get_all_labels(self, include_deprecated: bool = False) -> Dict[str, List[str]]:
        """Get all labels organized by group"""
        if self.current_taxonomy is None:
            self.load_taxonomy()
        
        result = {}
        for group_name, group in self.current_taxonomy.groups.items():
            if include_deprecated:
                result[group_name] = list(group.labels.keys())
            else:
                result[group_name] = [
                    name for name, label in group.labels.items() 
                    if not label.deprecated
                ]
        
        return result
    
    def search_labels(self, query: str, group: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for labels matching query"""
        if self.current_taxonomy is None:
            self.load_taxonomy()
        
        results = []
        query = query.lower()
        
        groups_to_search = [group] if group else list(self.current_taxonomy.groups.keys())
        
        for group_name in groups_to_search:
            if group_name not in self.current_taxonomy.groups:
                continue
                
            group_obj = self.current_taxonomy.groups[group_name]
            for label_name, label in group_obj.labels.items():
                if label.deprecated:
                    continue
                
                # Search in name, display name, description, and aliases
                searchable_text = [
                    label.name,
                    label.display_name or "",
                    label.description or "",
                    *label.aliases
                ]
                
                if any(query in text.lower() for text in searchable_text):
                    results.append({
                        'group': group_name,
                        'label': label_name,
                        'display_name': label.display_name,
                        'description': label.description,
                        'aliases': label.aliases
                    })
        
        return results
    
    def _validate_taxonomy(self, taxonomy: 'Taxonomy') -> None:
        """Validate taxonomy structure and content"""
        rules = self.validation_rules
        
        # Check number of groups
        if len(taxonomy.groups) > rules['max_groups']:
            raise TaxonomyValidationError(f"Too many groups: {len(taxonomy.groups)} > {rules['max_groups']}")
        
        # Validate each group
        for group_name, group in taxonomy.groups.items():
            # Group name validation
            if len(group_name) > rules['max_group_name_length']:
                raise TaxonomyValidationError(f"Group name too long: {group_name}")
            
            if group_name in rules['reserved_words']:
                raise TaxonomyValidationError(f"Group name is reserved: {group_name}")
            
            # Validate labels in group
            if len(group.labels) > rules['max_labels_per_group']:
                raise TaxonomyValidationError(f"Too many labels in group {group_name}: {len(group.labels)}")
            
            for label_name, label in group.labels.items():
                # Label name validation
                if len(label_name) > rules['max_label_length']:
                    raise TaxonomyValidationError(f"Label name too long: {label_name}")
                
                if label_name in rules['reserved_words']:
                    raise TaxonomyValidationError(f"Label name is reserved: {label_name}")
        
        logger.info("Taxonomy validation passed")
    
    def _backup_current_taxonomy(self) -> None:
        """Backup current taxonomy version"""
        if self.current_taxonomy:
            version = self.current_taxonomy.metadata.version
            backup_file = self.backup_dir / f"taxonomy_v{version}.json"
            
            # Copy current file to backup
            import shutil
            shutil.copy2(self.taxonomy_file, backup_file)
            
            logger.info(f"Backed up taxonomy version {version}")
    
    def _calculate_checksum(self, taxonomy_dict: Dict[str, Any]) -> str:
        """Calculate checksum for taxonomy"""
        # Remove checksum field for calculation
        taxonomy_copy = taxonomy_dict.copy()
        if 'metadata' in taxonomy_copy and 'checksum' in taxonomy_copy['metadata']:
            del taxonomy_copy['metadata']['checksum']
        
        # Convert to sorted JSON string for consistent hashing
        json_str = json.dumps(taxonomy_copy, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(json_str.encode()).hexdigest()
    
    def _create_default_taxonomy(self) -> 'Taxonomy':
        """Create default medical taxonomy"""
        metadata = TaxonomyMetadata(
            version=1,
            created_at=datetime.utcnow().isoformat(),
            created_by="system",
            description="Default medical taxonomy for multimodal data classification"
        )
        
        # Internal organs group
        internal_organs = TaxonomyGroup(
            name="internal_organs",
            display_name="Internal Organs",
            description="Internal organs and systems",
            labels={},
            color="#FF6B6B",
            icon="heart"
        )
        
        internal_labels = [
            ("heart", "Heart", "Cardiovascular system - heart muscle and chambers"),
            ("lungs", "Lungs", "Respiratory system - lung tissue and airways"),
            ("liver", "Liver", "Hepatic system - liver tissue and function"),
            ("kidney", "Kidneys", "Renal system - kidney tissue and function"),
            ("brain", "Brain", "Nervous system - brain tissue and structures"),
            ("pancreas", "Pancreas", "Endocrine system - pancreatic tissue"),
            ("stomach", "Stomach", "Digestive system - gastric tissue"),
            ("intestine", "Intestines", "Digestive system - intestinal tissue"),
            ("spleen", "Spleen", "Lymphatic system - splenic tissue"),
            ("gallbladder", "Gallbladder", "Hepatobiliary system - gallbladder tissue")
        ]
        
        for name, display, desc in internal_labels:
            internal_organs.labels[name] = TaxonomyLabel(
                name=name,
                display_name=display,
                description=desc
            )
        
        # External body group
        external_body = TaxonomyGroup(
            name="external_body",
            display_name="External Body",
            description="External body parts and features",
            labels={},
            color="#4ECDC4",
            icon="body"
        )
        
        external_labels = [
            ("skin", "Skin", "Integumentary system - skin tissue and conditions"),
            ("eye", "Eyes", "Visual system - eye structures and vision"),
            ("ear", "Ears", "Auditory system - ear structures and hearing"),
            ("nose", "Nose", "Respiratory system - nasal structures"),
            ("mouth", "Mouth", "Oral cavity - mouth, teeth, and oral structures"),
            ("hand", "Hands", "Appendicular system - hand structures and function"),
            ("foot", "Feet", "Appendicular system - foot structures and function"),
            ("hair", "Hair", "Integumentary system - hair and scalp"),
            ("nail", "Nails", "Integumentary system - nail structures"),
            ("face", "Face", "Craniofacial system - facial structures")
        ]
        
        for name, display, desc in external_labels:
            external_body.labels[name] = TaxonomyLabel(
                name=name,
                display_name=display,
                description=desc
            )
        
        # Create taxonomy
        taxonomy = Taxonomy(
            metadata=metadata,
            groups={
                "internal_organs": internal_organs,
                "external_body": external_body
            }
        )
        
        return taxonomy

@dataclass
class Taxonomy:
    """Complete taxonomy structure with metadata and groups"""
    metadata: TaxonomyMetadata
    groups: Dict[str, TaxonomyGroup]
    
    def copy(self) -> 'Taxonomy':
        """Create a deep copy of the taxonomy"""
        return Taxonomy.from_dict(self.to_dict())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert taxonomy to dictionary"""
        return {
            'metadata': asdict(self.metadata),
            'groups': {
                name: {
                    'name': group.name,
                    'display_name': group.display_name,
                    'description': group.description,
                    'color': group.color,
                    'icon': group.icon,
                    'labels': {
                        label_name: asdict(label)
                        for label_name, label in group.labels.items()
                    }
                }
                for name, group in self.groups.items()
            }
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Taxonomy':
        """Create taxonomy from dictionary"""
        metadata = TaxonomyMetadata(**data['metadata'])
        
        groups = {}
        for group_name, group_data in data['groups'].items():
            labels = {}
            for label_name, label_data in group_data['labels'].items():
                labels[label_name] = TaxonomyLabel(**label_data)
            
            groups[group_name] = TaxonomyGroup(
                name=group_data['name'],
                display_name=group_data['display_name'],
                description=group_data['description'],
                labels=labels,
                color=group_data.get('color'),
                icon=group_data.get('icon')
            )
        
        return cls(metadata=metadata, groups=groups)
    
    def get_version(self) -> int:
        """Get taxonomy version"""
        return self.metadata.version
    
    def get_all_group_names(self) -> List[str]:
        """Get all group names"""
        return list(self.groups.keys())
    
    def get_group_labels(self, group_name: str) -> List[str]:
        """Get all labels for a group"""
        if group_name in self.groups:
            return list(self.groups[group_name].labels.keys())
        return []
    
    def get_stats(self) -> Dict[str, Any]:
        """Get taxonomy statistics"""
        total_labels = sum(len(group.labels) for group in self.groups.values())
        active_labels = sum(
            len(group.get_active_labels()) for group in self.groups.values()
        )
        deprecated_labels = total_labels - active_labels
        
        return {
            'version': self.metadata.version,
            'total_groups': len(self.groups),
            'total_labels': total_labels,
            'active_labels': active_labels,
            'deprecated_labels': deprecated_labels,
            'groups': {
                name: {
                    'total_labels': len(group.labels),
                    'active_labels': len(group.get_active_labels()),
                    'deprecated_labels': len(group.labels) - len(group.get_active_labels())
                }
                for name, group in self.groups.items()
            }
        }

# Global taxonomy manager instance
_taxonomy_manager: Optional[TaxonomyManager] = None

def get_taxonomy_manager() -> TaxonomyManager:
    """Get global taxonomy manager instance"""
    global _taxonomy_manager
    if _taxonomy_manager is None:
        _taxonomy_manager = TaxonomyManager()
    return _taxonomy_manager

# Export commonly used items
__all__ = [
    'TaxonomyManager', 'Taxonomy', 'TaxonomyGroup', 'TaxonomyLabel', 'TaxonomyMetadata',
    'TaxonomyValidationError', 'TaxonomyVersionError',
    'get_taxonomy_manager'
]