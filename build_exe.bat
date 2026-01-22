@echo off
echo ========================================
echo  Password Manager - Build Executable
echo ========================================
echo.

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo [INFO] PyInstaller not found. Installing...
    pip install pyinstaller
    echo.
)

echo [INFO] Starting build process...
echo [INFO] This may take a few minutes...
echo.

REM Run the build script
python build_exe.py

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed! Check the error messages above.
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Build Successful!
echo ========================================
echo.
echo Your executable is located at:
echo   dist\PasswordManager.exe
echo.
echo You can now distribute this file to other Windows computers.
echo.
pause

