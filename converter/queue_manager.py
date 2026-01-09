"""
Queue manager for batch processing MP4 to MP3 conversions.
"""
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Callable
from pathlib import Path
from converter.ffmpeg_converter import FFmpegConverter


class ConversionStatus(Enum):
    """Status of a conversion task."""
    PENDING = "Pending"
    PROCESSING = "Processing"
    COMPLETED = "Completed"
    FAILED = "Failed"
    CANCELLED = "Cancelled"


@dataclass
class ConversionTask:
    """Represents a single conversion task."""
    input_file: str
    output_file: str
    bitrate: str
    status: ConversionStatus = ConversionStatus.PENDING
    progress: float = 0.0
    error_message: Optional[str] = None


class QueueManager:
    """Manages a queue of conversion tasks."""
    
    def __init__(self):
        self.tasks: List[ConversionTask] = []
        self.current_task_index: Optional[int] = None
        self.converter = FFmpegConverter()
        self._cancelled = False
    
    def add_task(
        self,
        input_file: str,
        output_file: Optional[str] = None,
        bitrate: str = "192k"
    ) -> ConversionTask:
        """
        Add a conversion task to the queue.
        
        Args:
            input_file: Path to input MP4 file
            output_file: Optional output path (auto-generated if None)
            bitrate: Audio bitrate
        
        Returns:
            The created ConversionTask
        """
        if output_file is None:
            # Generate output filename
            input_path = Path(input_file)
            output_file = str(input_path.with_suffix('.mp3'))
        
        task = ConversionTask(
            input_file=input_file,
            output_file=output_file,
            bitrate=bitrate
        )
        self.tasks.append(task)
        return task
    
    def remove_task(self, index: int) -> bool:
        """
        Remove a task from the queue.
        
        Args:
            index: Index of task to remove
        
        Returns:
            True if removed successfully
        """
        if 0 <= index < len(self.tasks):
            task = self.tasks[index]
            if task.status == ConversionStatus.PROCESSING:
                return False  # Cannot remove processing task
            self.tasks.pop(index)
            if self.current_task_index is not None and index < self.current_task_index:
                self.current_task_index -= 1
            return True
        return False
    
    def clear_completed(self):
        """Remove all completed and failed tasks from the queue."""
        self.tasks = [
            task for task in self.tasks
            if task.status not in (ConversionStatus.COMPLETED, ConversionStatus.FAILED)
        ]
    
    def clear_all(self):
        """Clear all tasks from the queue."""
        self.tasks = []
        self.current_task_index = None
    
    def process_queue(
        self,
        progress_callback: Optional[Callable[[int, ConversionTask], None]] = None
    ):
        """
        Process all tasks in the queue.
        
        Args:
            progress_callback: Optional callback(task_index, task) for progress updates
        """
        self._cancelled = False
        
        for index, task in enumerate(self.tasks):
            if self._cancelled:
                task.status = ConversionStatus.CANCELLED
                break
            
            if task.status == ConversionStatus.COMPLETED:
                continue
            
            self.current_task_index = index
            task.status = ConversionStatus.PROCESSING
            task.progress = 0.0
            
            if progress_callback:
                progress_callback(index, task)
            
            def update_progress(progress: float, status: str):
                task.progress = progress
                if progress_callback:
                    progress_callback(index, task)
            
            try:
                success = self.converter.convert(
                    input_file=task.input_file,
                    output_file=task.output_file,
                    bitrate=task.bitrate,
                    progress_callback=update_progress
                )
                
                if success:
                    task.status = ConversionStatus.COMPLETED
                    task.progress = 100.0
                else:
                    task.status = ConversionStatus.FAILED
                    task.error_message = "Conversion failed"
                    
            except Exception as e:
                task.status = ConversionStatus.FAILED
                task.error_message = str(e)
            
            if progress_callback:
                progress_callback(index, task)
        
        self.current_task_index = None
    
    def cancel(self):
        """Cancel the current processing operation."""
        self._cancelled = True
    
    def get_task_count(self) -> int:
        """Get total number of tasks."""
        return len(self.tasks)
    
    def get_completed_count(self) -> int:
        """Get number of completed tasks."""
        return sum(1 for task in self.tasks if task.status == ConversionStatus.COMPLETED)
    
    def get_failed_count(self) -> int:
        """Get number of failed tasks."""
        return sum(1 for task in self.tasks if task.status == ConversionStatus.FAILED)

