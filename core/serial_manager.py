# serial_manager.py
# CH9120 Monitor - Serial port manager
import serial
import serial.tools.list_ports
from queue import Queue
import threading
import time
from utils.timestamp import get_time

class SerialManager:
    """
    Manages serial port connections and communication with thread-safe operations
    FIXED: Added threading.Lock for race condition prevention
    """
    
    def __init__(self, config):
        self.config = config
        self.connections = {}
        self.rx_queues = {}
        self.tx_queues = {}
        self.running = False
        self.threads = {}
        self.connections_lock = threading.Lock()  # FIXED: Thread safety
        self.monitor_events = {}  # FIXED: Event flags for thread control
        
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
    
    def connect(self, port, baudrate=115200, timeout=1.0):
        """
        Connect to a serial port and auto-start monitoring thread
        FIXED: 
        - timeout changed from 0.1s to 1.0s for proper packet receive
        - Auto-start monitoring thread in this method
        """
        with self.connections_lock:  # FIXED: Lock before checking/modifying
            if port in self.connections:
                return True
        
        try:
            ser = serial.Serial(
                port=port,
                baudrate=baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=timeout  # FIXED: Increased from 0.1s to 1.0s
            )
            
            with self.connections_lock:  # FIXED: Lock before modifying
                self.connections[port] = ser
                self.rx_queues[port] = Queue()
                self.tx_queues[port] = Queue()
                self.monitor_events[port] = threading.Event()
                self.monitor_events[port].set()
            
            # FIXED: Auto-start monitoring thread for this port
            self.running = True
            thread = threading.Thread(
                target=self._monitor_port,
                args=(port,),
                daemon=True,
                name=f"Monitor-{port}"
            )
            with self.connections_lock:
                self.threads[port] = thread
            thread.start()
            
            print(f"{get_time()} [OK] Connected to {port} at {baudrate} baud")
            return True
            
        except serial.SerialException as e:
            print(f"{get_time()} [ERROR] Failed to connect to {port}: {e}")
            return False
    
    def disconnect(self, port):
        """
        Disconnect from a serial port with proper cleanup
        FIXED: Proper cleanup of threads, queues, and event flags
        """
        with self.connections_lock:
            if port not in self.connections:
                return False
            
            try:
                # Signal monitoring thread to stop
                if port in self.monitor_events:
                    self.monitor_events[port].clear()
                
                # Close serial connection
                if self.connections[port].is_open:
                    self.connections[port].close()
                
                # Clean up resources
                del self.connections[port]
                del self.rx_queues[port]
                del self.tx_queues[port]
                del self.monitor_events[port]
                
                # Remove thread reference
                if port in self.threads:
                    del self.threads[port]
                
                print(f"{get_time()} [OK] Disconnected from {port}")
                return True
            except Exception as e:
                print(f"{get_time()} [ERROR] Error disconnecting {port}: {e}")
                return False
    
    def send_data(self, port, data):
        """Send data to a serial port with thread safety"""
        with self.connections_lock:
            if port not in self.connections:
                return False
            if not self.connections[port].is_open:
                return False
            
            try:
                if isinstance(data, str):
                    data = data.encode()
                self.connections[port].write(data)
                return True
            except Exception as e:
                print(f"{get_time()} [ERROR] Failed to send to {port}: {e}")
                return False
    
    def receive_data(self, port):
        """
        Receive data from a serial port with thread safety
        Non-blocking read with proper timeout
        """
        with self.connections_lock:
            if port not in self.connections:
                return None
            if not self.connections[port].is_open:
                return None
            
            try:
                if self.connections[port].in_waiting:
                    data = self.connections[port].read(
                        self.connections[port].in_waiting
                    )
                    return data.decode(errors='ignore')
            except Exception as e:
                print(f"{get_time()} [ERROR] Failed to receive from {port}: {e}")
        
        return None
    
    def start_monitoring(self):
        """Start monitoring threads for all connections (deprecated - use auto-start in connect)"""
        self.running = True
        # Threads are now auto-started in connect() method
        pass
    
    def stop_monitoring(self):
        """Stop all monitoring threads with proper cleanup"""
        self.running = False
        
        with self.connections_lock:
            # Signal all threads to stop
            for port in self.monitor_events:
                self.monitor_events[port].clear()
            
            # Wait for all threads to finish
            threads_to_join = list(self.threads.values())
        
        for thread in threads_to_join:
            thread.join(timeout=1.0)
    
    def _monitor_port(self, port):
        """
        Monitor a single port for incoming data (Queue-based, non-blocking)
        FIXED: Use event flag for proper thread control, 1.0s timeout
        """
        print(f"{get_time()} [INFO] Monitor thread started for {port}")
        
        while self.running:
            try:
                # Check if this port is still connected
                with self.connections_lock:
                    if port not in self.connections:
                        break
                    if not self.monitor_events[port].is_set():
                        break
                
                # Non-blocking receive with proper timeout
                data = self.receive_data(port)
                if data and data.strip():  # Only queue non-empty data
                    with self.connections_lock:
                        if port in self.rx_queues:
                            self.rx_queues[port].put({
                                'timestamp': get_time(),
                                'port': port,
                                'data': data.strip()
                            })
                
                time.sleep(0.05)  # FIXED: More reasonable sleep interval
                
            except Exception as e:
                print(f"{get_time()} [ERROR] Monitor error on {port}: {e}")
                time.sleep(0.1)
        
        print(f"{get_time()} [INFO] Monitor thread stopped for {port}")
    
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