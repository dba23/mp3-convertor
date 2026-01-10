"""
MP4 to MP3 Converter - Main Entry Point
"""
import sys
import subprocess

from PyQt5.QtWidgets import QApplication, QMessageBox  
from gui.main_window import MainWindow
from converter.ffmpeg_converter import FFmpegConverter


def check_ffmpeg():
    """Check if FFmpeg is available."""
    try:
        converter = FFmpegConverter()
        return True, None
    except RuntimeError as e:
        return False, str(e)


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


def main():
    """Main application entry point."""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern look
    
    # Check FFmpeg availability
    ffmpeg_available, error_msg = check_ffmpeg()
    if not ffmpeg_available:
        import platform
        system = platform.system()
        
        if system == "Windows":
            winget_available = check_winget()
            if winget_available:
                instructions = (
                    "FFmpeg is not installed or not found in PATH.\n\n"
                    "Installation Options:\n"
                    "1. Using winget: winget install ffmpeg\n"
                    "2. Using Chocolatey: choco install ffmpeg\n"
                    "3. Manual: Download from https://www.gyan.dev/ffmpeg/builds/\n\n"
                    "After installation, add FFmpeg to your system PATH and restart the application.\n\n"
                    "Run 'python install_ffmpeg_helper.py' for detailed instructions."
                )
            else:
                instructions = (
                    "FFmpeg is not installed or not found in PATH.\n\n"
                    "Installation Options:\n"
                    "1. Using Chocolatey: choco install ffmpeg\n"
                    "2. Manual: Download from https://www.gyan.dev/ffmpeg/builds/\n\n"
                    "Note: winget is not available on your system.\n"
                    "      Install 'App Installer' from Microsoft Store to enable winget.\n\n"
                    "After installation, add FFmpeg to your system PATH and restart the application.\n\n"
                    "Run 'python install_ffmpeg_helper.py' for detailed instructions."
                )
        elif system == "Darwin":
            instructions = (
                "FFmpeg is not installed or not found in PATH.\n\n"
                "Install using Homebrew:\n"
                "brew install ffmpeg\n\n"
                "Run 'python install_ffmpeg_helper.py' for detailed instructions."
            )
        else:
            instructions = (
                "FFmpeg is not installed or not found in PATH.\n\n"
                "Install using your package manager:\n"
                "Ubuntu/Debian: sudo apt install ffmpeg\n"
                "Fedora: sudo dnf install ffmpeg\n"
                "Arch: sudo pacman -S ffmpeg\n\n"
                "Run 'python install_ffmpeg_helper.py' for detailed instructions."
            )
        
        QMessageBox.critical(
            None,
            "FFmpeg Not Found",
            instructions
        )
        sys.exit(1)
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

