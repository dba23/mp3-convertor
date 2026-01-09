"""
Main GUI window for MP4 to MP3 converter.
"""
import os
from pathlib import Path
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QLabel, QProgressBar,
    QListWidget, QListWidgetItem, QMessageBox, QComboBox,
    QGroupBox, QLineEdit
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
from converter.queue_manager import QueueManager, ConversionTask, ConversionStatus


class ConversionWorker(QThread):
    """Worker thread for processing conversion queue."""
    
    progress_updated = pyqtSignal(int, object)  # task_index, task
    
    def __init__(self, queue_manager: QueueManager):
        super().__init__()
        self.queue_manager = queue_manager
    
    def run(self):
        """Process the queue."""
        self.queue_manager.process_queue(
            progress_callback=lambda idx, task: self.progress_updated.emit(idx, task)
        )
    
    def cancel(self):
        """Cancel the conversion process."""
        self.queue_manager.cancel()


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.queue_manager = QueueManager()
        self.worker_thread: Optional[ConversionWorker] = None
        self.output_directory = ""
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("MP4 to MP3 Converter")
        self.setMinimumSize(800, 600)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("MP4 to MP3 Converter")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        # File selection section
        file_group = QGroupBox("File Selection")
        file_layout = QVBoxLayout()
        
        file_buttons_layout = QHBoxLayout()
        self.add_files_btn = QPushButton("Add MP4 Files")
        self.add_files_btn.clicked.connect(self.add_files)
        self.add_files_btn.setMinimumHeight(40)
        
        self.output_dir_btn = QPushButton("Select Output Directory")
        self.output_dir_btn.clicked.connect(self.select_output_directory)
        self.output_dir_btn.setMinimumHeight(40)
        
        file_buttons_layout.addWidget(self.add_files_btn)
        file_buttons_layout.addWidget(self.output_dir_btn)
        file_layout.addLayout(file_buttons_layout)
        
        # Output directory display
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("Output:"))
        self.output_label = QLabel("(Default: Same as input files)")
        self.output_label.setStyleSheet("color: gray;")
        output_layout.addWidget(self.output_label)
        file_layout.addLayout(output_layout)
        
        file_group.setLayout(file_layout)
        main_layout.addWidget(file_group)
        
        # Settings section
        settings_group = QGroupBox("Audio Quality")
        settings_layout = QHBoxLayout()
        settings_layout.addWidget(QLabel("Bitrate:"))
        self.bitrate_combo = QComboBox()
        self.bitrate_combo.addItems(["128k", "192k", "256k", "320k"])
        self.bitrate_combo.setCurrentText("192k")
        settings_layout.addWidget(self.bitrate_combo)
        settings_layout.addStretch()
        settings_group.setLayout(settings_layout)
        main_layout.addWidget(settings_group)
        
        # Queue list
        queue_group = QGroupBox("Conversion Queue")
        queue_layout = QVBoxLayout()
        
        queue_buttons_layout = QHBoxLayout()
        self.remove_btn = QPushButton("Remove Selected")
        self.remove_btn.clicked.connect(self.remove_selected_task)
        self.remove_btn.setEnabled(False)
        
        self.clear_completed_btn = QPushButton("Clear Completed")
        self.clear_completed_btn.clicked.connect(self.clear_completed_tasks)
        
        self.clear_all_btn = QPushButton("Clear All")
        self.clear_all_btn.clicked.connect(self.clear_all_tasks)
        
        queue_buttons_layout.addWidget(self.remove_btn)
        queue_buttons_layout.addWidget(self.clear_completed_btn)
        queue_buttons_layout.addWidget(self.clear_all_btn)
        queue_buttons_layout.addStretch()
        
        queue_layout.addLayout(queue_buttons_layout)
        
        self.queue_list = QListWidget()
        self.queue_list.itemSelectionChanged.connect(
            lambda: self.remove_btn.setEnabled(len(self.queue_list.selectedItems()) > 0)
        )
        queue_layout.addWidget(self.queue_list)
        
        queue_group.setLayout(queue_layout)
        main_layout.addWidget(queue_group)
        
        # Progress section
        progress_group = QGroupBox("Progress")
        progress_layout = QVBoxLayout()
        
        self.overall_progress = QProgressBar()
        self.overall_progress.setMinimum(0)
        self.overall_progress.setMaximum(100)
        self.overall_progress.setValue(0)
        progress_layout.addWidget(self.overall_progress)
        
        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        progress_layout.addWidget(self.status_label)
        
        progress_group.setLayout(progress_layout)
        main_layout.addWidget(progress_group)
        
        # Control buttons
        control_layout = QHBoxLayout()
        control_layout.addStretch()
        
        self.convert_btn = QPushButton("Start Conversion")
        self.convert_btn.setMinimumHeight(45)
        self.convert_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.convert_btn.clicked.connect(self.start_conversion)
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setMinimumHeight(45)
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self.cancel_conversion)
        
        control_layout.addWidget(self.convert_btn)
        control_layout.addWidget(self.cancel_btn)
        control_layout.addStretch()
        
        main_layout.addLayout(control_layout)
        
        # Update UI
        self.update_queue_display()
        self.update_overall_progress()
    
    def add_files(self):
        """Open file dialog to add MP4 files."""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select MP4 Files",
            "",
            "MP4 Files (*.mp4);;All Files (*)"
        )
        
        if files:
            bitrate = self.bitrate_combo.currentText()
            for file_path in files:
                output_file = None
                if self.output_directory:
                    # Use selected output directory
                    input_path = Path(file_path)
                    output_file = str(Path(self.output_directory) / input_path.with_suffix('.mp3').name)
                
                self.queue_manager.add_task(
                    input_file=file_path,
                    output_file=output_file,
                    bitrate=bitrate
                )
            
            self.update_queue_display()
            self.update_overall_progress()
    
    def select_output_directory(self):
        """Select output directory for converted files."""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select Output Directory"
        )
        
        if directory:
            self.output_directory = directory
            self.output_label.setText(directory)
            self.output_label.setStyleSheet("color: black;")
            
            # Update existing tasks with new output directory
            for task in self.queue_manager.tasks:
                if task.status == ConversionStatus.PENDING:
                    input_path = Path(task.input_file)
                    task.output_file = str(Path(directory) / input_path.with_suffix('.mp3').name)
            
            self.update_queue_display()
    
    def remove_selected_task(self):
        """Remove selected task from queue."""
        selected_items = self.queue_list.selectedItems()
        if not selected_items:
            return
        
        for item in selected_items:
            index = self.queue_list.row(item)
            if self.queue_manager.remove_task(index):
                self.update_queue_display()
                self.update_overall_progress()
    
    def clear_completed_tasks(self):
        """Clear completed and failed tasks."""
        self.queue_manager.clear_completed()
        self.update_queue_display()
        self.update_overall_progress()
    
    def clear_all_tasks(self):
        """Clear all tasks."""
        reply = QMessageBox.question(
            self,
            "Clear All",
            "Are you sure you want to clear all tasks?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.queue_manager.clear_all()
            self.update_queue_display()
            self.update_overall_progress()
    
    def update_queue_display(self):
        """Update the queue list display."""
        self.queue_list.clear()
        
        for task in self.queue_manager.tasks:
            input_name = Path(task.input_file).name
            status_icon = {
                ConversionStatus.PENDING: "⏳",
                ConversionStatus.PROCESSING: "🔄",
                ConversionStatus.COMPLETED: "✅",
                ConversionStatus.FAILED: "❌",
                ConversionStatus.CANCELLED: "🚫"
            }.get(task.status, "❓")
            
            if task.status == ConversionStatus.PROCESSING:
                item_text = f"{status_icon} {input_name} - {task.status.value} ({task.progress:.1f}%)"
            elif task.status == ConversionStatus.FAILED:
                item_text = f"{status_icon} {input_name} - {task.status.value}: {task.error_message}"
            else:
                item_text = f"{status_icon} {input_name} - {task.status.value}"
            
            item = QListWidgetItem(item_text)
            self.queue_list.addItem(item)
    
    def update_overall_progress(self):
        """Update overall progress bar."""
        total = self.queue_manager.get_task_count()
        completed = self.queue_manager.get_completed_count()
        
        if total > 0:
            progress = (completed / total) * 100
            self.overall_progress.setValue(int(progress))
            self.status_label.setText(
                f"Completed: {completed}/{total} files"
            )
        else:
            self.overall_progress.setValue(0)
            self.status_label.setText("Ready")
    
    def start_conversion(self):
        """Start the conversion process."""
        if self.queue_manager.get_task_count() == 0:
            QMessageBox.warning(self, "No Files", "Please add files to convert.")
            return
        
        # Check if there are any pending tasks
        pending_tasks = [
            task for task in self.queue_manager.tasks
            if task.status == ConversionStatus.PENDING
        ]
        
        if not pending_tasks:
            QMessageBox.information(
                self,
                "No Pending Tasks",
                "All tasks have been processed. Clear completed tasks to add new ones."
            )
            return
        
        # Disable controls
        self.convert_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.add_files_btn.setEnabled(False)
        
        # Start worker thread
        self.worker_thread = ConversionWorker(self.queue_manager)
        self.worker_thread.progress_updated.connect(self.on_progress_updated)
        self.worker_thread.finished.connect(self.on_conversion_finished)
        self.worker_thread.start()
    
    def cancel_conversion(self):
        """Cancel the conversion process."""
        if self.worker_thread and self.worker_thread.isRunning():
            self.worker_thread.cancel()
            self.worker_thread.wait()
            self.status_label.setText("Conversion cancelled")
    
    def on_progress_updated(self, task_index: int, task: ConversionTask):
        """Handle progress update from worker thread."""
        self.update_queue_display()
        self.update_overall_progress()
        
        if task.status == ConversionStatus.PROCESSING:
            self.status_label.setText(
                f"Converting: {Path(task.input_file).name} ({task.progress:.1f}%)"
            )
    
    def on_conversion_finished(self):
        """Handle conversion completion."""
        self.convert_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.add_files_btn.setEnabled(True)
        
        completed = self.queue_manager.get_completed_count()
        failed = self.queue_manager.get_failed_count()
        total = self.queue_manager.get_task_count()
        
        if completed == total:
            self.status_label.setText(f"All conversions completed! ({completed} files)")
            QMessageBox.information(
                self,
                "Success",
                f"Successfully converted {completed} file(s)!"
            )
        elif failed > 0:
            self.status_label.setText(
                f"Completed: {completed}, Failed: {failed} out of {total} files"
            )
            QMessageBox.warning(
                self,
                "Conversion Finished",
                f"Completed: {completed}\nFailed: {failed}\nTotal: {total}"
            )
        
        self.update_queue_display()
        self.update_overall_progress()

