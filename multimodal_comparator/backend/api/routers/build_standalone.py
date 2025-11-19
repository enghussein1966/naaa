# Admin Training Dashboard - Standalone Application Builder
# This script creates production-ready executables and deployment packages

import sys
import os
import shutil
import subprocess
import zipfile
import json
from pathlib import Path
import tempfile

class ApplicationBuilder:
    """Builds standalone application packages for multiple platforms"""
    
    def __init__(self):
        self.root_dir = Path(__file__).parent
        self.build_dir = self.root_dir / "dist"
        self.package_dir = self.root_dir / "packages"
        self.version = "1.0.0"
        
    def setup_build_environment(self):
        """Setup build directories and environment"""
        print("🔧 Setting up build environment...")
        
        # Clean previous builds
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
        if self.package_dir.exists():
            shutil.rmtree(self.package_dir)
            
        self.build_dir.mkdir(exist_ok=True)
        self.package_dir.mkdir(exist_ok=True)
        
        print("✅ Build environment ready")
    
    def build_backend_executable(self):
        """Build standalone backend executable using PyInstaller"""
        print("🖥️ Building backend executable...")
        
        # Create PyInstaller spec file
        spec_content = f'''
# -*- mode: python ; coding: utf-8 -*-
import sys
from pathlib import Path

block_cipher = None

# Add project root to path
project_root = Path(__file__).parent

a = Analysis(
    ['api_main.py'],
    pathex=[str(project_root)],
    binaries=[],
    datas=[
        ('core', 'core'),
        ('database', 'database'),
        ('api', 'api'),
        ('training', 'training'),
        ('monitoring', 'monitoring'),
        ('data', 'data'),
        ('.env.example', '.'),
        ('requirements_complete_system.txt', '.'),
        ('WEB_DASHBOARD_SETUP_GUIDE.md', '.'),
        ('COMPLETE_SYSTEM_FINAL_REPORT.md', '.'),
    ],
    hiddenimports=[
        'sqlalchemy.dialects.sqlite',
        'sqlalchemy.dialects.postgresql',
        'celery',
        'redis',
        'prometheus_client',
        'passlib.handlers.bcrypt',
        'pyotp',
        'qrcode',
        'PIL',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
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
    name='AdminTrainingDashboard',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if Path('assets/icon.ico').exists() else None,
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
        
        spec_file = self.root_dir / "AdminTrainingDashboard.spec"
        with open(spec_file, 'w') as f:
            f.write(spec_content)
        
        # Install PyInstaller if not available
        try:
            import PyInstaller
        except ImportError:
            print("Installing PyInstaller...")
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        
        # Build executable
        cmd = [sys.executable, "-m", "PyInstaller", "--clean", str(spec_file)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ Backend build failed: {result.stderr}")
            return False
            
        print("✅ Backend executable built successfully")
        return True
    
    def build_frontend_static(self):
        """Build frontend static files"""
        print("🎨 Building frontend static files...")
        
        frontend_dir = self.root_dir / "web-dashboard"
        if not frontend_dir.exists():
            print("❌ Frontend directory not found")
            return False
        
        # Check if Node.js is available
        try:
            subprocess.run(["node", "--version"], capture_output=True, check=True)
            subprocess.run(["npm", "--version"], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Node.js/npm not found. Frontend will be included as source.")
            return False
        
        # Install dependencies and build
        os.chdir(frontend_dir)
        
        print("📦 Installing frontend dependencies...")
        result = subprocess.run(["npm", "install"], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ Frontend dependency installation failed: {result.stderr}")
            os.chdir(self.root_dir)
            return False
        
        print("🔨 Building frontend production bundle...")
        result = subprocess.run(["npm", "run", "build"], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ Frontend build failed: {result.stderr}")
            os.chdir(self.root_dir)
            return False
        
        os.chdir(self.root_dir)
        print("✅ Frontend built successfully")
        return True
    
    def create_deployment_package(self):
        """Create complete deployment package"""
        print("📦 Creating deployment package...")
        
        package_name = f"AdminTrainingDashboard-v{self.version}"
        package_path = self.package_dir / package_name
        package_path.mkdir(exist_ok=True)
        
        # Copy backend executable
        backend_dist = self.build_dir / "AdminTrainingDashboard"
        if backend_dist.exists():
            shutil.copytree(backend_dist, package_path / "backend")
        else:
            print("⚠️ Backend executable not found, copying source...")
            self._copy_backend_source(package_path / "backend")
        
        # Copy frontend
        frontend_dist = self.root_dir / "web-dashboard" / "dist"
        if frontend_dist.exists():
            shutil.copytree(frontend_dist, package_path / "frontend")
        else:
            print("⚠️ Frontend build not found, copying source...")
            shutil.copytree(self.root_dir / "web-dashboard", package_path / "frontend")
        
        # Copy configuration files
        config_files = [
            ".env.example",
            "docker-compose.prod.yml",
            "requirements_complete_system.txt",
            "WEB_DASHBOARD_SETUP_GUIDE.md",
            "COMPLETE_SYSTEM_FINAL_REPORT.md"
        ]
        
        for file in config_files:
            if (self.root_dir / file).exists():
                shutil.copy2(self.root_dir / file, package_path)
        
        # Create startup scripts
        self._create_startup_scripts(package_path)
        
        # Create installer
        self._create_installer(package_path)
        
        # Create documentation
        self._create_deployment_docs(package_path)
        
        print(f"✅ Deployment package created: {package_path}")
        return package_path
    
    def _copy_backend_source(self, dest_dir):
        """Copy backend source code"""
        source_dirs = ["core", "database", "api", "training", "monitoring"]
        source_files = ["api_main.py", "requirements_complete_system.txt"]
        
        dest_dir.mkdir(exist_ok=True)
        
        for dir_name in source_dirs:
            src_dir = self.root_dir / dir_name
            if src_dir.exists():
                shutil.copytree(src_dir, dest_dir / dir_name)
        
        for file_name in source_files:
            src_file = self.root_dir / file_name
            if src_file.exists():
                shutil.copy2(src_file, dest_dir)
    
    def _create_startup_scripts(self, package_path):
        """Create platform-specific startup scripts"""
        
        # Windows startup script
        windows_script = f'''@echo off
