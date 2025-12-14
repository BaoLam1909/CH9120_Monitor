# quick_start.py - Chạy ngay không cần setup phức tạp
import sys
import os

# Fix import paths
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QLabel, QPushButton, QTextEdit, 
                            QLineEdit, QTabWidget, QGroupBox, QListWidget,
                            QListWidgetItem)
from PyQt5.QtCore import QTimer, QTime, Qt
from PyQt5.QtGui import QFont, QColor
import serial
import serial.tools.list_ports
import time

print("🚀 CH9120 Monitor - Quick Start Version")
print("=" * 60)

class QuickMonitor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.serial_ports = {}
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("CH9120 Monitor - Quick Start")
        self.setGeometry(100, 100, 900, 700)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        central.setLayout(layout)
        
        # Header
        header = QLabel("🔌 CH9120 Optical Duplex Monitor")
        header.setStyleSheet("font-size: 18px; font-weight: bold; color: #2196F3; padding: 10px;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # Tab 1: Main Monitor
        self.tab1 = self.create_monitor_tab()
        self.tabs.addTab(self.tab1, "📡 Main Monitor")
        
        # Tab 2: Debug
        self.tab2 = self.create_debug_tab()
        self.tabs.addTab(self.tab2, "🔧 Debug")
        
        layout.addWidget(self.tabs)
        
        # Status
        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)
        
        # Timer để update ports
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_ports)
        self.timer.start(1000)  # 1 giây
        
        # Initial update
        self.update_ports()
        
    def create_monitor_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        # COM Ports display
        ports_group = QGroupBox("COM Ports Status")
        ports_layout = QVBoxLayout()
        
        self.port_list = QListWidget()
        self.port_list.setMaximumHeight(100)
        ports_layout.addWidget(self.port_list)
        
        # Refresh button
        btn_refresh = QPushButton("🔄 Refresh Ports")
        btn_refresh.clicked.connect(self.update_ports)
        ports_layout.addWidget(btn_refresh)
        
        ports_group.setLayout(ports_layout)
        layout.addWidget(ports_group)
        
        # Send commands
        send_group = QGroupBox("Send Commands")
        send_layout = QHBoxLayout()
        
        self.cmd_input = QLineEdit()
        self.cmd_input.setPlaceholderText("Enter command to send...")
        
        self.btn_send_a = QPushButton("Send to COM4")
        self.btn_send_a.clicked.connect(lambda: self.send_command("COM4"))
        
        self.btn_send_b = QPushButton("Send to COM5")
        self.btn_send_b.clicked.connect(lambda: self.send_command("COM5"))
        
        send_layout.addWidget(self.cmd_input)
        send_layout.addWidget(self.btn_send_a)
        send_layout.addWidget(self.btn_send_b)
        
        send_group.setLayout(send_layout)
        layout.addWidget(send_group)
        
        # Log display
        log_group = QGroupBox("Communication Log")
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)
        
        # Clear log button
        btn_clear = QPushButton("Clear Log")
        btn_clear.clicked.connect(lambda: self.log_text.clear())
        log_layout.addWidget(btn_clear)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        widget.setLayout(layout)
        return widget
        
    def create_debug_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Debug controls
        debug_group = QGroupBox("CH9120 Debug Commands")
        debug_layout = QVBoxLayout()
        
        # Binary commands
        bin_layout = QHBoxLayout()
        
        bin_commands = [
            ("57AB0D", "Save Config"),
            ("57AB0E", "Restart"),
            ("57AB1001", "TCP Client"),
            ("57AB1000", "TCP Server"),
            ("57AB5E", "Exit Config"),
        ]
        
        for hex_cmd, label in bin_commands:
            btn = QPushButton(label)
            btn.clicked.connect(lambda checked, h=hex_cmd: self.send_binary(h))
            btn.setMaximumWidth(120)
            bin_layout.addWidget(btn)
        
        debug_layout.addLayout(bin_layout)
        
        # Custom binary input
        custom_layout = QHBoxLayout()
        self.bin_input = QLineEdit()
        self.bin_input.setPlaceholderText("Enter hex (e.g., 57AB10)")
        
        btn_send_bin = QPushButton("Send Binary")
        btn_send_bin.clicked.connect(self.send_custom_binary)
        
        custom_layout.addWidget(self.bin_input)
        custom_layout.addWidget(btn_send_bin)
        debug_layout.addLayout(custom_layout)
        
        debug_group.setLayout(debug_layout)
        layout.addWidget(debug_group)
        
        # Debug log
        debug_log = QGroupBox("Debug Output")
        debug_log_layout = QVBoxLayout()
        
        self.debug_text = QTextEdit()
        self.debug_text.setReadOnly(True)
        self.debug_text.setMaximumHeight(150)
        debug_log_layout.addWidget(self.debug_text)
        
        debug_log.setLayout(debug_log_layout)
        layout.addWidget(debug_log)
        
        widget.setLayout(layout)
        return widget
        
    def update_ports(self):
        """Update COM ports status"""
        available = [p.device for p in serial.tools.list_ports.comports()]
        
        self.port_list.clear()
        
        # COM4 - Node A
        com4_online = "COM4" in available
        com4_color = "#4CAF50" if com4_online else "#f44336"
        com4_icon = "🟢" if com4_online else "🔴"
        
        item_a = QListWidgetItem(f"{com4_icon} COM4 (Node A) - {'Online' if com4_online else 'Offline'}")
        item_a.setForeground(QColor(com4_color))
        
        # COM5 - Node B
        com5_online = "COM5" in available
        com5_color = "#4CAF50" if com5_online else "#f44336"
        com5_icon = "🟢" if com5_online else "🔴"
        
        item_b = QListWidgetItem(f"{com5_icon} COM5 (Node B) - {'Online' if com5_online else 'Offline'}")
        item_b.setForeground(QColor(com5_color))
        
        self.port_list.addItem(item_a)
        self.port_list.addItem(item_b)
        
        # Auto connect if available
        for port in ["COM4", "COM5"]:
            if port in available and port not in self.serial_ports:
                try:
                    self.serial_ports[port] = serial.Serial(port, 115200, timeout=0.01)
                    self.log(f"🔗 Connected: {port}")
                except Exception as e:
                    self.log(f"❌ Failed to connect {port}: {e}")
                    
        # Disconnect if not available
        for port in list(self.serial_ports.keys()):
            if port not in available:
                self.serial_ports[port].close()
                del self.serial_ports[port]
                self.log(f"🔌 Disconnected: {port}")
        
        # Update status
        connected = len(self.serial_ports)
        self.status_label.setText(f"Connected: {connected}/2 ports | {QTime.currentTime().toString('HH:mm:ss')}")
        
        # Read data from ports
        self.read_serial_data()
        
    def send_command(self, port):
        """Send text command to port"""
        cmd = self.cmd_input.text().strip()
        if not cmd:
            return
            
        if port in self.serial_ports:
            try:
                full_cmd = cmd + "\n"
                self.serial_ports[port].write(full_cmd.encode())
                self.log(f"📤 [{port}] Sent: {cmd}")
                self.cmd_input.clear()
            except Exception as e:
                self.log(f"❌ [{port}] Send failed: {e}")
        else:
            self.log(f"⚠️ [{port}] Not connected")
            
    def send_binary(self, hex_str):
        """Send binary command"""
        try:
            # Choose port (default COM4 for debug)
            port = "COM4" if "COM4" in self.serial_ports else list(self.serial_ports.keys())[0] if self.serial_ports else None
            
            if port:
                data = bytes.fromhex(hex_str)
                self.serial_ports[port].write(data)
                self.log(f"🔧 [{port}] Binary: {hex_str}")
                self.debug_text.append(f"[{QTime.currentTime().toString('HH:mm:ss')}] Sent: {hex_str}")
        except Exception as e:
            self.log(f"❌ Binary send failed: {e}")
            
    def send_custom_binary(self):
        """Send custom binary command"""
        hex_str = self.bin_input.text().strip().replace(" ", "").replace("\\x", "")
        if hex_str:
            self.send_binary(hex_str)
            self.bin_input.clear()
            
    def read_serial_data(self):
        """Read data from serial ports"""
        for port, ser in self.serial_ports.items():
            if ser.in_waiting:
                try:
                    data = ser.read(ser.in_waiting)
                    
                    # Try to decode as text
                    try:
                        text = data.decode('utf-8', errors='ignore').strip()
                        if text:
                            node = "A" if port == "COM4" else "B"
                            self.log(f"📥 Node {node}: {text}")
                            self.debug_text.append(f"[{QTime.currentTime().toString('HH:mm:ss')}] RX {port}: {text}")
                    except:
                        # Show hex if not text
                        hex_str = data.hex()[:50]
                        if len(data.hex()) > 50:
                            hex_str += "..."
                        self.log(f"📥 [{port}] Hex: {hex_str}")
                        self.debug_text.append(f"[{QTime.currentTime().toString('HH:mm:ss')}] RX {port} HEX: {hex_str}")
                        
                except Exception as e:
                    self.log(f"❌ Read error {port}: {e}")
                    
    def log(self, message):
        """Add message to log"""
        timestamp = QTime.currentTime().toString("HH:mm:ss")
        self.log_text.append(f"{timestamp} {message}")
        
    def closeEvent(self, event):
        """Cleanup on close"""
        for port, ser in self.serial_ports.items():
            ser.close()
        event.accept()

# Main execution
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Modern look
    
    window = QuickMonitor()
    window.show()
    
    sys.exit(app.exec_())