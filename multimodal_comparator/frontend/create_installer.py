# NSIS Installer Creator for Windows
# This script creates a professional Windows installer using NSIS

import os
import sys
from pathlib import Path
import subprocess
import shutil

def create_nsis_installer():
    """Create NSIS installer script and compile it"""
    
    print("🔧 Creating Windows Installer...")
    
    # NSIS installer script
    nsis_script = '''
; Admin Training Dashboard Installer
; Professional installer created with NSIS

!define APP_NAME "Admin Training Dashboard"
!define APP_VERSION "1.0.0"
!define APP_PUBLISHER "Admin Training Dashboard Team"
!define APP_URL "https://github.com/your-repo/admin-training-dashboard"
!define APP_DESCRIPTION "AI Training Dashboard and User Portal"

; Installer settings
Name "${APP_NAME}"
OutFile "AdminTrainingDashboard-v${APP_VERSION}-Setup.exe"
InstallDir "$PROGRAMFILES\\${APP_NAME}"
InstallDirRegKey HKLM "Software\\${APP_NAME}" "InstallDir"
RequestExecutionLevel admin

; Modern UI
!include "MUI2.nsh"
!include "FileFunc.nsh"

; Interface settings
!define MUI_ABORTWARNING
!define MUI_ICON "icon.ico"
!define MUI_UNICON "icon.ico"

; Pages
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

; Languages
!insertmacro MUI_LANGUAGE "English"

; Version information
VIProductVersion "1.0.0.0"
VIAddVersionKey "ProductName" "${APP_NAME}"
VIAddVersionKey "Comments" "${APP_DESCRIPTION}"
VIAddVersionKey "CompanyName" "${APP_PUBLISHER}"
VIAddVersionKey "LegalCopyright" "Copyright (C) 2024"
VIAddVersionKey "FileDescription" "${APP_DESCRIPTION}"
VIAddVersionKey "FileVersion" "1.0.0.0"
VIAddVersionKey "ProductVersion" "1.0.0.0"
VIAddVersionKey "InternalName" "${APP_NAME}"

; Installer sections
Section "Main Application" SecMain
    SetOutPath "$INSTDIR"
    
    ; Copy all application files
    File /r "dist\\AdminTrainingDashboard\\*"
    File "README.md"
    File ".env.example"
    File "requirements_complete_system.txt"
    File "WEB_DASHBOARD_SETUP_GUIDE.md"
    File "COMPLETE_SYSTEM_FINAL_REPORT.md"
    
    ; Create start menu shortcuts
    CreateDirectory "$SMPROGRAMS\\${APP_NAME}"
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\${APP_NAME}.lnk" "$INSTDIR\\AdminTrainingDashboard.exe"
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\Uninstall.lnk" "$INSTDIR\\Uninstall.exe"
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\README.lnk" "$INSTDIR\\README.md"
    
    ; Create desktop shortcut
    CreateShortCut "$DESKTOP\\${APP_NAME}.lnk" "$INSTDIR\\AdminTrainingDashboard.exe"
    
    ; Store installation folder
    WriteRegStr HKLM "Software\\${APP_NAME}" "InstallDir" $INSTDIR
    
    ; Create uninstaller
    WriteUninstaller "$INSTDIR\\Uninstall.exe"
    
    ; Add uninstall information to Add/Remove Programs
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "UninstallString" "$INSTDIR\\Uninstall.exe"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayIcon" "$INSTDIR\\AdminTrainingDashboard.exe"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "Publisher" "${APP_PUBLISHER}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayVersion" "${APP_VERSION}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "URLInfoAbout" "${APP_URL}"
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "NoModify" 1
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "NoRepair" 1
    
    ; Calculate and store size
    ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
    IntFmt $0 "0x%08X" $0
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "EstimatedSize" "$0"
    
SectionEnd

; Python Runtime section
Section "Python Runtime" SecPython
    ; Check if Python is installed
    ReadRegStr $0 HKLM "Software\\Python\\PythonCore\\3.10\\InstallPath" ""
    StrCmp $0 "" 0 python_found
    ReadRegStr $0 HKLM "Software\\Python\\PythonCore\\3.9\\InstallPath" ""
    StrCmp $0 "" 0 python_found
    ReadRegStr $0 HKLM "Software\\Python\\PythonCore\\3.8\\InstallPath" ""
    StrCmp $0 "" 0 python_found
    
    ; Python not found, show message
    MessageBox MB_YESNO "Python 3.8+ is required but not found. Would you like to download Python now?" IDNO python_skip
    ExecShell "open" "https://www.python.org/downloads/"
    
    python_skip:
    Goto python_end
    
    python_found:
    DetailPrint "Python found at: $0"
    
    python_end:
SectionEnd

; Optional components
Section "Desktop Shortcut" SecDesktop
    CreateShortCut "$DESKTOP\\${APP_NAME}.lnk" "$INSTDIR\\AdminTrainingDashboard.exe"
SectionEnd

Section "Quick Launch Shortcut" SecQuickLaunch
    CreateShortCut "$QUICKLAUNCH\\${APP_NAME}.lnk" "$INSTDIR\\AdminTrainingDashboard.exe"
SectionEnd

; Uninstaller
Section "Uninstall"
    ; Remove registry keys
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}"
    DeleteRegKey HKLM "Software\\${APP_NAME}"
    
    ; Remove files and directories
    RMDir /r "$INSTDIR"
    
    ; Remove shortcuts
    Delete "$DESKTOP\\${APP_NAME}.lnk"
    Delete "$QUICKLAUNCH\\${APP_NAME}.lnk"
    RMDir /r "$SMPROGRAMS\\${APP_NAME}"
    
SectionEnd

; Component descriptions
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
!insertmacro MUI_DESCRIPTION_TEXT ${SecMain} "Main application files (required)"
!insertmacro MUI_DESCRIPTION_TEXT ${SecPython} "Check for Python runtime"
!insertmacro MUI_DESCRIPTION_TEXT ${SecDesktop} "Create desktop shortcut"
!insertmacro MUI_DESCRIPTION_TEXT ${SecQuickLaunch} "Create quick launch shortcut"
!insertmacro MUI_FUNCTION_DESCRIPTION_END
'''
    
    # Create license file
    license_text = '''ADMIN TRAINING DASHBOARD - LICENSE

This software is provided for evaluation and use under the following terms:

1. The software is provided "as-is" without warranty of any kind.
2. The software may be used for personal, educational, or commercial purposes.
3. Redistribution of the software must include this license notice.
4. The authors are not liable for any damages arising from the use of this software.

For questions about licensing, please contact the development team.

Copyright (C) 2024 Admin Training Dashboard Team
'''
    
    # Write NSIS script
    with open('installer.nsi', 'w') as f:
        f.write(nsis_script)
    
    # Write license file
    with open('LICENSE.txt', 'w') as f:
        f.write(license_text)
    
    # Check if NSIS is available
    nsis_paths = [
        r"C:\\Program Files (x86)\\NSIS\\makensis.exe",
        r"C:\\Program Files\\NSIS\\makensis.exe",
        "makensis.exe"
    ]
    
    nsis_exe = None
    for path in nsis_paths:
        if Path(path).exists() or shutil.which(path):
            nsis_exe = path
            break
    
    if not nsis_exe:
        print("❌ NSIS not found. Please install NSIS from https://nsis.sourceforge.io/")
        print("💡 Manual steps:")
        print("   1. Install NSIS")
        print("   2. Run: makensis installer.nsi")
        return False
    
    # Compile installer
    print(f"🔨 Compiling installer with NSIS...")
    result = subprocess.run([nsis_exe, "installer.nsi"], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Windows installer created successfully!")
        installer_path = Path("AdminTrainingDashboard-v1.0.0-Setup.exe")
        if installer_path.exists():
            print(f"📁 Installer location: {installer_path.absolute()}")
            print(f"📊 Installer size: {installer_path.stat().st_size / (1024*1024):.1f} MB")
            return True
        else:
            print("❌ Installer file not found after compilation")
            return False
    else:
        print(f"❌ NSIS compilation failed: {result.stderr}")
        return False

if __name__ == "__main__":
    if sys.platform.startswith('win'):
        success = create_nsis_installer()
        sys.exit(0 if success else 1)
    else:
        print("❌ This script is designed for Windows.")
        sys.exit(1)