echo 🚀 Starting Admin Training Dashboard...

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to your PATH
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 📦 Activating virtual environment...
call venv\\Scripts\\activate

REM Install dependencies
if exist "requirements_complete_system.txt" (
    echo 📦 Installing dependencies...
    pip install -r requirements_complete_system.txt
)

REM Start Redis if available
redis-cli ping >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Redis not running. Some features may be limited.
    echo Download Redis from: https://redis.io/download
)

REM Start the application
if exist "backend\\AdminTrainingDashboard.exe" (
    echo 🖥️ Starting backend executable...
    start "Backend" backend\\AdminTrainingDashboard.exe
) else (
    echo 🖥️ Starting backend from source...
    start "Backend" cmd /k "cd backend && python api_main.py"
)

REM Start frontend if built
if exist "frontend\\index.html" (
    echo 🎨 Starting frontend server...
    start "Frontend" cmd /k "cd frontend && python -m http.server 3000"
) else (
    echo 🎨 Starting frontend development server...
    start "Frontend" cmd /k "cd frontend && npm run dev"
)

echo.
echo ✅ Admin Training Dashboard is starting...
echo.
echo 🌐 Frontend: http://localhost:3000
echo 🔧 Backend API: http://localhost:8000
echo 📚 Documentation: See README files
echo.
echo Press any key to exit...
pause >nul
'''
        
        # Linux/macOS startup script
        unix_script = f'''#!/bin/bash

echo "🚀 Starting Admin Training Dashboard..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
if [ -f "requirements_complete_system.txt" ]; then
    echo "📦 Installing dependencies..."
    pip install -r requirements_complete_system.txt
fi

# Check Redis
if ! redis-cli ping &> /dev/null; then
    echo "⚠️ Redis not running. Some features may be limited."
    echo "Install Redis: brew install redis (macOS) or sudo apt install redis (Ubuntu)"
fi

