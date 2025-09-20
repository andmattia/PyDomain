#!/usr/bin/env python3
"""
Project setup script with compatibility checks
"""

import sys
import subprocess
import shutil
from pathlib import Path


def check_python_version():
    """Ensure Python version is supported."""
    version = sys.version_info
    if version < (3, 9):
        print(f"❌ Python {version.major}.{version.minor} is not supported. Minimum: Python 3.9")
        return False
    if version >= (3, 14):
        print(f"⚠️  Python {version.major}.{version.minor} is newer than tested versions. Proceed with caution.")

    print(f"✅ Python {version.major}.{version.minor} is supported")
    return True


def create_virtual_environment():
    """Create virtual environment with appropriate name."""
    venv_path = Path("venv")
    if venv_path.exists():
        print("📁 Virtual environment already exists")
        return True

    print("🔨 Creating virtual environment...")
    try:
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("✅ Virtual environment created")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create virtual environment: {e}")
        return False


def install_dependencies():
    """Install dependencies using smart installer."""
    venv_python = Path("venv/bin/python")
    if sys.platform == "win32":
        venv_python = Path("venv/Scripts/python.exe")

    if not venv_python.exists():
        print("❌ Virtual environment Python not found")
        return False

    print("📦 Installing dependencies...")
    try:
        # Copy compatibility scripts
        script_source = Path(__file__).parent.parent.parent / "scripts"
        if script_source.exists():
            shutil.copytree(script_source, Path("scripts"), dirs_exist_ok=True)

        # Run smart installer
        subprocess.run([str(venv_python), "scripts/install_deps.py"], check=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def main():
    """Main setup function."""
    print("🚀 Setting up {{project_name}} project...")

    if not check_python_version():
        sys.exit(1)

    if not create_virtual_environment():
        sys.exit(1)

    if not install_dependencies():
        sys.exit(1)

    print("\n🎉 Project setup completed successfully!")
    print("\nNext steps:")
    print("1. Activate virtual environment:")
    if sys.platform == "win32":
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    print("2. Start development server:")
    print("   python main.py")


if __name__ == "__main__":
    main()