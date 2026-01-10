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

def check_winget():
    """Check if winget is available on the system."""
    try:
        result = subprocess.run(
            ['winget', '--version'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def print_installation_instructions():
    """Print installation instructions based on the operating system."""
    system = platform.system()
    
    print("\n" + "="*60)
    print("FFmpeg Installation Instructions")
    print("="*60 + "\n")
    
    if system == "Windows":
        print("For Windows:")
        print("-" * 60)
        
        # Check if winget is available
        winget_available = check_winget()
        
        if winget_available:
            print("Option 1: Using winget (Recommended if available)")
            print("  1. Open PowerShell or Command Prompt")
            print("  2. Run: winget install ffmpeg")
            print("  3. Restart your terminal after installation")
            print()
            print("Option 2: Using Chocolatey")
            print("  1. Install Chocolatey from https://chocolatey.org/install")
            print("  2. Open PowerShell as Administrator")
            print("  3. Run: choco install ffmpeg")
            print()
        else:
            print("Note: winget is not available on your system.")
            print("      Install winget from Microsoft Store if you have Windows 10/11, or")
            print("      use one of the options below.\n")
            
            print("Option 1: Using Chocolatey (Recommended)")
            print("  1. Install Chocolatey from https://chocolatey.org/install")
            print("  2. Open PowerShell as Administrator")
            print("  3. Run: choco install ffmpeg")
            print()
            
        # Manual installation option number depends on winget availability
        option_number = "3" if winget_available else "2"
        print(f"Option {option_number}: Manual Installation")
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
        
        if not winget_available:
            print()
            print("To enable winget (optional):")
            print("  1. Open Microsoft Store")
            print("  2. Search for 'App Installer'")
            print("  3. Update or install it (winget is included)")
            print("  4. Restart your terminal and try: winget install ffmpeg")
        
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