# Start the application
if [ -f "backend/AdminTrainingDashboard" ]; then
    echo "🖥️ Starting backend executable..."
    ./backend/AdminTrainingDashboard &
else
    echo "🖥️ Starting backend from source..."
    cd backend && python api_main.py &
    cd ..
fi

# Start frontend
if [ -d "frontend/dist" ]; then
    echo "🎨 Starting frontend server..."
    cd frontend && python -m http.server 3000 &
    cd ..
else
    echo "🎨 Starting frontend development server..."
    cd frontend && npm run dev &
    cd ..
fi

echo ""
echo "✅ Admin Training Dashboard is starting..."
echo ""
echo "🌐 Frontend: http://localhost:3000"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 Documentation: See README files"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user input
trap 'kill $(jobs -p) 2>/dev/null; exit' SIGINT
wait
'''
        
        # Write scripts
        with open(package_path / "start.bat", 'w') as f:
            f.write(windows_script)
        
        with open(package_path / "start.sh", 'w') as f:
            f.write(unix_script)
        
        # Make Unix script executable
        os.chmod(package_path / "start.sh", 0o755)
    
    def _create_installer(self, package_path):
        """Create installer scripts"""
        
        # Windows installer
        windows_installer = '''@echo off
echo 🔧 Admin Training Dashboard Installer

echo.
echo This installer will set up the Admin Training Dashboard on your system.
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is required but not found.
    echo Please install Python 3.8+ from https://python.org
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo ✅ Python found

REM Check pip
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip is required but not found.
    echo Please reinstall Python with pip included.
    pause
    exit /b 1
)

echo ✅ pip found

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ❌ Failed to create virtual environment
    pause
    exit /b 1
)

REM Activate and install dependencies
echo 📦 Installing dependencies...
call venv\\Scripts\\activate
pip install -r requirements_complete_system.txt
if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)

REM Create desktop shortcut
echo 🔗 Creating desktop shortcut...
echo [InternetShortcut] > "%USERPROFILE%\\Desktop\\Admin Training Dashboard.url"
echo URL=file:///%CD%\\start.bat >> "%USERPROFILE%\\Desktop\\Admin Training Dashboard.url"

echo.
echo ✅ Installation complete!
echo.
echo To start the application:
echo - Double-click the desktop shortcut
echo - Or run start.bat in this directory
echo.
echo 📚 See README.md for detailed instructions
echo.
pause
'''
        
        # Unix installer
        unix_installer = '''#!/bin/bash

echo "🔧 Admin Training Dashboard Installer"
echo ""
echo "This installer will set up the Admin Training Dashboard on your system."
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not found."
    echo "Please install Python 3.8+ and try again."
    exit 1
fi

echo "✅ Python 3 found"

# Check pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not found."
    echo "Please install pip3 and try again."
    exit 1
fi

echo "✅ pip3 found"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi

# Activate and install dependencies
echo "📦 Installing dependencies..."
source venv/bin/activate
pip install -r requirements_complete_system.txt
if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Make start script executable
chmod +x start.sh

# Create desktop entry (Linux)
if command -v desktop-file-install &> /dev/null; then
    cat > admin-training-dashboard.desktop << EOF
[Desktop Entry]
Name=Admin Training Dashboard
Comment=AI Training Dashboard and User Portal
Exec=$PWD/start.sh
Icon=$PWD/assets/icon.png
Terminal=true
Type=Application
Categories=Development;
EOF
    
    if [ -d "$HOME/.local/share/applications" ]; then
        cp admin-training-dashboard.desktop "$HOME/.local/share/applications/"
        echo "🔗 Desktop entry created"
    fi
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "To start the application:"
echo "- Run ./start.sh in this directory"
echo "- Or use the desktop entry if created"
echo ""
echo "📚 See README.md for detailed instructions"
echo ""
'''
        
        # Write installers
        with open(package_path / "install.bat", 'w') as f:
            f.write(windows_installer)
        
        with open(package_path / "install.sh", 'w') as f:
            f.write(unix_installer)
        
        os.chmod(package_path / "install.sh", 0o755)
    
    def _create_deployment_docs(self, package_path):
        """Create deployment documentation"""
        
        readme_content = f'''# Admin Training Dashboard - Standalone Application

