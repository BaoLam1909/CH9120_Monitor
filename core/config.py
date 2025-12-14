# config.py
# CH9120 Monitor - Configuration settings
import json
import os
from pathlib import Path

class Config:
    """Configuration manager for CH9120 Monitor"""
    
    DEFAULT_CONFIG = {
        "serial": {
            "baudrate": 115200,
            "timeout": 0.1,
            "bytesize": 8,
            "parity": "N",
            "stopbits": 1
        },
        "monitor": {
            "refresh_interval": 150,  # ms
            "auto_connect": True,
            "log_to_file": True,
            "max_log_size": 1000  # lines
        },
        "ui": {
            "window_width": 800,
            "window_height": 600,
            "theme": "dark",
            "font_size": 10
        },
        "ports": {
            "node_a": "COM4",
            "node_b": "COM5"
        }
    }
    
    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                return self.DEFAULT_CONFIG.copy()
        return self.DEFAULT_CONFIG.copy()
    
    def save_config(self):
        """Save current configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)
    
    def get(self, key, default=None):
        """Get configuration value using dot notation"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key, value):
        """Set configuration value using dot notation"""
        keys = key.split('.')
        config = self.config
        
        # Navigate to the nested dictionary
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the value
        config[keys[-1]] = value
        self.save_config()
    
    def get_serial_config(self):
        """Get serial port configuration"""
        return self.get("serial")
    
    def get_monitor_config(self):
        """Get monitor configuration"""
        return self.get("monitor")
    
    def get_ui_config(self):
        """Get UI configuration"""
        return self.get("ui")
    
    def get_port_config(self):
        """Get port configuration"""
        return self.get("ports")

# Global configuration instance
config = Config()