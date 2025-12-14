# main_window.py
# CH9120 Monitor - Main application window
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QStatusBar, QAction, QMenu, QMessageBox,
    QLabel, QListWidget, QPushButton, QTextEdit, QGroupBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QFont
import sys
import os
import time

from .debug_panel import DebugPanel
from .ui import DuplexMonitor
from core.config import config
from core.serial_manager import SerialManager
from utils.timestamp import get_time

class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.config = config
        self.serial_manager = SerialManager(config)
        self.initUI()
        self.setup_menu()
        
    def initUI(self):
        self.setWindowTitle("CH9120 Monitor - Optical Full-Duplex Debug Tool")
        self.resize(1000, 700)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        
        # Title
        title = QLabel("🚀 CH9120 Optical Full-Duplex Monitor")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("padding: 10px;")
        main_layout.addWidget(title)
        
        # Tab widget
        self.tabs = QTabWidget()
        
        # Tab 1: Duplex Monitor
        self.duplex_monitor = DuplexMonitor(self.serial_manager)
        self.tabs.addTab(self.duplex_monitor, "🔌 Duplex Monitor")
        
        # Tab 2: Debug Panel
        self.debug_panel = DebugPanel(self.serial_manager, self.config)
        self.tabs.addTab(self.debug_panel, "🐛 Debug Panel")
        
        # Tab 3: Experiments
        self.experiments_panel = self.create_experiments_panel()
        self.tabs.addTab(self.experiments_panel, "🧪 Experiments")
        
        # Tab 4: Configuration
        self.config_panel = self.create_config_panel()
        self.tabs.addTab(self.config_panel, "⚙️ Configuration")
        
        main_layout.addWidget(self.tabs)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        central_widget.setLayout(main_layout)
        
        # Timer for updates
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_status)
        self.update_timer.start(1000)
    
    def create_experiments_panel(self):
        """Create experiments panel"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("🧪 THÍ NGHIỆM TRUYỀN DẪN QUANG")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2196F3;")
        layout.addWidget(title)
        
        # Danh sách thí nghiệm
        group_list = QGroupBox("Chọn thí nghiệm")
        list_layout = QVBoxLayout()
        
        self.exp_list_widget = QListWidget()
        experiments = [
            "1. Truyền dữ liệu cơ bản (Basic Communication)",
            "2. Đo độ trễ (Latency Measurement)",
            "3. Đo tỉ lệ mất gói (Packet Loss)",
            "4. Phân tích ngân sách liên kết (Link Budget)",
            "5. So sánh Fiber vs Copper"
        ]
        self.exp_list_widget.addItems(experiments)
        self.exp_list_widget.setCurrentRow(0)
        
        list_layout.addWidget(self.exp_list_widget)
        group_list.setLayout(list_layout)
        layout.addWidget(group_list)
        
        # Nút chạy
        btn_layout = QHBoxLayout()
        self.btn_run_exp = QPushButton("▶ Chạy thí nghiệm")
        self.btn_run_exp.clicked.connect(self.run_experiment)
        
        self.btn_export = QPushButton("📊 Xuất kết quả")
        self.btn_export.clicked.connect(self.export_experiment_results)
        
        btn_layout.addWidget(self.btn_run_exp)
        btn_layout.addWidget(self.btn_export)
        layout.addLayout(btn_layout)
        
        # Hiển thị kết quả
        group_result = QGroupBox("Kết quả")
        result_layout = QVBoxLayout()
        
        self.exp_results_text = QTextEdit()
        self.exp_results_text.setReadOnly(True)
        self.exp_results_text.setMinimumHeight(200)
        
        result_layout.addWidget(self.exp_results_text)
        group_result.setLayout(result_layout)
        layout.addWidget(group_result)
        
        widget.setLayout(layout)
        return widget
    
    def run_experiment(self):
        """Run selected experiment"""
        try:
            from core.experiments import OpticalExperiments
            
            # Lấy thí nghiệm được chọn
            index = self.exp_list_widget.currentRow()
            
            self.exp_results_text.clear()
            self.exp_results_text.append("⏳ Đang chạy thí nghiệm...")
            
            # Tạo experiments instance
            experiments = OpticalExperiments(self.serial_manager)
            
            # Chạy thí nghiệm tương ứng
            if index == 0:
                result = experiments.experiment_1_basic_communication()
            elif index == 1:
                result = experiments.experiment_2_latency_measurement()
            elif index == 2:
                result = experiments.experiment_3_packet_loss()
            elif index == 3:
                result = experiments.experiment_4_link_budget_analysis()
            elif index == 4:
                result = experiments.experiment_5_compare_media()
            else:
                result = {"status": "error", "message": "Invalid selection"}
            
            # Hiển thị kết quả
            self.display_experiment_result(result)
            
        except Exception as e:
            self.exp_results_text.clear()
            self.exp_results_text.append(f"❌ Lỗi: {str(e)}")
            import traceback
            self.exp_results_text.append("\nTraceback:")
            self.exp_results_text.append(traceback.format_exc())
    
    def display_experiment_result(self, result):
        """Display experiment result"""
        self.exp_results_text.clear()
        self.exp_results_text.append("="*70)
        self.exp_results_text.append("✅ KẾT QUẢ THÍ NGHIỆM")
        self.exp_results_text.append("="*70)
        self.exp_results_text.append("")
        
        if isinstance(result, dict):
            self._format_dict_display(result, 0)
        else:
            self.exp_results_text.append(str(result))
        
        self.exp_results_text.append("")
        self.exp_results_text.append("="*70)
        
        # Cập nhật status bar
        self.status_bar.showMessage(f"Thí nghiệm hoàn thành - {time.strftime('%H:%M:%S')}")
    
    def _format_dict_display(self, data, indent=0):
        """Recursively format dictionary for display"""
        indent_str = "  " * indent
        
        for key, value in data.items():
            if isinstance(value, dict):
                self.exp_results_text.append(f"{indent_str}📌 {key}:")
                self._format_dict_display(value, indent + 1)
            elif isinstance(value, list):
                self.exp_results_text.append(f"{indent_str}📋 {key}:")
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        self.exp_results_text.append(f"{indent_str}  [{i}]:")
                        self._format_dict_display(item, indent + 2)
                    else:
                        self.exp_results_text.append(f"{indent_str}  [{i}] {item}")
            else:
                self.exp_results_text.append(f"{indent_str}{key}: {value}")
    
    def export_experiment_results(self):
        """Export experiment results to file"""
        from utils.file_handler import FileHandler
        from utils.timestamp import get_timestamp_for_filename
        
        content = self.exp_results_text.toPlainText()
        if content.strip() and "KẾT QUẢ THÍ NGHIỆM" in content:
            filename = f"ket_qua_thi_nghiem_{get_timestamp_for_filename()}.txt"
            handler = FileHandler()
            success = handler.export_text(content, filename, format="txt")
            
            if success:
                QMessageBox.information(self, "Thành công", 
                                       f"Đã xuất kết quả ra file:\n{filename}")
            else:
                QMessageBox.warning(self, "Lỗi", "Không thể xuất file!")
        else:
            QMessageBox.warning(self, "Cảnh báo", "⚠️ Chưa có kết quả để xuất")
        
    def create_config_panel(self):
        """Create configuration panel"""
        from PyQt5.QtWidgets import QFormLayout, QLineEdit, QSpinBox, QComboBox
        
        widget = QWidget()
        layout = QFormLayout()
        
        # Serial settings
        self.baud_input = QComboBox()
        self.baud_input.addItems(["9600", "19200", "38400", "57600", "115200", "230400", "460800", "921600"])
        self.baud_input.setCurrentText(str(self.config.get("serial.baudrate", 115200)))
        layout.addRow("Baud Rate:", self.baud_input)
        
        self.timeout_input = QSpinBox()
        self.timeout_input.setRange(1, 10000)
        self.timeout_input.setValue(int(self.config.get("serial.timeout", 0.1) * 1000))
        self.timeout_input.setSuffix(" ms")
        layout.addRow("Timeout:", self.timeout_input)
        
        # Monitor settings
        self.refresh_input = QSpinBox()
        self.refresh_input.setRange(10, 5000)
        self.refresh_input.setValue(self.config.get("monitor.refresh_interval", 150))
        self.refresh_input.setSuffix(" ms")
        layout.addRow("Refresh Interval:", self.refresh_input)
        
        self.auto_connect_check = QComboBox()
        self.auto_connect_check.addItems(["Yes", "No"])
        self.auto_connect_check.setCurrentText("Yes" if self.config.get("monitor.auto_connect", True) else "No")
        layout.addRow("Auto Connect:", self.auto_connect_check)
        
        # Port settings
        self.port_a_input = QLineEdit(self.config.get("ports.node_a", "COM4"))
        layout.addRow("Node A Port:", self.port_a_input)
        
        self.port_b_input = QLineEdit(self.config.get("ports.node_b", "COM5"))
        layout.addRow("Node B Port:", self.port_b_input)
        
        # Buttons
        from PyQt5.QtWidgets import QPushButton
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_config)
        button_layout.addWidget(save_btn)
        
        reset_btn = QPushButton("Reset to Default")
        reset_btn.clicked.connect(self.reset_config)
        button_layout.addWidget(reset_btn)
        
        button_layout.addStretch()
        layout.addRow("", button_layout)
        
        widget.setLayout(layout)
        return widget
    
    def save_config(self):
        """Save configuration from UI"""
        self.config.set("serial.baudrate", int(self.baud_input.currentText()))
        self.config.set("serial.timeout", self.timeout_input.value() / 1000.0)
        self.config.set("monitor.refresh_interval", self.refresh_input.value())
        self.config.set("monitor.auto_connect", self.auto_connect_check.currentText() == "Yes")
        self.config.set("ports.node_a", self.port_a_input.text())
        self.config.set("ports.node_b", self.port_b_input.text())
        
        QMessageBox.information(self, "Success", "Configuration saved successfully!")
    
    def reset_config(self):
        """Reset configuration to defaults"""
        reply = QMessageBox.question(
            self, "Reset Configuration",
            "Are you sure you want to reset all settings to defaults?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.config.config = self.config.DEFAULT_CONFIG.copy()
            self.config.save_config()
            QMessageBox.information(self, "Success", "Configuration reset to defaults!")
    
    def setup_menu(self):
        """Setup menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        export_action = QAction("Export Log...", self)
        export_action.triggered.connect(self.export_log)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View menu
        view_menu = menubar.addMenu("View")
        
        refresh_action = QAction("Refresh Ports", self)
        refresh_action.triggered.connect(self.refresh_ports)
        view_menu.addAction(refresh_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def export_log(self):
        """Export log to file"""
        # This would be implemented to export logs
        QMessageBox.information(self, "Info", "Export feature coming soon!")
    
    def refresh_ports(self):
        """Refresh available ports"""
        self.debug_panel.update_ports()
        self.status_bar.showMessage("Port list refreshed")
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self, "About CH9120 Monitor",
            "CH9120 Optical Full-Duplex Monitor\n\n"
            "Version 1.0.0\n"
            "A tool for monitoring and debugging optical communication\n"
            "using CH9120 modules.\n\n"
            "Developed for optical communication research."
        )
    
    def update_status(self):
        """Update status bar"""
        connected_ports = list(self.serial_manager.connections.keys())
        if connected_ports:
            status = f"Connected: {', '.join(connected_ports)} | {get_time()}"
        else:
            status = f"Not connected | {get_time()}"
        self.status_bar.showMessage(status)
    
    def closeEvent(self, event):
        """Handle window close event"""
        self.serial_manager.close_all()
        event.accept()