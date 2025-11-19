"""
Test configuration for the test suite
"""

import pytest
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

@pytest.fixture
def sample_text_files():
    """Fixture providing paths to sample text files"""
    samples_dir = project_root / "data" / "samples"
    return {
        "text1": str(samples_dir / "sample_text1.txt"),
        "text2": str(samples_dir / "sample_text2.txt"),
        "text3": str(samples_dir / "sample_text3.txt")
    }

@pytest.fixture
def temp_database():
    """Fixture providing a temporary database for testing"""
    import tempfile
    import os
    from database.connection import DatabaseManager
    
    db_fd, db_path = tempfile.mkstemp()
    db_url = f"sqlite:///{db_path}"
    
    db_manager = DatabaseManager(db_url)
    db_manager.create_tables()
    
    yield db_manager
    
    # Cleanup
    os.close(db_fd)
    os.unlink(db_path)