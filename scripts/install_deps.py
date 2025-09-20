#!/usr/bin/env python3
"""
PyDomain Framework - Smart Dependency Installer
Automatically selects correct versions based on Python version.
"""

import sys
import subprocess
import platform
from pathlib import Path


def get_python_version():
    """Get current Python version as tuple."""
    return sys.version_info[:2]


def install_dependencies():
    """Install dependencies with version-specific handling."""
    python_version = get_python_version()
    print(f"🐍 Detected Python {python_version[0]}.{python_version[1]}")

    # Run compatibility check first
    check_script = Path(__file__).parent / "check_compatibility.py"
    if check_script.exists():
        print("🔍 Running compatibility check...")
        try:
            result = subprocess.run([sys.executable, str(check_script)], capture_output=True, text=True)
            if result.returncode != 0:
                print("⚠️  Compatibility issues detected:")
                print(result.stdout)
                print(result.stderr)
        except Exception as e:
            print(f"Warning: Could not run compatibility check: {e}")

    # Select appropriate requirements
    if python_version >= (3, 13):
        print("📦 Installing Python 3.13+ compatible packages...")
        install_commands = [
            "asyncpg>=0.30.0",
            "pydantic>=2.8.0,<3.0.0",
        ]
    else:
        print("📦 Installing standard packages...")
        install_commands = [
            "asyncpg>=0.29.0,<0.30.0",
            "pydantic>=2.5.0,<3.0.0",
        ]

    # Install base requirements first
    requirements_file = Path("requirements.txt")
    if requirements_file.exists():
        print(f"📋 Installing from {requirements_file}")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], check=True)

    # Install version-specific overrides if needed
    if python_version >= (3, 13):
        print("🔧 Applying Python 3.13+ specific overrides...")
        for cmd in install_commands:
            subprocess.run([sys.executable, "-m", "pip", "install", cmd], check=True)

    print("✅ Dependencies installed successfully!")


if __name__ == "__main__":
    try:
        install_dependencies()
    except subprocess.CalledProcessError as e:
        print(f"❌ Installation failed: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n⏹️  Installation cancelled by user")
        sys.exit(1)