# Password Manager - Secure & Offline

A fully functional, 100% offline password manager built with Python and tkinter. Your passwords are encrypted locally and never leave your device.

## Features

- ✅ **100% Offline** - No internet connection required
- 🔒 **Secure Encryption** - Uses AES-256 encryption via Fernet (cryptography library)
- 👤 **User Accounts** - Sign up with username and master password
- 🔑 **Master Password Protection** - All data encrypted with your master password
- 💾 **Local Storage** - Data stored in encrypted `.pwm` files
- 🔐 **Password Generation** - Generate strong, random passwords
- 📋 **Password Management** - Store, view, edit, and delete passwords
- 🎨 **Clean UI** - Modern, user-friendly interface

## Requirements

- Python 3.7 or higher
- tkinter (requires system libraries)
- cryptography library

## Installation

### Windows Executable (Easiest Option)

A pre-built Windows executable is available in the `dist` folder:
- **File**: `dist/PasswordManager.exe`
- **Size**: ~18 MB
- **Requirements**: Windows 10 or later
- **No Python installation needed!** Just double-click to run.

To rebuild the executable yourself:
```bash
python build_exe.py
```
Or use the batch file:
```bash
build_exe.bat
```

### Running from Source Code

### For Arch Linux:

1. Install tkinter system libraries:
```bash
sudo pacman -S tk
```

2. Create a virtual environment (recommended):
```bash
python -m venv .venv
source .venv/bin/activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

### For Other Linux Distributions:

- **Debian/Ubuntu**: `sudo apt install python3-tk`
- **Fedora**: `sudo dnf install python3-tkinter`
- **Other**: Install the tk package for your distribution

### For Windows/macOS:

tkinter is usually included with Python. Just install cryptography:
```bash
pip install -r requirements.txt
```

Or install directly:
```bash
pip install cryptography
```

## Usage

### Running the Application

**Windows (Executable):**
- Simply double-click `dist/PasswordManager.exe`
- No Python installation required!

**Windows/Linux/macOS (From Source):**

If using a virtual environment:
```bash
source .venv/bin/activate
python password_manager.py
```

Or directly:
```bash
python password_manager.py
```

Or with the venv Python directly:
```bash
.venv/bin/python password_manager.py
```

### First Time Setup (Sign Up)

1. Click **"Create New"** button to create a new `.pwm` data file
   - Choose where to save your password file (e.g., `passwords.pwm`)
   - The app will automatically detect this is a new file
2. Enter a strong master password (minimum 8 characters)
   - This password encrypts all your data - remember it!
3. Click **"Sign Up"** button
4. Enter your username when prompted
5. Your encrypted account will be created and you'll be logged in automatically

### Logging In

1. Click "Browse" to select your existing `.pwm` data file
2. Enter your master password
3. Click "Login"

### Managing Passwords

- **Add Password**: Click "+ Add Password" to store a new password
- **View Password**: Double-click or right-click on a password entry to view details
- **Edit Password**: Right-click on an entry and select "Edit"
- **Delete Password**: Right-click on an entry and select "Delete"
- **Copy Password**: Right-click and select "Copy Password"
- **Generate Password**: Click "Generate Password" for a strong random password

## Security Features

- **PBKDF2 Key Derivation**: Uses 100,000 iterations to derive encryption keys from passwords
- **Random Salt**: Each account uses a unique salt stored with the encrypted data
- **AES Encryption**: Industry-standard encryption for data protection
- **No Network Access**: Completely offline - no data transmission

## File Format

- Data files use the `.pwm` extension
- Format: `[16-byte salt][encrypted JSON data]`
- The salt is stored at the beginning of the file for key derivation
- All passwords and metadata are encrypted with AES-256

## Important Security Notes

⚠️ **Keep your master password safe!** If you lose it, your data cannot be recovered.

⚠️ **Back up your `.pwm` file regularly** to prevent data loss.

⚠️ **Use a strong master password** - at least 12-16 characters with mixed case, numbers, and symbols.

## Troubleshooting

- **"Invalid password"**: Make sure you're using the correct master password and data file
- **File errors**: Ensure you have write permissions in the directory where you save the `.pwm` file
- **Import errors**: 
  - Make sure the `cryptography` library is installed: `pip install cryptography`
  - On Arch Linux, if you get `libtk8.6.so: cannot open shared object file`, install tk: `sudo pacman -S tk`
  - On other Linux distributions, install the python-tk package for your distro
- **Using virtual environment**: If using a venv, activate it first: `source .venv/bin/activate`, then run the script

## License

This project is provided as-is for personal use.

