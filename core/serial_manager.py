# serial_manager.py
# CH9120 Monitor - Serial port manager
import serial
import serial.tools.list_ports
from queue import Queue
import threading
import time
from utils.timestamp import get_time

class SerialManager:
    """Manages serial port connections and communication"""
    
    def __init__(self, config):
        self.config = config
        self.connections = {}
        self.rx_queues = {}
        self.tx_queues = {}
        self.running = False
        self.threads = []
        
    def discover_ports(self):
        """Discover all available COM ports"""
        ports = []
        for port in serial.tools.list_ports.comports():
            port_info = {
                'device': port.device,
                'name': port.name,
                'description': port.description,
                'hwid': port.hwid,
                'vid': None,
                'pid': None
            }
            
            # Parse VID/PID from hwid
            if 'VID' in port.hwid and 'PID' in port.hwid:
                try:
                    parts = port.hwid.split(' ')
                    for part in parts:
                        if 'VID' in part and 'PID' in part:
                            vid_pid = part.split(':')[1]
                            vid, pid = vid_pid.split('&')
                            port_info['vid'] = vid
                            port_info['pid'] = pid
                except:
                    pass
            
            ports.append(port_info)
        return ports
    
    def connect(self, port, baudrate=115200, timeout=0.1):
        """Connect to a serial port"""
        if port in self.connections:
            return True
            
        try:
            ser = serial.Serial(
                port=port,
                baudrate=baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=timeout
            )
            
            self.connections[port] = ser
            self.rx_queues[port] = Queue()
            self.tx_queues[port] = Queue()
            
            print(f"{get_time()} 🔌 Connected to {port} at {baudrate} baud")
            return True
            
        except serial.SerialException as e:
            print(f"{get_time()} ❌ Failed to connect to {port}: {e}")
            return False
    
    def disconnect(self, port):
        """Disconnect from a serial port"""
        if port in self.connections:
            try:
                self.connections[port].close()
                del self.connections[port]
                del self.rx_queues[port]
                del self.tx_queues[port]
                print(f"{get_time()} 🔻 Disconnected from {port}")
                return True
            except:
                return False
        return False
    
    def send_data(self, port, data):
        """Send data to a serial port"""
        if port in self.connections and self.connections[port].is_open:
            try:
                if isinstance(data, str):
                    data = data.encode()
                self.connections[port].write(data)
                return True
            except:
                return False
        return False
    
    def receive_data(self, port):
        """Receive data from a serial port"""
        if port in self.connections and self.connections[port].is_open:
            try:
                if self.connections[port].in_waiting:
                    data = self.connections[port].read(self.connections[port].in_waiting)
                    return data.decode(errors='ignore')
            except:
                pass
        return None
    
    def start_monitoring(self):
        """Start monitoring threads for all connections"""
        self.running = True
        for port in self.connections.keys():
            thread = threading.Thread(target=self._monitor_port, args=(port,))
            thread.daemon = True
            thread.start()
            self.threads.append(thread)
    
    def stop_monitoring(self):
        """Stop all monitoring threads"""
        self.running = False
        for thread in self.threads:
            thread.join(timeout=1)
        self.threads.clear()
    
    def _monitor_port(self, port):
        """Monitor a single port for incoming data"""
        while self.running and port in self.connections:
            try:
                data = self.receive_data(port)
                if data:
                    self.rx_queues[port].put({
                        'timestamp': get_time(),
                        'port': port,
                        'data': data.strip()
                    })
                time.sleep(0.01)
            except:
                time.sleep(0.1)
    
    def get_received_data(self, port):
        """Get received data from queue"""
        if port in self.rx_queues and not self.rx_queues[port].empty():
            return self.rx_queues[port].get()
        return None
    
    def close_all(self):
        """Close all serial connections"""
        self.stop_monitoring()
        for port in list(self.connections.keys()):
            self.disconnect(port)