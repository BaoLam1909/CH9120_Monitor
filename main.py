# main.py - Phiên bản test
import sys
import os

# Thêm đường dẫn
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ui'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'core'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'utils'))

from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QPushButton, QTextEdit
from PyQt5.QtCore import QTimer
import serial.tools.list_ports

class TestApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("CH9120 Monitor - Test Version")
        self.setGeometry(100, 100, 800, 600)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        
        # Layout
        layout = QVBoxLayout()
        central.setLayout(layout)
        
        # Title
        title = QLabel("🚀 CH9120 Monitor - Test Successful!")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: green;")
        layout.addWidget(title)
        
        # Status
        self.status_label = QLabel("Checking components...")
        layout.addWidget(self.status_label)
        
        # COM Ports display
        self.com_text = QTextEdit()
        self.com_text.setReadOnly(True)
        layout.addWidget(self.com_text)
        
        # Buttons
        btn_layout = QVBoxLayout()
        
        btn_check = QPushButton("✅ Check COM Ports")
        btn_check.clicked.connect(self.check_ports)
        
        btn_test_ui = QPushButton("🎨 Test UI Components")
        btn_test_ui.clicked.connect(self.test_ui)
        
        btn_test_core = QPushButton("⚙️ Test Core Modules")
        btn_test_core.clicked.connect(self.test_core)
        
        btn_layout.addWidget(btn_check)
        btn_layout.addWidget(btn_test_ui)
        btn_layout.addWidget(btn_test_core)
        
        layout.addLayout(btn_layout)
        
        # Timer để auto-check
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_ports)
        self.timer.start(2000)  # 2 giây
        
        # Initial check
        self.check_components()
        
    def check_components(self):
        """Kiểm tra các component"""
        status = []
        
        # Check PyQt5
        try:
            from PyQt5.QtCore import Qt
            status.append("✓ PyQt5: OK")
        except:
            status.append("✗ PyQt5: FAILED")
        
        # Check pyserial
        try:
            import serial
            status.append("✓ pyserial: OK")
        except:
            status.append("✗ pyserial: FAILED")
        
        # Check our modules
        try:
            from core.config import Config
            status.append("✓ core.config: OK")
        except Exception as e:
            status.append(f"✗ core.config: {str(e)}")
        
        try:
            from utils.timestamp import get_time
            status.append("✓ utils.timestamp: OK")
        except Exception as e:
            status.append(f"✗ utils.timestamp: {str(e)}")
        
        self.status_label.setText("\n".join(status))
        
    def check_ports(self):
        """Kiểm tra COM ports"""
        try:
            ports = serial.tools.list_ports.comports()
            
            text = "📡 COM Ports Available:\n" + "="*50 + "\n"
            
            if not ports:
                text += "❌ No COM ports found!\n"
                text += "Connect your RP2350 boards to see them here.\n"
            else:
                for i, port in enumerate(ports, 1):
                    text += f"{i}. {port.device}\n"
                    text += f"   Description: {port.description}\n"
                    text += f"   Hardware ID: {port.hwid[:50]}...\n"
                    text += "-"*50 + "\n"
            
            self.com_text.setText(text)
            
        except Exception as e:
            self.com_text.setText(f"❌ Error checking COM ports:\n{str(e)}")
    
    def test_ui(self):
        """Test UI components"""
        from PyQt5.QtWidgets import QMessageBox
        
        QMessageBox.information(self, "UI Test", 
            "UI components are working!\n\n"
            "PyQt5 is properly installed and running.")
    
    def test_core(self):
        """Test core modules"""
        try:
            # Test timestamp
            from utils.timestamp import get_time
            time_str = get_time()
            
            # Test file handler
            from utils.file_handler import FileHandler
            import tempfile
            
            # Test tạo file
            test_file = tempfile.mktemp(suffix=".txt")
            success, result = FileHandler.export_text("Test content", test_file)
            
            from PyQt5.QtWidgets import QMessageBox
            
            if success:
                QMessageBox.information(self, "Core Test", 
                    f"✅ All core modules working!\n\n"
                    f"• Timestamp: {time_str}\n"
                    f"• File handler: Created {test_file}")
            else:
                QMessageBox.warning(self, "Core Test", 
                    f"⚠️ Partial success\n\n"
                    f"• Timestamp: {time_str}\n"
                    f"• File handler error: {result}")
                    
        except Exception as e:
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Core Test Failed", 
                f"❌ Error testing core modules:\n\n{str(e)}")

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("CH9120 Monitor")
    
    window = TestApp()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    print("="*60)
    print("🚀 CH9120 Monitor - Test Application")
    print("="*60)
    main()