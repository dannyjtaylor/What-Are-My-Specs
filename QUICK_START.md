# 🚀 Quick Start - Package Your Tool

## Step 1: Build the Executable

**Option A - Easy Way (Windows):**
```
Double-click: build_exe.bat
```

**Option B - PowerShell:**
```powershell
.\build_exe.ps1
```

**Option C - Manual:**
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="SystemSpecs" main.py
```

## Step 2: Find Your Executable

After building, you'll find it here:
```
dist/SystemSpecs.exe
```

## Step 3: Test It

Double-click `SystemSpecs.exe` to make sure it works!

## Step 4: Share with Friends

Send them:
- ✅ `SystemSpecs.exe` (the executable)
- ✅ `FOR_FRIENDS.txt` (optional - instructions for them)

**That's it!** They just double-click and run.

---

## 📝 What to Tell Your Friends

> "Hey! Download SystemSpecs.exe and double-click it. 
> Your specs will show up and be copied to your clipboard automatically.
> If Windows warns you, just click 'More info' → 'Run anyway' (it's safe!)"

---

## 🎁 Bonus: Create a Zip Package

1. Create a folder: `SystemSpecsTool`
2. Put `SystemSpecs.exe` inside
3. Put `FOR_FRIENDS.txt` inside  
4. Zip the folder
5. Send the zip!

This makes it look professional and gives them instructions!

---

## ⚠️ Important Notes

- First build takes 2-5 minutes
- Executable file size: ~15-30 MB (normal for PyInstaller)
- Windows will warn users (normal for unsigned apps)
- They need to click "Run anyway" the first time

---

That's all you need! 🎉

