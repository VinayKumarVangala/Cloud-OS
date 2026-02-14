#!/usr/bin/env python3
"""
CloudOS Setup Script

Handles initial setup, configuration validation, and environment preparation.
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import List, Dict, Any

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from utils import get_logger, get_config, ConfigurationError


class CloudOSSetup:
    """CloudOS setup and configuration manager"""
    
    def __init__(self):
        self.logger = get_logger("cloudos.setup")
        self.project_root = project_root
    
    def run_setup(self):
        """Run complete setup process"""
        print("🚀 CloudOS Setup")
        print("=" * 50)
        
        try:
            # Check system requirements
            print("\n1. Checking system requirements...")
            if not self._check_system_requirements():
                return False
            
            # Setup directories
            print("\n2. Setting up directories...")
            self._setup_directories()
            
            # Check configuration
            print("\n3. Checking configuration...")
            self._check_configuration()
            
            # Install dependencies
            print("\n4. Installing dependencies...")
            if not self._install_dependencies():
                return False
            
            # Setup development environment
            print("\n5. Setting up development environment...")
            self._setup_dev_environment()
            
            print("\n✅ CloudOS setup completed successfully!")
            print("\nNext steps:")
            print("1. Copy .env.example to .env and configure your API credentials")
            print("2. Run 'python main.py' to start CloudOS")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Setup failed: {e}")
            return False
    
    def _check_system_requirements(self) -> bool:
        """Check system requirements"""
        requirements_met = True
        
        # Check Python version
        if sys.version_info < (3, 9):
            print("❌ Python 3.9 or higher is required")
            requirements_met = False
        else:
            print(f"✅ Python {sys.version.split()[0]} detected")
        
        # Check if pip is available
        try:
            subprocess.run([sys.executable, "-m", "pip", "--version"], 
                         check=True, capture_output=True)
            print("✅ pip is available")
        except subprocess.CalledProcessError:
            print("❌ pip is not available")
            requirements_met = False
        
        # Check available disk space
        disk_usage = os.statvfs(self.project_root)
        free_space_gb = (disk_usage.f_frsize * disk_usage.f_bavail) / (1024**3)
        
        if free_space_gb < 2:
            print(f"❌ Insufficient disk space: {free_space_gb:.1f}GB available (2GB required)")
            requirements_met = False
        else:
            print(f"✅ Sufficient disk space: {free_space_gb:.1f}GB available")
        
        return requirements_met
    
    def _setup_directories(self):
        """Setup required directories"""
        directories = [
            "/var/log/cloudos",
            "/opt/cloudos/data",
            "/etc/cloudos",
            "~/.cloudos"
        ]
        
        for directory in directories:
            dir_path = Path(directory).expanduser()
            try:
                dir_path.mkdir(parents=True, exist_ok=True)
                print(f"✅ Created directory: {dir_path}")
            except PermissionError:
                print(f"⚠️  Cannot create system directory: {dir_path} (requires root)")
            except Exception as e:
                print(f"❌ Failed to create directory {dir_path}: {e}")
    
    def _check_configuration(self):
        """Check configuration files"""
        env_example = self.project_root / ".env.example"
        env_file = self.project_root / ".env"
        
        if env_example.exists():
            print("✅ .env.example found")
        else:
            print("❌ .env.example not found")
        
        if env_file.exists():
            print("✅ .env file exists")
            
            # Validate configuration
            try:
                config = get_config()
                missing_keys = config.validate_required_config()
                
                if missing_keys:
                    print(f"⚠️  Missing required configuration: {', '.join(missing_keys)}")
                else:
                    print("✅ Configuration is valid")
                    
            except Exception as e:
                print(f"⚠️  Configuration validation failed: {e}")
        else:
            print("⚠️  .env file not found - copy .env.example to .env and configure")
    
    def _install_dependencies(self) -> bool:
        """Install Python dependencies"""
        requirements_file = self.project_root / "requirements.txt"
        
        if not requirements_file.exists():
            print("❌ requirements.txt not found")
            return False
        
        try:
            print("Installing Python dependencies...")
            subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
            ], check=True)
            print("✅ Dependencies installed successfully")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    def _setup_dev_environment(self):
        """Setup development environment"""
        # Install development tools
        dev_packages = ["black", "flake8", "mypy", "pytest"]
        
        try:
            print("Installing development tools...")
            subprocess.run([
                sys.executable, "-m", "pip", "install"
            ] + dev_packages, check=True, capture_output=True)
            print("✅ Development tools installed")
        except subprocess.CalledProcessError:
            print("⚠️  Failed to install development tools (optional)")
        
        # Setup pre-commit hooks (if available)
        try:
            subprocess.run([
                sys.executable, "-m", "pre_commit", "install"
            ], check=True, capture_output=True, cwd=self.project_root)
            print("✅ Pre-commit hooks installed")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("⚠️  Pre-commit hooks not installed (optional)")


def main():
    """Main setup function"""
    setup = CloudOSSetup()
    success = setup.run_setup()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()