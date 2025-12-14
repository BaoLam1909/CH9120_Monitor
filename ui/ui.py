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
        self.timer.start(150)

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
            icon = "🟢" if online else "🔴"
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
                        self.serial_manager.connect(port, 115200, timeout=0.01)
                        self.log.append(f"{self.stamp()} 🔶 {port} mở thành công")
                    except Exception as e:
                        self.log.append(f"{self.stamp()} ❌ Không thể mở {port}: {e}")
            else:
                if port in self.serial_manager.connections:
                    self.serial_manager.disconnect(port)
                    self.log.append(f"{self.stamp()} 🔺 {port} mất kết nối")

    def read_all_ports(self):
        if not self.serial_manager:
            return
        
        for port in ["COM4", "COM5"]:
            if port in self.serial_manager.connections:
                try:
                    data = self.serial_manager.receive_data(port)
                    if data:
                        node = "Node A" if port == "COM4" else "Node B"
                        self.log.append(f"{self.stamp()} 📥 {node} nhận: {data}")
                except Exception as e:
                    pass

    def stamp(self):
        return QTime.currentTime().toString("HH:mm:ss")


def main():
    app = QApplication(sys.argv)
    window = DuplexMonitor()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()