# com_monitor.py
# CH9120 Monitor - COM port monitoring utility
import serial.tools.list_ports
import time
from utils.timestamp import get_time, get_full_timestamp
from utils.file_handler import save_log

class COMMonitor:
    """Monitor COM port status and changes"""
    
    def __init__(self, interval=1.0):
        self.interval = interval
        self.previous_ports = set()
        self.running = False
        self.log = []
        
    def get_ports(self):
        """Get list of available COM ports"""
        ports = []
        for port in serial.tools.list_ports.comports():
            ports.append({
                'device': port.device,
                'name': port.name,
                'description': port.description,
                'hwid': port.hwid
            })
        return ports
    
    def monitor(self, callback=None):
        """Monitor port changes"""
        self.running = True
        
        print(f"{get_full_timestamp()} - Starting COM port monitor")
        print("Press Ctrl+C to stop\n")
        
        try:
            while self.running:
                current_ports = {port['device'] for port in self.get_ports()}
                
                # Detect new ports
                new_ports = current_ports - self.previous_ports
                if new_ports:
                    message = f"{get_time()} - New ports detected: {', '.join(new_ports)}"
                    print(message)
                    self.log.append(message)
                    if callback:
                        callback('new', list(new_ports))
                
                # Detect removed ports
                removed_ports = self.previous_ports - current_ports
                if removed_ports:
                    message = f"{get_time()} - Ports removed: {', '.join(removed_ports)}"
                    print(message)
                    self.log.append(message)
                    if callback:
                        callback('removed', list(removed_ports))
                
                # Update previous ports
                if new_ports or removed_ports:
                    self.previous_ports = current_ports
                
                time.sleep(self.interval)
                
        except KeyboardInterrupt:
            print(f"\n{get_time()} - Monitoring stopped by user")
        finally:
            self.running = False
            
    def stop(self):
        """Stop monitoring"""
        self.running = False
    
    def save_monitor_log(self, filename=None):
        """Save monitoring log to file"""
        if self.log:
            save_log(self.log, filename)
            return True
        return False