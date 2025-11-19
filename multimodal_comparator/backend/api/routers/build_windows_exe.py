# Windows Executable Builder
# This script creates a Windows executable using PyInstaller with all dependencies

import sys
import os
import subprocess
from pathlib import Path
import shutil

def create_windows_executable():
    """Create Windows executable using PyInstaller"""
    
    print("🪟 Building Windows Executable...")
    
    # Install PyInstaller and additional dependencies
    required_packages = [
        "pyinstaller>=5.0",
        "pywin32",
        "pywin32-ctypes"
    ]
    
    for package in required_packages:
        print(f"📦 Installing {package}...")
        subprocess.run([sys.executable, "-m", "pip", "install", package], check=True)
    
    # Create detailed spec file for Windows
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-
import sys
import os
from pathlib import Path

block_cipher = None

# Get the project root directory
project_root = Path(__file__).parent.absolute()

# Data files to include
datas = [
    (str(project_root / 'core'), 'core'),
    (str(project_root / 'database'), 'database'),
    (str(project_root / 'api'), 'api'),
    (str(project_root / 'training'), 'training'),
    (str(project_root / 'monitoring'), 'monitoring'),
    (str(project_root / 'data'), 'data'),
    (str(project_root / '.env.example'), '.'),
    (str(project_root / 'requirements_complete_system.txt'), '.'),
    (str(project_root / 'WEB_DASHBOARD_SETUP_GUIDE.md'), '.'),
    (str(project_root / 'COMPLETE_SYSTEM_FINAL_REPORT.md'), '.'),
]

# Hidden imports - all the modules that PyInstaller might miss
hiddenimports = [
    # Core Python modules
    'email.mime.text',
    'email.mime.multipart',
    'email.mime.base',
    
    # SQLAlchemy
    'sqlalchemy',
    'sqlalchemy.dialects',
    'sqlalchemy.dialects.sqlite',
    'sqlalchemy.dialects.postgresql',
    'sqlalchemy.dialects.postgresql.psycopg2',
    'sqlalchemy.pool',
    'sqlalchemy.engine',
    'sqlalchemy.orm',
    
    # FastAPI and dependencies
    'fastapi',
    'uvicorn',
    'uvicorn.workers',
    'uvicorn.protocols',
    'uvicorn.protocols.http',
    'uvicorn.protocols.websockets',
    'starlette',
    'starlette.applications',
    'starlette.middleware',
    'starlette.routing',
    'starlette.responses',
    
    # Pydantic
    'pydantic',
    'pydantic.validators',
    'pydantic.json',
    
    # Authentication
    'passlib',
    'passlib.handlers',
    'passlib.handlers.bcrypt',
    'passlib.handlers.pbkdf2',
    'jose',
    'pyotp',
    'qrcode',
    'qrcode.image',
    'qrcode.image.pil',
    
    # Celery
    'celery',
    'celery.app',
    'celery.backends',
    'celery.backends.redis',
    'celery.concurrency',
    'celery.worker',
    'kombu',
    'kombu.transport',
    'kombu.transport.redis',
    
    # Redis
    'redis',
    'redis.connection',
    
    # Image processing
    'PIL',
    'PIL.Image',
    'PIL.ImageDraw',
    'PIL.ImageFont',
    
    # Monitoring
    'prometheus_client',
    'prometheus_client.core',
    'prometheus_client.registry',
    
    # File processing
    'magic',
    'mimetypes',
    
    # Audio/Video processing
    'librosa',
    'soundfile',
    'moviepy',
    'moviepy.editor',
    
    # ML libraries
    'torch',
    'torchvision',
    'transformers',
    'sentence_transformers',
    
    # Utilities
    'dateutil',
    'dateutil.parser',
    'validators',
    'tqdm',
    'click',
    
    # JSON and data processing
    'json',
    'csv',
    'xml',
    'xml.etree',
    'xml.etree.ElementTree',
    
    # Async
    'asyncio',
    'asyncpg',
    'aiofiles',
    
    # Type hints
    'typing',
    'typing_extensions',
]

a = Analysis(
    ['api_main.py'],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'pygame',
        'PyQt5',
        'PyQt6',
    ],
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
    version='version_info.txt',
    icon='icon.ico' if os.path.exists('icon.ico') else None,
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
    
    # Create version info file
    version_info = '''VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'Admin Training Dashboard'),
         StringStruct(u'FileDescription', u'AI Training Dashboard and User Portal'),
         StringStruct(u'FileVersion', u'1.0.0.0'),
         StringStruct(u'InternalName', u'AdminTrainingDashboard'),
         StringStruct(u'LegalCopyright', u'Copyright (C) 2024'),
         StringStruct(u'OriginalFilename', u'AdminTrainingDashboard.exe'),
         StringStruct(u'ProductName', u'Admin Training Dashboard'),
         StringStruct(u'ProductVersion', u'1.0.0.0')])
    ]),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)'''
    
    # Write files
    with open('AdminTrainingDashboard.spec', 'w') as f:
        f.write(spec_content)
    
    with open('version_info.txt', 'w') as f:
        f.write(version_info)
    
    # Create icon if it doesn't exist
    if not os.path.exists('icon.ico'):
        print("📱 Creating default icon...")
        try:
            from PIL import Image, ImageDraw
            
            # Create a simple icon
            img = Image.new('RGB', (64, 64), color='#3b82f6')
            draw = ImageDraw.Draw(img)
            
            # Draw a simple "AI" text
            try:
                draw.text((10, 20), "AI", fill='white')
            except:
                # If font loading fails, draw a simple shape
                draw.rectangle([16, 16, 48, 48], fill='white')
            
            img.save('icon.ico', format='ICO')
            print("✅ Icon created")
        except ImportError:
            print("⚠️ Pillow not available, skipping icon creation")
    
    # Build executable
    print("🔨 Building executable with PyInstaller...")
    cmd = [sys.executable, "-m", "PyInstaller", "--clean", "AdminTrainingDashboard.spec"]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Windows executable built successfully!")
        
        # Check if executable exists
        exe_path = Path("dist/AdminTrainingDashboard/AdminTrainingDashboard.exe")
        if exe_path.exists():
            print(f"📁 Executable location: {exe_path.absolute()}")
            print(f"📊 Executable size: {exe_path.stat().st_size / (1024*1024):.1f} MB")
            return True
        else:
            print("❌ Executable not found after build")
            return False
    else:
        print(f"❌ Build failed with error code {result.returncode}")
        print(f"Error output: {result.stderr}")
        return False

if __name__ == "__main__":
    if sys.platform.startswith('win'):
        success = create_windows_executable()
        if success:
            print("\n🎉 Windows executable ready for distribution!")
            print("📦 You can now package the 'dist/AdminTrainingDashboard' folder")
        sys.exit(0 if success else 1)
    else:
        print("❌ This script is designed for Windows. Use the main build script for other platforms.")
        sys.exit(1)