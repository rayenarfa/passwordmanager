"""
Build script for creating executable file
Run: python build_exe.py
"""

import PyInstaller.__main__
import os
import sys

# PyInstaller automatically detects Python imports, so we mainly need to specify:
# - The main script
# - Hidden imports for modules that might not be auto-detected
# - Windowed mode for GUI apps

options = [
    'password_manager.py',                    # Main script
    '--name=PasswordManager',                 # Name of the executable
    '--onefile',                              # Create a single executable file
    '--windowed',                             # No console window (GUI app)
    '--noconfirm',                            # Overwrite output without asking
    '--hidden-import=cryptography',           # Ensure cryptography is included
    '--hidden-import=cryptography.hazmat',    # Cryptography submodules
    '--hidden-import=cryptography.hazmat.primitives',
    '--hidden-import=cryptography.hazmat.primitives.ciphers',
    '--hidden-import=cryptography.hazmat.primitives.ciphers.aead',
    '--hidden-import=cryptography.hazmat.backends',
    '--hidden-import=cryptography.hazmat.backends.default_backend',
    '--collect-all=cryptography',             # Collect all cryptography data
    '--clean',                                # Clean cache before building
]

# Run PyInstaller
print("Building executable... This may take a few minutes.")
print("Please wait...")
print()
try:
    PyInstaller.__main__.run(options)
    print()
    print("Build complete! Executable should be in the 'dist' folder.")
    print("Look for: dist/PasswordManager.exe")
    print()
    print("You can now distribute this .exe file to other Windows computers.")
except Exception as e:
    print()
    print(f"Build failed: {e}")
    sys.exit(1)

