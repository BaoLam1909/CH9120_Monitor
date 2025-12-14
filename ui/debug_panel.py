# debug_panel.py
# CH9120 Monitor - Debug panel UI component
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTextEdit, QPushButton, QGroupBox, QComboBox,
    QSpinBox, QCheckBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor
from utils.colors import Colors
from utils.timestamp import get_time

class DebugPanel(QWidget):
    """Debug panel for monitoring and controlling serial communication"""
    
    data_received = pyqtSignal(str, str)  # port, data
    
    def __init__(self, serial_manager, config):
        super().__init__()
        self.serial_manager = serial_manager
        self.config = config
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        
        # Control panel
        control_group = QGroupBox("Control Panel")
        control_layout = QHBoxLayout()
        
        # Port selection
        control_layout.addWidget(QLabel("Port:"))
        self.port_combo = QComboBox()
        self.port_combo.addItems(["COM4", "COM5", "COM3", "COM1", "COM2"])
        control_layout.addWidget(self.port_combo)
        
        # Baud rate selection
        control_layout.addWidget(QLabel("Baud:"))
        self.baud_combo = QComboBox()
        self.baud_combo.addItems(["9600", "19200", "38400", "57600", "115200", "230400", "460800", "921600"])
        self.baud_combo.setCurrentText("115200")
        control_layout.addWidget(self.baud_combo)
        
        # Connect/Disconnect button
        self.connect_btn = QPushButton("Connect")
        self.connect_btn.clicked.connect(self.toggle_connection)
        control_layout.addWidget(self.connect_btn)
        
        # Clear button
        clear_btn = QPushButton("Clear Log")
        clear_btn.clicked.connect(self.clear_log)
        control_layout.addWidget(clear_btn)
        
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)
        
        # Log display
        log_group = QGroupBox("Debug Log")
        log_layout = QVBoxLayout()
        
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setFont(QFont("Consolas", 9))
        log_layout.addWidget(self.log_display)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        # Data input
        input_group = QGroupBox("Send Data")
        input_layout = QVBoxLayout()
        
        self.data_input = QTextEdit()
        self.data_input.setMaximumHeight(80)
        input_layout.addWidget(self.data_input)
        
        send_layout = QHBoxLayout()
        self.hex_checkbox = QCheckBox("Hex")
        send_layout.addWidget(self.hex_checkbox)
        
        send_layout.addStretch()
        
        self.send_btn = QPushButton("Send")
        self.send_btn.clicked.connect(self.send_data)
        send_layout.addWidget(self.send_btn)
        
        input_layout.addLayout(send_layout)
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        self.setLayout(layout)
        
        # Timer for updating port list
        self.update_ports()
        
    def toggle_connection(self):
        """Toggle connection to selected port"""
        port = self.port_combo.currentText()
        
        if self.connect_btn.text() == "Connect":
            if self.serial_manager.connect(port, int(self.baud_combo.currentText())):
                self.connect_btn.setText("Disconnect")
                self.log_message(f"Connected to {port}", Colors.ONLINE)
        else:
            if self.serial_manager.disconnect(port):
                self.connect_btn.setText("Connect")
                self.log_message(f"Disconnected from {port}", Colors.OFFLINE)
    
    def send_data(self):
        """Send data from input box"""
        port = self.port_combo.currentText()
        data = self.data_input.toPlainText()
        
        if data and port in self.serial_manager.connections:
            if self.hex_checkbox.isChecked():
                # Convert hex string to bytes
                try:
                    data_bytes = bytes.fromhex(data.replace(' ', ''))
                    self.serial_manager.send_data(port, data_bytes)
                    self.log_message(f"Sent to {port}: {data_bytes.hex()}", Colors.TX)
                except ValueError:
                    self.log_message(f"Invalid hex data", Colors.ERROR)
            else:
                self.serial_manager.send_data(port, data + '\n')
                self.log_message(f"Sent to {port}: {data}", Colors.TX)
            
            self.data_input.clear()
    
    def log_message(self, message, color=None):
        """Add a message to the log display"""
        timestamp = get_time()
        if color:
            message = f'<span style="color:{color}">[{timestamp}] {message}</span>'
        else:
            message = f'[{timestamp}] {message}'
        
        self.log_display.append(message)
        self.log_display.verticalScrollBar().setValue(
            self.log_display.verticalScrollBar().maximum()
        )
    
    def clear_log(self):
        """Clear the log display"""
        self.log_display.clear()
    
    def update_ports(self):
        """Update available ports list"""
        ports = self.serial_manager.discover_ports()
        current_text = self.port_combo.currentText()
        
        self.port_combo.clear()
        for port_info in ports:
            self.port_combo.addItem(port_info['device'])
        
        # Try to restore previous selection
        index = self.port_combo.findText(current_text)
        if index >= 0:
            self.port_combo.setCurrentIndex(index)
    
    def update_data(self):
        """Update received data display"""
        for port in self.serial_manager.connections.keys():
            data = self.serial_manager.get_received_data(port)
            if data:
                self.log_message(f"Received from {port}: {data['data']}", Colors.RX)
                self.data_received.emit(port, data['data'])