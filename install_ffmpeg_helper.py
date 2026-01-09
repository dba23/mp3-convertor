"""
Helper script to check FFmpeg installation and provide installation instructions.
"""
import subprocess
import sys
import os
import platform

def check_ffmpeg():
    """Check if FFmpeg is available."""
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
        return True, result.stdout.decode('utf-8', errors='ignore').split('\n')[0]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False, None

def print_installation_instructions():
    """Print installation instructions based on the operating system."""
    system = platform.system()
    
    print("\n" + "="*60)
    print("FFmpeg Installation Instructions")
    print("="*60 + "\n")
    
    if system == "Windows":
        print("For Windows:")
        print("-" * 60)
        print("Option 1: Using Chocolatey (Recommended)")
        print("  1. Install Chocolatey from https://chocolatey.org/install")
        print("  2. Open PowerShell as Administrator")
        print("  3. Run: choco install ffmpeg")
        print()
        print("Option 2: Manual Installation")
        print("  1. Download FFmpeg from:")
        print("     https://www.gyan.dev/ffmpeg/builds/")
        print("     (Download the 'ffmpeg-release-essentials.zip' file)")
        print("  2. Extract the ZIP file to a folder (e.g., C:\\ffmpeg)")
        print("  3. Add FFmpeg to PATH:")
        print("     a. Press Win + X and select 'System'")
        print("     b. Click 'Advanced system settings'")
        print("     c. Click 'Environment Variables'")
        print("     d. Under 'System variables', find and select 'Path', then click 'Edit'")
        print("     e. Click 'New' and add: C:\\ffmpeg\\bin")
        print("     f. Click 'OK' on all dialogs")
        print("  4. Restart your terminal/command prompt")
        print("  5. Verify by running: ffmpeg -version")
        print()
        print("Option 3: Using winget (Windows 10/11)")
        print("  1. Open PowerShell or Command Prompt")
        print("  2. Run: winget install ffmpeg")
        
    elif system == "Darwin":  # macOS
        print("For macOS:")
        print("-" * 60)
        print("Using Homebrew:")
        print("  1. Install Homebrew if not already installed:")
        print("     /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
        print("  2. Run: brew install ffmpeg")
        
    else:  # Linux
        print("For Linux:")
        print("-" * 60)
        print("Ubuntu/Debian:")
        print("  sudo apt update && sudo apt install ffmpeg")
        print()
        print("Fedora:")
        print("  sudo dnf install ffmpeg")
        print()
        print("Arch Linux:")
        print("  sudo pacman -S ffmpeg")
    
    print("\n" + "="*60)
    print("After installation, restart the application.")
    print("="*60 + "\n")

def main():
    """Main function."""
    print("Checking FFmpeg installation...")
    is_installed, version_info = check_ffmpeg()
    
    if is_installed:
        print("✓ FFmpeg is installed!")
        print(f"  Version: {version_info}")
        print("\nYou can now run the MP4 to MP3 converter application.")
    else:
        print("✗ FFmpeg is not installed or not found in PATH.")
        print_installation_instructions()

if __name__ == "__main__":
    main()


