# System Specs Tool

A simple Python application that gathers and displays your PC's system specifications, including CPU, GPU, RAM, storage, motherboard, PSU, cooler, and more. The specs are automatically copied to your clipboard!

## 📦 Distribution Options

### Option 1: Create an Executable (Recommended for Friends)

This creates a standalone `.exe` file that your friends can run without installing Python.

#### Windows - Quick Build:
1. Double-click `build_exe.bat` (or run `build_exe.ps1` in PowerShell)
2. Wait for the build to complete (takes a few minutes)
3. Find your executable in the `dist` folder: `SystemSpecs.exe`
4. Send `SystemSpecs.exe` to your friends - they can just double-click it!

#### Manual Build:
```bash
# Install PyInstaller
pip install pyinstaller

# Build the executable
pyinstaller --onefile --windowed --name="SystemSpecs" main.py
```

The executable will be in the `dist` folder.

**Note:** The first time someone runs the executable, Windows may show a security warning. They'll need to click "More info" → "Run anyway" (this is normal for unsigned executables).

---

### Option 2: Share as Python Script (For Users with Python)

If your friends have Python installed:

1. Send them:
   - `main.py`
   - `requirements.txt`

2. They run:
   ```bash
   pip install -r requirements.txt
   python main.py
   ```

---

## 🚀 Quick Start Guide (For Your Friends)

### Using the Executable:
1. Double-click `SystemSpecs.exe`
2. A window will open showing all your specs
3. The specs are automatically copied to your clipboard
4. Paste them anywhere (Discord, text file, etc.)
5. Close the window when done

### Using Python Script:
1. Make sure Python is installed
2. Install requirements: `pip install -r requirements.txt`
3. Run: `python main.py`

---

## 📋 What Information is Collected?

- **Operating System** - Windows version, architecture
- **Motherboard** - Manufacturer, model, version
- **CPU** - Name, cores, frequency, manufacturer
- **RAM** - Total, available, used, individual modules
- **GPU** - Name, VRAM, driver version
- **Storage** - Drives, size, interface
- **Power Supply** - PSU information (if detectable)
- **Cooling System** - Fans and temperature probes

---

## 🔧 Requirements

- Windows 10/11
- Python 3.7+ (only if running as script, not needed for .exe)

**Python Packages:**
- `psutil` - System and hardware information
- `wmi` - Windows Management Instrumentation
- `pywin32` - Windows API access
- `tkinter` - GUI (usually included with Python)

---

## ⚠️ Troubleshooting

**Windows Defender/SmartScreen Warning:**
- This is normal for unsigned executables
- Click "More info" → "Run anyway"
- The program is safe - it only reads system information

**Build Issues:**
- Make sure you have the latest pip: `python -m pip install --upgrade pip`
- Try running as administrator
- Check that all dependencies are installed

**Runtime Errors:**
- Some information may not be detectable on all systems
- The program will still run and show what it can detect

---

## 📝 License

Feel free to share and modify this tool!

---

## 💡 Tips

- The specs are automatically copied to clipboard when the window opens
- You can select and copy specific sections from the window if needed
- The executable is portable - no installation needed!