## 🎯 Overview

This is a complete, standalone deployment of the Admin Training Dashboard & User Portal system. It includes everything needed to run the application on Windows, macOS, or Linux.

## 📦 Package Contents

```
AdminTrainingDashboard-v{self.version}/
├── backend/                    # Backend application
│   ├── AdminTrainingDashboard.exe  # Windows executable (if available)
│   ├── api_main.py            # Source code entry point
│   └── ...                    # Backend modules
├── frontend/                  # Frontend application
│   ├── dist/                  # Built static files (if available)
│   └── src/                   # Source code
├── start.bat                  # Windows startup script
├── start.sh                   # Linux/macOS startup script
├── install.bat                # Windows installer
├── install.sh                 # Linux/macOS installer
├── .env.example               # Environment configuration template
├── requirements_complete_system.txt  # Python dependencies
└── README.md                  # This file
```

## 🚀 Quick Start

### Option 1: Automatic Installation (Recommended)

**Windows:**
```bash
# Run the installer
install.bat

# Start the application
start.bat
```

**Linux/macOS:**
```bash
# Make installer executable and run
chmod +x install.sh
./install.sh

# Start the application
./start.sh
```

### Option 2: Manual Setup

1. **Install Python 3.8+** from https://python.org
2. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```
3. **Activate virtual environment:**
   ```bash
   # Windows
   venv\\Scripts\\activate
   
   # Linux/macOS
   source venv/bin/activate
   ```
4. **Install dependencies:**
   ```bash
   pip install -r requirements_complete_system.txt
   ```
5. **Start the application:**
   ```bash
   # Windows
   start.bat
   
   # Linux/macOS
   ./start.sh
   ```

## 📋 System Requirements

### Minimum Requirements
- **OS:** Windows 10, macOS 10.14, or Ubuntu 18.04+
- **Python:** 3.8 or higher
- **RAM:** 4GB minimum, 8GB recommended
- **Storage:** 2GB free space
- **Network:** Internet connection for initial setup

### Recommended Requirements
- **OS:** Windows 11, macOS 12+, or Ubuntu 20.04+
- **Python:** 3.10 or higher
- **RAM:** 16GB or more
- **Storage:** 10GB free space (for datasets and models)
- **Redis:** For background job processing (optional but recommended)

## 🔧 Configuration

### Environment Setup

1. **Copy environment template:**
   ```bash
   cp .env.example .env
   ```

2. **Edit configuration:**
   ```env
   # Application
   APP_NAME="Admin Training Dashboard"
   ENVIRONMENT="production"
   DEBUG=false
   SECRET_KEY="your-secure-secret-key"
   
   # Database (SQLite by default)
   DATABASE_URL="sqlite:///./dashboard.db"
   
   # Security
   JWT_SECRET_KEY="your-jwt-secret"
   JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
   
   # File Upload
   MAX_FILE_SIZE_MB=100
   UPLOAD_DIRECTORY="./uploads"
   ```

### Optional: Redis Setup

For background job processing, install Redis:

**Windows:**
- Download from https://redis.io/download
- Or use WSL: `sudo apt install redis-server`

**macOS:**
```bash
brew install redis
brew services start redis
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server
```

## 🌐 Accessing the Application

Once started, the application will be available at:

- **Frontend Dashboard:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/api/docs

### Default Admin Account

- **Email:** admin@example.com
- **Password:** admin123
- **Role:** ADMIN

⚠️ **Important:** Change the default password on first login!

## 🛠️ Troubleshooting

### Common Issues

1. **Port already in use:**
   ```
   Error: Port 8000 is already in use
   ```
   **Solution:** Stop other applications using port 8000 or modify the port in `api_main.py`

2. **Python not found:**
   ```
   'python' is not recognized as an internal or external command
   ```
   **Solution:** Install Python and add it to your system PATH

3. **Permission denied (Linux/macOS):**
   ```
   Permission denied: './start.sh'
   ```
   **Solution:** Make script executable: `chmod +x start.sh`

4. **Dependencies installation fails:**
   ```
   Failed to install requirements
   ```
   **Solution:** Update pip: `python -m pip install --upgrade pip`

### Getting Help

- Check the logs in the terminal output
- Review the `COMPLETE_SYSTEM_FINAL_REPORT.md` for detailed documentation
- Ensure all system requirements are met
- Try running components individually to isolate issues

## 🔄 Updates

To update the application:

1. **Backup your data:**
   ```bash
   # Backup database and uploads
   cp dashboard.db dashboard.db.backup
   cp -r uploads uploads.backup
   ```

2. **Download new version** and replace files

3. **Update dependencies:**
   ```bash
   pip install -r requirements_complete_system.txt --upgrade
   ```

4. **Restart the application**

## 🔒 Security Notes

- Change all default passwords on first use
- Use strong, unique secrets in the `.env` file
- Enable HTTPS in production environments
- Regularly update dependencies for security patches
- Monitor the audit logs for suspicious activity

## 📊 Features

### Core Functionality
- ✅ Multi-user dashboard with role-based access
- ✅ File upload and management (images, audio, video, text)
- ✅ AI training job orchestration
- ✅ Real-time monitoring and analytics
- ✅ Security audit trails

### Security Features
- ✅ JWT authentication with MFA support
- ✅ Rate limiting and DDoS protection
- ✅ Input validation and sanitization
- ✅ Comprehensive audit logging

### Monitoring
- ✅ System performance metrics
- ✅ Training job analytics
- ✅ User activity tracking
- ✅ Error monitoring and alerting

## 📝 License

This software is provided as-is for evaluation purposes. 
See the main project documentation for license details.

## 🤝 Support

For technical support or questions:
1. Check this README for common solutions
2. Review the complete system documentation
3. Check system logs for error details
4. Ensure all requirements are properly installed

---

**🎉 Enjoy using the Admin Training Dashboard!**
'''
        
        with open(package_path / "README.md", 'w') as f:
            f.write(readme_content)
    
    def create_portable_version(self, package_path):
        """Create portable ZIP version"""
        print("📦 Creating portable version...")
        
        zip_name = f"AdminTrainingDashboard-v{self.version}-Portable.zip"
        zip_path = self.package_dir / zip_name
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(package_path):
                for file in files:
                    file_path = Path(root) / file
                    arc_path = file_path.relative_to(package_path)
                    zipf.write(file_path, arc_path)
        
        print(f"✅ Portable version created: {zip_path}")
        return zip_path
    
    def build_all(self):
        """Build complete application package"""
        print("🚀 Building Admin Training Dashboard Standalone Application")
        print("=" * 60)
        
        try:
            # Setup environment
            self.setup_build_environment()
            
            # Build components
            backend_success = self.build_backend_executable()
            frontend_success = self.build_frontend_static()
            
            # Create deployment package
            package_path = self.create_deployment_package()
            
            # Create portable version
            portable_path = self.create_portable_version(package_path)
            
            # Summary
            print("\n" + "=" * 60)
            print("🎉 BUILD COMPLETED SUCCESSFULLY!")
            print("=" * 60)
            print(f"📦 Package Location: {package_path}")
            print(f"📦 Portable Version: {portable_path}")
            print("\n📋 What's included:")
            print("   ✅ Complete application package")
            print("   ✅ Automatic installers (Windows & Unix)")
            print("   ✅ Startup scripts for all platforms")
            print("   ✅ Complete documentation")
            print("   ✅ Portable ZIP version")
            
            if backend_success:
                print("   ✅ Standalone backend executable")
            else:
                print("   ⚠️ Backend source code (executable build failed)")
            
            if frontend_success:
                print("   ✅ Optimized frontend build")
            else:
                print("   ⚠️ Frontend source code (build failed)")
            
            print("\n🚀 Ready for deployment!")
            print(f"   Run the installer: {package_path}/install.bat (Windows) or {package_path}/install.sh (Unix)")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Build failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    builder = ApplicationBuilder()
    success = builder.build_all()
    sys.exit(0 if success else 1)