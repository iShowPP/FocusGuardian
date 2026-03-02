import os
import subprocess
import sys

def build_executable():
    print("Building Focus Guardian Executable...")
    
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        
    assets_data = "assets;assets"
    
    # We specify the name explicitly as FocusGuardian
    command = [
        sys.executable, "-m", "PyInstaller",
        "--name", "FocusGuardian",
        "--noconfirm",
        "--onefile",
        "--windowed", # No console window (GUI only mode)
        "--add-data", assets_data,
        "main.py"
    ]
    
    print("Running command:", " ".join(command))
    subprocess.run(command, check=True)
    
    print("=========================================")
    print("Build complete!")
    print("Executable is located in the 'dist' directory.")
    print("Look for: dist\\FocusGuardian.exe")
    print("=========================================")

if __name__ == "__main__":
    build_executable()
