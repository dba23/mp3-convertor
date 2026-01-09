# MP4 to MP3 Converter

A cross-platform desktop application for converting MP4 video files to MP3 audio files with a modern, user-friendly interface.

## Features

- **Batch Processing**: Convert multiple MP4 files at once
- **Progress Tracking**: Real-time progress bars and status updates
- **Quality Control**: Selectable audio bitrate (128k, 192k, 256k, 320k)
- **Queue Management**: Add, remove, and manage conversion tasks
- **Modern UI**: Clean and intuitive graphical interface
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Requirements

### System Requirements

- **Python**: 3.10 or higher
- **FFmpeg**: Must be installed and available in system PATH

### FFmpeg Installation

FFmpeg is required for video/audio conversion. Install it based on your operating system:

#### Windows

1. Download FFmpeg from [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)
2. Extract the archive to a folder (e.g., `C:\ffmpeg`)
3. Add FFmpeg to your system PATH:
   - Open "Environment Variables" in Windows Settings
   - Edit the "Path" variable
   - Add the `bin` folder path (e.g., `C:\ffmpeg\bin`)
4. Verify installation by opening Command Prompt and running:
   ```bash
   ffmpeg -version
   ```

#### macOS

Using Homebrew:
```bash
brew install ffmpeg
```

Or download from [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)

#### Linux

Ubuntu/Debian:
```bash
sudo apt update
sudo apt install ffmpeg
```

Fedora:
```bash
sudo dnf install ffmpeg
```

Arch Linux:
```bash
sudo pacman -S ffmpeg
```

## Installation

1. **Clone or download this repository**

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   
   Windows:
   ```bash
   venv\Scripts\activate
   ```
   
   macOS/Linux:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the application**:
   ```bash
   python main.py
   ```

2. **Add MP4 files**:
   - Click "Add MP4 Files" button
   - Select one or more MP4 files from your computer

3. **Select output directory** (optional):
   - Click "Select Output Directory" to choose where MP3 files will be saved
   - If not selected, MP3 files will be saved in the same directory as the input files

4. **Choose audio quality**:
   - Select bitrate from the dropdown (128k, 192k, 256k, or 320k)
   - Higher bitrate = better quality but larger file size

5. **Start conversion**:
   - Click "Start Conversion" button
   - Monitor progress in real-time
   - Wait for completion notification

6. **Manage queue**:
   - Remove selected files from queue
   - Clear completed tasks
   - Clear all tasks

## Project Structure

```
mp4convertor/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── gui/
│   ├── __init__.py
│   └── main_window.py     # Main GUI window
├── converter/
│   ├── __init__.py
│   ├── ffmpeg_converter.py  # FFmpeg conversion logic
│   └── queue_manager.py     # Queue management
└── utils/
    └── __init__.py
```

## How It Works

1. **FFmpeg Integration**: The application uses FFmpeg (via subprocess) to perform the actual conversion
2. **Progress Tracking**: Parses FFmpeg's output to extract duration and current time for progress calculation
3. **Threading**: Conversion runs in a separate thread to keep the UI responsive
4. **Queue System**: Manages multiple conversion tasks with status tracking

## Troubleshooting

### "FFmpeg is not installed or not found in PATH"

- Ensure FFmpeg is installed on your system
- Verify FFmpeg is in your system PATH by running `ffmpeg -version` in terminal/command prompt
- Restart the application after installing FFmpeg

### Conversion fails

- Check that input MP4 files are not corrupted
- Ensure you have write permissions in the output directory
- Check available disk space

### Application won't start

- Verify Python 3.10+ is installed: `python --version`
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that PyQt6 is properly installed

## License

This project is open source and available for personal and commercial use.

## Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

## Acknowledgments

- Built with [PyQt6](https://www.riverbankcomputing.com/software/pyqt/)
- Uses [FFmpeg](https://ffmpeg.org/) for video/audio processing

