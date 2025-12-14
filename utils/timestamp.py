# timestamp.py
# CH9120 Monitor - Time utility functions
from datetime import datetime
import time

def get_time():
    """Return current time in HH:MM:SS format"""
    return datetime.now().strftime("%H:%M:%S")

def get_full_timestamp():
    """Return full timestamp: YYYY-MM-DD HH:MM:SS"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_time_millis():
    """Return current time with milliseconds"""
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

def get_timestamp_for_filename():
    """Return timestamp suitable for filenames"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def sleep_ms(ms):
    """Sleep for milliseconds"""
    time.sleep(ms / 1000.0)