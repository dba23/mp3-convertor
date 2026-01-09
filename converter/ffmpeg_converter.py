"""
FFmpeg-based MP4 to MP3 converter with progress tracking.
"""
import subprocess
import re
import os
from pathlib import Path
from typing import Optional, Callable


class FFmpegConverter:
    """Handles MP4 to MP3 conversion using FFmpeg."""
    
    def __init__(self):
        self._check_ffmpeg_available()
    
    def _check_ffmpeg_available(self):
        """Check if FFmpeg is available in the system."""
        try:
            subprocess.run(
                ['ffmpeg', '-version'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError(
                "FFmpeg is not installed or not found in PATH. "
                "Please install FFmpeg from https://ffmpeg.org/download.html"
            )
    
    def convert(
        self,
        input_file: str,
        output_file: str,
        bitrate: str = "192k",
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> bool:
        """
        Convert MP4 file to MP3.
        
        Args:
            input_file: Path to input MP4 file
            output_file: Path to output MP3 file
            bitrate: Audio bitrate (e.g., "128k", "192k", "320k")
            progress_callback: Optional callback function(progress: float, status: str)
        
        Returns:
            True if conversion successful, False otherwise
        """
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        # Ensure output directory exists
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # FFmpeg command
        cmd = [
            'ffmpeg',
            '-i', input_file,
            '-vn',  # No video
            '-acodec', 'libmp3lame',  # MP3 codec
            '-ab', bitrate,  # Audio bitrate
            '-y',  # Overwrite output file if exists
            output_file
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                bufsize=1
            )
            
            duration = None
            current_time = None
            
            # Parse FFmpeg output for progress
            while True:
                line = process.stderr.readline()
                if not line:
                    break
                
                # Extract duration
                duration_match = re.search(r'Duration: (\d{2}):(\d{2}):(\d{2})\.(\d{2})', line)
                if duration_match:
                    hours, minutes, seconds, centiseconds = duration_match.groups()
                    duration = (
                        int(hours) * 3600 +
                        int(minutes) * 60 +
                        int(seconds) +
                        int(centiseconds) / 100
                    )
                
                # Extract current time
                time_match = re.search(r'time=(\d{2}):(\d{2}):(\d{2})\.(\d{2})', line)
                if time_match:
                    hours, minutes, seconds, centiseconds = time_match.groups()
                    current_time = (
                        int(hours) * 3600 +
                        int(minutes) * 60 +
                        int(seconds) +
                        int(centiseconds) / 100
                    )
                    
                    # Calculate progress
                    if duration and progress_callback:
                        progress = min(current_time / duration * 100, 100.0)
                        status = f"Converting... {progress:.1f}%"
                        progress_callback(progress, status)
            
            process.wait()
            
            if process.returncode == 0:
                if progress_callback:
                    progress_callback(100.0, "Conversion complete!")
                return True
            else:
                error_output = process.stderr.read() if process.stderr else "Unknown error"
                raise RuntimeError(f"FFmpeg conversion failed: {error_output}")
                
        except Exception as e:
            if progress_callback:
                progress_callback(0.0, f"Error: {str(e)}")
            raise
    
    def get_audio_info(self, input_file: str) -> dict:
        """
        Get audio information from MP4 file.
        
        Args:
            input_file: Path to input MP4 file
        
        Returns:
            Dictionary with audio information
        """
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_streams',
            input_file
        ]
        
        try:
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True,
                text=True
            )
            import json
            data = json.loads(result.stdout)
            
            # Find audio stream
            for stream in data.get('streams', []):
                if stream.get('codec_type') == 'audio':
                    return {
                        'codec': stream.get('codec_name', 'unknown'),
                        'bitrate': stream.get('bit_rate', 'unknown'),
                        'sample_rate': stream.get('sample_rate', 'unknown'),
                        'channels': stream.get('channels', 'unknown'),
                        'duration': stream.get('duration', 'unknown')
                    }
            return {}
        except Exception:
            return {}

