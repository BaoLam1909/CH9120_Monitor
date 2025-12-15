# ui/ui.py
# UI components for CH9120 Monitor
import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QTextEdit
)
from PyQt5.QtCore import QTimer, QTime
from PyQt5.QtGui import QFont, QColor
import serial
import serial.tools.list_ports


class DuplexMonitor(QWidget):
    def __init__(self, serial_manager=None):
        super().__init__()

        self.serial_manager = serial_manager
        self.last_ports = set()

        self.initUI()
        self.timer = QTimer()
        self.timer.timeout.connect(self.loop)
        self.timer.start(500)  # FIXED: Increased from 150ms to 500ms to reduce blocking

    def initUI(self):
        self.setWindowTitle("Optical Full-Duplex Debug Monitor")
        self.resize(750, 650)

        layout = QVBoxLayout()

        title = QLabel("🔌 Monitor truyền dẫn quang (Song công)")
        f = QFont()
        f.setPointSize(14)
        f.setBold(True)
        title.setFont(f)
        layout.addWidget(title)

        self.port_list = QListWidget()
        layout.addWidget(self.port_list)

        log_title = QLabel("📡 Log:")
        layout.addWidget(log_title)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        self.setLayout(layout)

    def loop(self):
        ports = {p.device for p in serial.tools.list_ports.comports()}

        if ports != self.last_ports:
            self.refresh_ports(ports)
            self.connectPorts(ports)
            self.last_ports = ports

        self.read_all_ports()

    def refresh_ports(self, ports):
        self.port_list.clear()
        for name, label in [("COM4", "Node A"), ("COM5", "Node B")]:
            online = name in ports
            icon = "[ON]" if online else "[OFF]"
            color = QColor("#4CAF50") if online else QColor("#f44336")

            txt = f"{icon} {name} ({label}) - {'Online' if online else 'Offline'}"
            item = QListWidgetItem(txt)
            f = QFont()
            f.setBold(True)
            f.setPointSize(11)
            item.setFont(f)
            item.setForeground(color)
            self.port_list.addItem(item)

    def connectPorts(self, ports):
        if not self.serial_manager:
            return
        
        for port in ["COM4", "COM5"]:
            if port in ports:
                if port not in self.serial_manager.connections:
                    try:
                        self.serial_manager.connect(port, 115200, timeout=1.0)  # FIXED: Match serial_manager timeout
                        self.log.append(f"{self.stamp()} [OK] {port} mo thanh cong")
                    except Exception as e:
                        self.log.append(f"{self.stamp()} [ERROR] Khong the mo {port}: {e}")
            else:
                if port in self.serial_manager.connections:
                    self.serial_manager.disconnect(port)
                    self.log.append(f"{self.stamp()} [WARN] {port} mat ket noi")

    def read_all_ports(self):
        """
        FIXED: Use non-blocking Queue reads instead of direct serial receive
        This prevents blocking the UI timer when no data is available
        """
        if not self.serial_manager:
            return
        
        for port in ["COM4", "COM5"]:
            if port not in self.serial_manager.connections:
                continue
            
            try:
                # Non-blocking queue read - get all available data
                max_items = 10  # Limit to prevent flooding UI
                items_read = 0
                
                while items_read < max_items:
                    # Use get_received_data for Queue-based non-blocking reads
                    msg = self.serial_manager.get_received_data(port)
                    if not msg:
                        break
                    
                    data = msg.get('data', '')
                    if data:
                        node = "Node A" if port == "COM4" else "Node B"
                        self.log.append(f"{self.stamp()} [RX] {node}: {data}")
                        items_read += 1
                
            except Exception as e:
                self.log.append(f"{self.stamp()} [ERROR] {port}: {e}")

    def stamp(self):
        return QTime.currentTime().toString("HH:mm:ss")


def main():
    app = QApplication(sys.argv)
    window = DuplexMonitor()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()