#!/usr/bin/env python3
"""
CloudOS Dependency Installer

Installs minimal required dependencies for CloudOS to run.
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a Python package"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    """Install minimal dependencies"""
    print("Installing CloudOS dependencies...")
    
    # Essential packages
    packages = [
        "python-dotenv",
        "pyyaml", 
        "psutil"
    ]
    
    success = True
    for package in packages:
        print(f"Installing {package}...")
        if install_package(package):
            print(f"✅ {package} installed")
        else:
            print(f"❌ Failed to install {package}")
            success = False
    
    if success:
        print("\n✅ All dependencies installed successfully!")
        print("You can now run: python3 main.py")
    else:
        print("\n❌ Some dependencies failed to install")
        print("Try running: pip3 install python-dotenv pyyaml psutil")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)