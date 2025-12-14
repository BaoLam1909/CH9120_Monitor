# file_handler.py
# CH9120 Monitor - File handling utilities
import json
import os
import csv
from datetime import datetime
from pathlib import Path
from .timestamp import get_timestamp_for_filename

def save_log(data, filename=None, directory="logs"):
    """Save log data to file"""
    if filename is None:
        filename = f"ch9120_log_{get_timestamp_for_filename()}.txt"
    
    # Create directory if it doesn't exist
    os.makedirs(directory, exist_ok=True)
    
    filepath = os.path.join(directory, filename)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            if isinstance(data, list):
                for line in data:
                    f.write(str(line) + '\n')
            else:
                f.write(str(data))
        return True
    except Exception as e:
        print(f"Error saving log: {e}")
        return False

def load_config_file(filepath):
    """Load configuration from JSON file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Config file not found: {filepath}")
        return None
    except json.JSONDecodeError:
        print(f"Invalid JSON in config file: {filepath}")
        return None

def read_file_lines(filepath):
    """Read all lines from a text file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.readlines()
    except:
        return []

def append_to_file(filepath, data):
    """Append data to file"""
    try:
        with open(filepath, 'a', encoding='utf-8') as f:
            f.write(data + '\n')
        return True
    except:
        return False
# Thêm vào cuối file file_handler.py

class FileHandler:
    """Class-based file handler with additional features"""
    
    def __init__(self, log_dir="logs", max_files=10):
        self.log_dir = log_dir
        self.max_files = max_files
        os.makedirs(log_dir, exist_ok=True)
    
    def save_data(self, data, filename=None):
        """Save data to file"""
        if filename is None:
            filename = f"log_{get_timestamp_for_filename()}.txt"
        
        filepath = os.path.join(self.log_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                if isinstance(data, dict):
                    json.dump(data, f, indent=4)
                elif isinstance(data, list):
                    for item in data:
                        f.write(str(item) + '\n')
                else:
                    f.write(str(data))
            
            # Clean up old files if needed
            self._cleanup_old_files()
            
            return True
        except Exception as e:
            print(f"Error saving file: {e}")
            return False
    
    def load_data(self, filename):
        """Load data from file"""
        filepath = os.path.join(self.log_dir, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                if filename.endswith('.json'):
                    return json.load(f)
                else:
                    return f.read()
        except Exception as e:
            print(f"Error loading file: {e}")
            return None
    
    def append_data(self, data, filename="current_log.txt"):
        """Append data to file"""
        filepath = os.path.join(self.log_dir, filename)
        
        try:
            with open(filepath, 'a', encoding='utf-8') as f:
                f.write(str(data) + '\n')
            return True
        except Exception as e:
            print(f"Error appending to file: {e}")
            return False
    
    def list_logs(self):
        """List all log files"""
        try:
            files = os.listdir(self.log_dir)
            return sorted(files)
        except:
            return []
    
    def _cleanup_old_files(self):
        """Remove old log files if exceeding max_files limit"""
        try:
            files = self.list_logs()
            if len(files) > self.max_files:
                # Sort by modification time
                files_with_time = []
                for f in files:
                    filepath = os.path.join(self.log_dir, f)
                    mtime = os.path.getmtime(filepath)
                    files_with_time.append((mtime, f))
                
                # Sort by modification time (oldest first)
                files_with_time.sort()
                
                # Remove oldest files
                for i in range(len(files_with_time) - self.max_files):
                    old_file = files_with_time[i][1]
                    old_filepath = os.path.join(self.log_dir, old_file)
                    os.remove(old_filepath)
                    
        except Exception as e:
            print(f"Error cleaning up files: {e}")
    
    @staticmethod
    def export_text(data, filename=None, directory="exports", format="txt"):
        """
        Static method to export text data
        Args:
            data: Text data to export
            filename: Output filename
            directory: Output directory
            format: File format
        Returns:
            str: Path to exported file
        """
        if filename is None:
            timestamp = get_timestamp_for_filename()
            filename = f"export_{timestamp}.{format}"
        
        # Tạo thư mục nếu chưa có
        os.makedirs(directory, exist_ok=True)
        filepath = os.path.join(directory, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                if format == "json":
                    if isinstance(data, dict) or isinstance(data, list):
                        json.dump(data, f, indent=4)
                    else:
                        f.write(json.dumps({"data": str(data)}, indent=4))
                elif format == "csv":
                    # Simple CSV export
                    if isinstance(data, list):
                        writer = csv.writer(f)
                        for row in data:
                            if isinstance(row, list):
                                writer.writerow(row)
                            else:
                                writer.writerow([str(row)])
                    else:
                        f.write(str(data))
                else:  # txt format
                    f.write(str(data))
            
            return filepath
            
        except Exception as e:
            print(f"Error exporting text: {e}")
            return None
    
    def export_text_instance(self, data, filename=None, format="txt"):
        """Instance method version of export_text"""
        return FileHandler.export_text(data, filename, self.log_dir, format)
    
    def export_log(self, log_data, filename=None):
        """Export log data with timestamp"""
        if filename is None:
            filename = f"log_export_{get_timestamp_for_filename()}.txt"
        
        export_data = []
        for entry in log_data:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            export_data.append(f"[{timestamp}] {entry}")
        
        return self.export_text('\n'.join(export_data), filename, "txt")
    
    def read_text_file(self, filename):
        """Read entire text file"""
        filepath = os.path.join(self.log_dir, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except:
            return None
    
    def write_text_file(self, data, filename):
        """Write text to file"""
        filepath = os.path.join(self.log_dir, filename)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(data)
            return True
        except:
            return False

# Thêm export FileHandler
__all__ = ['save_log', 'load_config_file', 'read_file_lines', 'append_to_file', 'FileHandler']