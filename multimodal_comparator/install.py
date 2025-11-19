#!/usr/bin/env python3
"""
Installation script for Multimodal Comparator
Handles setup, dependency installation, and configuration
"""

import os
import sys
import subprocess
import platform
import argparse
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    else:
        print(f"✅ Python version: {sys.version.split()[0]}")

def check_pip():
    """Check if pip is available"""
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], 
                      capture_output=True, check=True)
        print("✅ pip is available")
        return True
    except subprocess.CalledProcessError:
        print("❌ Error: pip is not available")
        return False

def install_requirements(dev=False):
    """Install Python requirements"""
    print("\n📦 Installing Python dependencies...")
    
    requirements_file = "requirements.txt"
    if dev and Path("requirements-dev.txt").exists():
        requirements_file = "requirements-dev.txt"
    
    try:
        cmd = [sys.executable, "-m", "pip", "install", "-r", requirements_file]
        subprocess.run(cmd, check=True)
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        result = subprocess.run(["ffmpeg", "-version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ FFmpeg is installed")
            return True
    except FileNotFoundError:
        pass
    
    print("⚠️  FFmpeg not found (required for video processing)")
    return False

def install_ffmpeg():
    """Provide instructions for FFmpeg installation"""
    system = platform.system().lower()
    
    print("\n🎬 FFmpeg Installation Instructions:")
    print("=" * 40)
    
    if system == "windows":
        print("Windows:")
        print("1. Download FFmpeg from: https://ffmpeg.org/download.html")
        print("2. Extract to a folder (e.g., C:\\ffmpeg)")
        print("3. Add C:\\ffmpeg\\bin to your PATH environment variable")
        print("4. Restart your terminal/command prompt")
    
    elif system == "darwin":  # macOS
        print("macOS:")
        print("Using Homebrew (recommended):")
        print("  brew install ffmpeg")
        print("\nUsing MacPorts:")
        print("  sudo port install ffmpeg")
    
    elif system == "linux":
        print("Linux:")
        print("Ubuntu/Debian:")
        print("  sudo apt update && sudo apt install ffmpeg")
        print("\nFedora/RHEL:")
        print("  sudo dnf install ffmpeg")
        print("\nArch Linux:")
        print("  sudo pacman -S ffmpeg")
    
    print("\nAfter installation, restart this setup script.")

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "data/uploads",
        "data/cache", 
        "data/reports",
        "data/logs",
        "data/embeddings"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"   Created: {directory}")
    
    print("✅ Directories created successfully")

def initialize_database():
    """Initialize the database"""
    print("\n🗄️  Initializing database...")
    
    try:
        # Add current directory to Python path
        sys.path.insert(0, str(Path.cwd()))
        
        from database.connection import init_database
        init_database()
        print("✅ Database initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False

def create_sample_data():
    """Create sample dataset"""
    print("\n📝 Creating sample dataset...")
    
    try:
        from data.samples.create_dataset import create_sample_dataset
        dataset_path = create_sample_dataset()
        print(f"✅ Sample dataset created at: {dataset_path}")
        return True
    except Exception as e:
        print(f"❌ Error creating sample dataset: {e}")
        return False

def run_tests():
    """Run basic tests to verify installation"""
    print("\n🧪 Running installation tests...")
    
    try:
        # Test imports
        sys.path.insert(0, str(Path.cwd() / "src"))
        
        from processors.text_processor import TextProcessor
        from database.models import Base
        
        # Test text processor
        processor = TextProcessor()
        test_text = "This is a test."
        features = processor.extract_statistical_features(test_text)
        
        assert "word_count" in features
        assert features["word_count"] == 4
        
        print("✅ Basic functionality tests passed")
        return True
        
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False

def create_launcher_scripts():
    """Create launcher scripts for different platforms"""
    print("\n🚀 Creating launcher scripts...")
    
    system = platform.system().lower()
    
    # Windows batch file
    if system == "windows":
        batch_content = """@echo off
cd /d "%~dp0"
call venv\\Scripts\\activate.bat
python main.py
pause
"""
        with open("launch.bat", "w") as f:
            f.write(batch_content)
        print("   Created: launch.bat")
    
    # Unix shell script
    if system in ["linux", "darwin"]:
        shell_content = """#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
python main.py
"""
        with open("launch.sh", "w") as f:
            f.write(shell_content)
        
        # Make executable
        os.chmod("launch.sh", 0o755)
        print("   Created: launch.sh")
    
    # Python launcher (cross-platform)
    python_launcher = """#!/usr/bin/env python3
import sys
import subprocess
from pathlib import Path

script_dir = Path(__file__).parent
main_script = script_dir / "main.py"

if __name__ == "__main__":
    subprocess.run([sys.executable, str(main_script)])
"""
    
    with open("launch.py", "w") as f:
        f.write(python_launcher)
    print("   Created: launch.py")
    
    print("✅ Launcher scripts created")

def print_completion_message():
    """Print installation completion message"""
    print("\n" + "=" * 60)
    print("🎉 INSTALLATION COMPLETE!")
    print("=" * 60)
    print("\nQuick Start:")
    print("1. Run the application:")
    print("   python main.py")
    print("\n2. Or use the launcher scripts:")
    
    system = platform.system().lower()
    if system == "windows":
        print("   launch.bat")
    elif system in ["linux", "darwin"]:
        print("   ./launch.sh")
    print("   python launch.py")
    
    print("\n3. Upload media files and start comparing!")
    
    print("\nFor more information, see README.md")
    print("Sample data is available in data/samples/")
    
    print("\n📚 Documentation:")
    print("   • README.md - Complete usage guide")
    print("   • data/samples/ - Sample files for testing")
    print("   • tests/ - Unit and integration tests")
    
    print("\n🛠️  Troubleshooting:")
    print("   • Check requirements.txt for dependencies")
    print("   • Ensure FFmpeg is installed for video processing")
    print("   • Run 'python -m pytest tests/' to verify installation")

def main():
    """Main installation function"""
    parser = argparse.ArgumentParser(description="Install Multimodal Comparator")
    parser.add_argument("--dev", action="store_true", 
                       help="Install development dependencies")
    parser.add_argument("--skip-ffmpeg", action="store_true",
                       help="Skip FFmpeg installation check")
    parser.add_argument("--skip-tests", action="store_true",
                       help="Skip installation tests")
    
    args = parser.parse_args()
    
    print("🔧 Multimodal Comparator Installation")
    print("=" * 40)
    
    # Check Python version
    check_python_version()
    
    # Check pip
    if not check_pip():
        sys.exit(1)
    
    # Install Python dependencies
    if not install_requirements(dev=args.dev):
        sys.exit(1)
    
    # Check FFmpeg (unless skipped)
    if not args.skip_ffmpeg:
        if not check_ffmpeg():
            install_ffmpeg()
            print("\nContinuing installation without FFmpeg...")
            print("(Video processing will not be available)")
    
    # Create directories
    create_directories()
    
    # Initialize database
    if not initialize_database():
        print("⚠️  Database initialization failed, but continuing...")
    
    # Create sample data
    if not create_sample_data():
        print("⚠️  Sample data creation failed, but continuing...")
    
    # Run tests (unless skipped)
    if not args.skip_tests:
        if not run_tests():
            print("⚠️  Installation tests failed, but continuing...")
    
    # Create launcher scripts
    create_launcher_scripts()
    
    # Print completion message
    print_completion_message()

if __name__ == "__main__":
    main()