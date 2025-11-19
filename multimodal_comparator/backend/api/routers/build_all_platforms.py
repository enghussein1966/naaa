# Cross-Platform Application Builder
# This script creates standalone applications for Windows, macOS, and Linux

import sys
import os
import platform
import subprocess
import shutil
from pathlib import Path
import zipfile
import tarfile

class CrossPlatformBuilder:
    """Build standalone applications for multiple platforms"""
    
    def __init__(self):
        self.root_dir = Path(__file__).parent
        self.build_dir = self.root_dir / "builds"
        self.version = "1.0.0"
        self.current_platform = platform.system().lower()
        
    def setup_build_environment(self):
        """Setup build directories"""
        print("🔧 Setting up cross-platform build environment...")
        
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
        self.build_dir.mkdir(exist_ok=True)
        
        # Create platform-specific directories
        for platform_name in ['windows', 'macos', 'linux']:
            (self.build_dir / platform_name).mkdir(exist_ok=True)
        
        print("✅ Build environment ready")
    
    def install_build_dependencies(self):
        """Install required build dependencies"""
        print("📦 Installing build dependencies...")
        
        dependencies = [
            "pyinstaller>=5.0",
            "setuptools",
            "wheel",
        ]
        
        # Platform-specific dependencies
        if self.current_platform == "windows":
            dependencies.extend(["pywin32", "pywin32-ctypes"])
        elif self.current_platform == "darwin":
            dependencies.extend(["py2app"])
        
        for dep in dependencies:
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", dep], 
                             check=True, capture_output=True)
            except subprocess.CalledProcessError as e:
                print(f"⚠️ Failed to install {dep}: {e}")
        
        print("✅ Dependencies installed")
    
    def create_common_spec(self, platform_name):
        """Create PyInstaller spec file for the target platform"""
        
        hiddenimports = [
            'sqlalchemy.dialects.sqlite',
            'sqlalchemy.dialects.postgresql',
            'passlib.handlers.bcrypt',
            'jose.jwt',
            'pyotp',
            'qrcode',
            'celery',
            'redis',
            'prometheus_client',
            'PIL',
            'fastapi',
            'uvicorn',
            'starlette',
            'pydantic',
        ]
        
        datas = [
            ('core', 'core'),
            ('database', 'database'),
            ('api', 'api'),
            ('training', 'training'),
            ('monitoring', 'monitoring'),
            ('data', 'data'),
            ('.env.example', '.'),
            ('requirements_complete_system.txt', '.'),
        ]
        
        # Platform-specific configurations
        if platform_name == "windows":
            exe_name = "AdminTrainingDashboard.exe"
            console = True
            icon = "icon.ico" if Path("icon.ico").exists() else None
        elif platform_name == "macos":
            exe_name = "AdminTrainingDashboard"
            console = False  # macOS apps typically don't show console
            icon = "icon.icns" if Path("icon.icns").exists() else None
        else:  # Linux
            exe_name = "AdminTrainingDashboard"
            console = True
            icon = None
        
        spec_content = f'''# -*- mode: python ; coding: utf-8 -*-
import sys
from pathlib import Path

block_cipher = None
project_root = Path(__file__).parent.absolute()

datas = {datas}
hiddenimports = {hiddenimports}

a = Analysis(
    ['api_main.py'],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'pygame'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='{exe_name}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console={console},
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='{icon}' if icon else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='AdminTrainingDashboard',
)
'''
        
        return spec_content
    
    def build_for_platform(self, platform_name):
        """Build application for specific platform"""
        print(f"🏗️ Building for {platform_name.title()}...")
        
        if platform_name != self.current_platform and platform_name != "linux":
            print(f"⚠️ Cross-compilation for {platform_name} not supported from {self.current_platform}")
            return False
        
        # Create spec file
        spec_content = self.create_common_spec(platform_name)
        spec_file = self.root_dir / f"build_{platform_name}.spec"
        
        with open(spec_file, 'w') as f:
            f.write(spec_content)
        
        # Build with PyInstaller
        cmd = [sys.executable, "-m", "PyInstaller", "--clean", str(spec_file)]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            print(f"✅ {platform_name.title()} build completed")
            
            # Move build to platform directory
            dist_dir = self.root_dir / "dist" / "AdminTrainingDashboard"
            target_dir = self.build_dir / platform_name / "AdminTrainingDashboard"
            
            if dist_dir.exists():
                if target_dir.exists():
                    shutil.rmtree(target_dir)
                shutil.move(str(dist_dir), str(target_dir))
                return True
            else:
                print(f"❌ Build directory not found for {platform_name}")
                return False
                
        except subprocess.CalledProcessError as e:
            print(f"❌ Build failed for {platform_name}: {e.stderr}")
            return False
    
    def create_platform_package(self, platform_name):
        """Create platform-specific package"""
        print(f"📦 Creating {platform_name} package...")
        
        platform_dir = self.build_dir / platform_name
        app_dir = platform_dir / "AdminTrainingDashboard"
        
        if not app_dir.exists():
            print(f"❌ Application directory not found for {platform_name}")
            return False
        
        # Copy additional files
        additional_files = [
            "README.md",
            ".env.example", 
            "requirements_complete_system.txt",
            "WEB_DASHBOARD_SETUP_GUIDE.md",
            "COMPLETE_SYSTEM_FINAL_REPORT.md"
        ]
        
        for file_name in additional_files:
            src_file = self.root_dir / file_name
            if src_file.exists():
                shutil.copy2(src_file, platform_dir)
        
        # Copy frontend if built
        frontend_dist = self.root_dir / "web-dashboard" / "dist"
        if frontend_dist.exists():
            shutil.copytree(frontend_dist, platform_dir / "frontend")
        else:
            # Copy source
            shutil.copytree(self.root_dir / "web-dashboard", platform_dir / "frontend")
        
        # Create platform-specific startup scripts
        self._create_platform_scripts(platform_dir, platform_name)
        
        # Create compressed package
        return self._create_compressed_package(platform_dir, platform_name)
    
    def _create_platform_scripts(self, platform_dir, platform_name):
        """Create platform-specific startup scripts"""
        
        if platform_name == "windows":
            script_content = '''@echo off
echo Starting Admin Training Dashboard...

REM Check if executable exists
if exist "AdminTrainingDashboard\\AdminTrainingDashboard.exe" (
    echo Starting backend...
    start "Backend" AdminTrainingDashboard\\AdminTrainingDashboard.exe
) else (
    echo Executable not found. Please check installation.
    pause
    exit /b 1
)

REM Start frontend server
if exist "frontend\\index.html" (
    echo Starting frontend...
    start "Frontend" cmd /k "cd frontend && python -m http.server 3000"
) else (
    echo Frontend not found. Please check installation.
)

echo.
echo Admin Training Dashboard is starting...
echo Frontend: http://localhost:3000
echo Backend: http://localhost:8000
echo.
pause
'''
            with open(platform_dir / "start.bat", 'w') as f:
                f.write(script_content)
                
        else:  # Linux/macOS
            script_content = '''#!/bin/bash

echo "Starting Admin Training Dashboard..."

# Check if executable exists
if [ -f "AdminTrainingDashboard/AdminTrainingDashboard" ]; then
    echo "Starting backend..."
    ./AdminTrainingDashboard/AdminTrainingDashboard &
    BACKEND_PID=$!
else
    echo "Executable not found. Please check installation."
    exit 1
fi

# Start frontend server
if [ -f "frontend/index.html" ]; then
    echo "Starting frontend..."
    cd frontend && python3 -m http.server 3000 &
    FRONTEND_PID=$!
    cd ..
else
    echo "Frontend not found. Please check installation."
fi

echo ""
echo "Admin Training Dashboard is starting..."
echo "Frontend: http://localhost:3000"
echo "Backend: http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop all services"

# Cleanup function
cleanup() {
    echo "Stopping services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit 0
}

trap cleanup SIGINT SIGTERM
wait
'''
            script_path = platform_dir / "start.sh"
            with open(script_path, 'w') as f:
                f.write(script_content)
            os.chmod(script_path, 0o755)
    
    def _create_compressed_package(self, platform_dir, platform_name):
        """Create compressed package for distribution"""
        
        package_name = f"AdminTrainingDashboard-v{self.version}-{platform_name}"
        
        if platform_name == "windows":
            # Create ZIP for Windows
            zip_path = self.build_dir / f"{package_name}.zip"
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(platform_dir):
                    for file in files:
                        file_path = Path(root) / file
                        arc_path = file_path.relative_to(platform_dir)
                        zipf.write(file_path, arc_path)
            
            print(f"✅ Windows package: {zip_path}")
            return zip_path
            
        else:
            # Create TAR.GZ for Unix systems
            tar_path = self.build_dir / f"{package_name}.tar.gz"
            with tarfile.open(tar_path, 'w:gz') as tarf:
                tarf.add(platform_dir, arcname=package_name)
            
            print(f"✅ {platform_name.title()} package: {tar_path}")
            return tar_path
    
    def create_universal_installer(self):
        """Create universal installer script"""
        print("🌐 Creating universal installer...")
        
        installer_script = f'''#!/usr/bin/env python3
"""
Universal Installer for Admin Training Dashboard
Automatically detects platform and installs appropriate version
"""

import sys
import platform
import urllib.request
import zipfile
import tarfile
import os
from pathlib import Path

VERSION = "{self.version}"
BASE_URL = "https://releases.example.com/admin-training-dashboard"

def detect_platform():
    """Detect current platform"""
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    elif system == "darwin":
        return "macos"
    else:
        return "linux"

def download_package(platform_name):
    """Download appropriate package for platform"""
    if platform_name == "windows":
        filename = f"AdminTrainingDashboard-v{{VERSION}}-windows.zip"
    else:
        filename = f"AdminTrainingDashboard-v{{VERSION}}-{{platform_name}}.tar.gz"
    
    url = f"{{BASE_URL}}/v{{VERSION}}/{{filename}}"
    
    print(f"Downloading {{filename}}...")
    try:
        urllib.request.urlretrieve(url, filename)
        return filename
    except Exception as e:
        print(f"Download failed: {{e}}")
        return None

def extract_package(filename, platform_name):
    """Extract downloaded package"""
    print(f"Extracting {{filename}}...")
    
    try:
        if platform_name == "windows":
            with zipfile.ZipFile(filename, 'r') as zip_ref:
                zip_ref.extractall(".")
        else:
            with tarfile.open(filename, 'r:gz') as tar_ref:
                tar_ref.extractall(".")
        
        os.remove(filename)  # Clean up download
        return True
    except Exception as e:
        print(f"Extraction failed: {{e}}")
        return False

def main():
    print("🚀 Admin Training Dashboard Universal Installer")
    print("=" * 50)
    
    # Detect platform
    platform_name = detect_platform()
    print(f"Detected platform: {{platform_name}}")
    
    # Download and extract
    filename = download_package(platform_name)
    if not filename:
        print("❌ Download failed. Please download manually from:")
        print(f"   {{BASE_URL}}")
        sys.exit(1)
    
    if not extract_package(filename, platform_name):
        print("❌ Extraction failed")
        sys.exit(1)
    
    print("✅ Installation complete!")
    print("\\nTo start the application:")
    if platform_name == "windows":
        print("   Double-click start.bat")
    else:
        print("   Run: ./start.sh")
    
    print("\\nFor detailed instructions, see README.md")

if __name__ == "__main__":
    main()
'''
        
        installer_path = self.build_dir / "universal_installer.py"
        with open(installer_path, 'w') as f:
            f.write(installer_script)
        
        print(f"✅ Universal installer created: {installer_path}")
        return installer_path
    
    def build_all(self):
        """Build for all supported platforms"""
        print("🚀 Building Admin Training Dashboard for All Platforms")
        print("=" * 60)
        
        self.setup_build_environment()
        self.install_build_dependencies()
        
        # Build for current platform
        platforms_to_build = [self.current_platform]
        
        # Add Linux if we're on a Unix system (can cross-compile)
        if self.current_platform in ["darwin", "linux"]:
            platforms_to_build.append("linux")
        
        built_packages = []
        
        for platform_name in platforms_to_build:
            print(f"\\n🏗️ Building for {platform_name.title()}...")
            
            if self.build_for_platform(platform_name):
                package_path = self.create_platform_package(platform_name)
                if package_path:
                    built_packages.append(package_path)
        
        # Create universal installer
        universal_installer = self.create_universal_installer()
        
        # Summary
        print("\\n" + "=" * 60)
        print("🎉 CROSS-PLATFORM BUILD COMPLETED!")
        print("=" * 60)
        
        if built_packages:
            print("📦 Built packages:")
            for package in built_packages:
                size_mb = package.stat().st_size / (1024 * 1024)
                print(f"   ✅ {package.name} ({size_mb:.1f} MB)")
        
        print(f"\\n🌐 Universal installer: {universal_installer}")
        print("\\n🚀 Ready for distribution!")
        
        return len(built_packages) > 0

if __name__ == "__main__":
    builder = CrossPlatformBuilder()
    success = builder.build_all()
    sys.exit(0 if success else 1)