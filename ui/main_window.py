# main_window.py - FIXED: Chạy experiments trong background thread
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QStatusBar, QAction, QMenu, QMessageBox,
    QLabel, QListWidget, QPushButton, QTextEdit, QGroupBox,
    QProgressBar, QFormLayout, QLineEdit, QSpinBox, QComboBox
)
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt5.QtGui import QIcon, QFont
import sys
import os
import time
import threading

from .debug_panel import DebugPanel
from .ui import DuplexMonitor
from core.config import config
from core.serial_manager import SerialManager
from utils.timestamp import get_time

# ========================================
# WORKER THREAD ĐỂ CHẠY EXPERIMENTS
# ========================================
class ExperimentWorker(QThread):
    """Worker thread để chạy experiment - KHÔNG BLOCK UI!"""
    
    # Signals
    progress_update = pyqtSignal(str)  # Cập nhật log
    experiment_finished = pyqtSignal(dict)  # Kết quả experiment
    error_occurred = pyqtSignal(str)  # Lỗi
    
    def __init__(self, experiments, experiment_number):
        super().__init__()
        self.experiments = experiments
        self.experiment_number = experiment_number
        self.is_running = True
    
    def run(self):
        """Chạy experiment trong background thread"""
        try:
            self.progress_update.emit(f"[INFO] Bắt đầu thí nghiệm {self.experiment_number}...")
            
            # Chạy experiment tương ứng
            if self.experiment_number == 1:
                result = self.experiments.experiment_1_basic_communication()
            elif self.experiment_number == 2:
                result = self.experiments.experiment_2_latency_measurement()
            elif self.experiment_number == 3:
                result = self.experiments.experiment_3_packet_loss()
            elif self.experiment_number == 4:
                result = self.experiments.experiment_4_link_budget_analysis()
            elif self.experiment_number == 5:
                result = self.experiments.experiment_5_compare_media()
            elif self.experiment_number == 6:
                result = {"status": "not_implemented", "message": "Experiment 6 not yet implemented"}
            else:
                result = {"status": "error", "message": "Invalid experiment number"}
            
            # Emit kết quả
            self.experiment_finished.emit(result)
            
        except Exception as e:
            self.error_occurred.emit(str(e))
            import traceback
            self.progress_update.emit(f"[ERROR] {traceback.format_exc()}")
    
    def stop(self):
        """Dừng experiment"""
        self.is_running = False


class MainWindow(QMainWindow):
    """Main application window - FIXED: Không block UI"""
    
    def __init__(self):
        super().__init__()
        self.config = config
        self.serial_manager = SerialManager(config)
        self.experiment_worker = None  # Worker thread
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
        title = QLabel("CH9120 Optical Full-Duplex Monitor")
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
        self.tabs.addTab(self.duplex_monitor, "Monitor")
        
        # Tab 2: Debug Panel
        self.debug_panel = DebugPanel(self.serial_manager, self.config)
        self.tabs.addTab(self.debug_panel, "Debug")
        
        # Tab 3: Experiments - FIXED VERSION
        self.experiments_panel = self.create_experiments_panel()
        self.tabs.addTab(self.experiments_panel, "Experiments")
        
        # Tab 4: Configuration
        self.config_panel = self.create_config_panel()
        self.tabs.addTab(self.config_panel, "Config")
        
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
        """Create experiments panel - FIXED với progress bar"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("OPTICAL COMMUNICATION EXPERIMENTS")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2196F3;")
        layout.addWidget(title)
        
        # List of experiments
        group_list = QGroupBox("Select experiment")
        list_layout = QVBoxLayout()
        
        self.exp_list_widget = QListWidget()
        experiments = [
            "1. Basic Communication",
            "2. Latency Measurement (10 PING)",
            "3. Packet Loss Test (30 packets)",
            "4. Link Budget Analysis",
            "5. Fiber vs Copper Comparison",
            "6. Advanced Testing"
        ]
        self.exp_list_widget.addItems(experiments)
        self.exp_list_widget.setCurrentRow(0)
        
        list_layout.addWidget(self.exp_list_widget)
        group_list.setLayout(list_layout)
        layout.addWidget(group_list)
        
        # Progress bar
        self.exp_progress = QProgressBar()
        self.exp_progress.setVisible(False)
        layout.addWidget(self.exp_progress)
        
        # Control buttons
        btn_layout = QHBoxLayout()
        
        self.btn_run_exp = QPushButton("RUN EXPERIMENT")
        self.btn_run_exp.clicked.connect(self.run_experiment)
        
        self.btn_stop_exp = QPushButton("STOP")
        self.btn_stop_exp.clicked.connect(self.stop_experiment)
        self.btn_stop_exp.setEnabled(False)
        
        self.btn_export = QPushButton("EXPORT RESULTS")
        self.btn_export.clicked.connect(self.export_experiment_results)
        
        btn_layout.addWidget(self.btn_run_exp)
        btn_layout.addWidget(self.btn_stop_exp)
        btn_layout.addWidget(self.btn_export)
        layout.addLayout(btn_layout)
        
        # Results display
        group_result = QGroupBox("Results")
        result_layout = QVBoxLayout()
        
        self.exp_results_text = QTextEdit()
        self.exp_results_text.setReadOnly(True)
        self.exp_results_text.setMinimumHeight(200)
        self.exp_results_text.setFont(QFont("Consolas", 9))
        
        result_layout.addWidget(self.exp_results_text)
        group_result.setLayout(result_layout)
        layout.addWidget(group_result)
        
        widget.setLayout(layout)
        return widget
    
    def run_experiment(self):
        """Run selected experiment - TRONG BACKGROUND THREAD"""
        try:
            # Check if experiment is already running
            if self.experiment_worker and self.experiment_worker.isRunning():
                QMessageBox.warning(self, "Warning", 
                    "Experiment is already running! Please wait or click Stop.")
                return
            
            # Get selected experiment
            index = self.exp_list_widget.currentRow()
            
            # Clear results
            self.exp_results_text.clear()
            self.exp_results_text.append("[INFO] Starting experiment...")
            
            # Import experiments (lazy import)
            from core.experiments import OpticalExperiments
            
            # Create experiments instance WITH LOG CALLBACK
            experiments = OpticalExperiments(
                self.serial_manager,
                log_callback=self.on_experiment_progress  # ← CALLBACK!
            )
            
            # Create worker thread
            self.experiment_worker = ExperimentWorker(experiments, index + 1)
            
            # Connect signals
            self.experiment_worker.progress_update.connect(self.on_experiment_progress)
            self.experiment_worker.experiment_finished.connect(self.on_experiment_finished)
            self.experiment_worker.error_occurred.connect(self.on_experiment_error)
            
            # Update UI
            self.btn_run_exp.setEnabled(False)
            self.btn_stop_exp.setEnabled(True)
            self.exp_progress.setVisible(True)
            self.exp_progress.setRange(0, 0)  # Indeterminate progress
            
            # Start worker thread
            self.experiment_worker.start()
            
            self.status_bar.showMessage(f"Running experiment {index + 1}...")
            
        except Exception as e:
            self.exp_results_text.clear()
            self.exp_results_text.append(f"[ERROR] Failed to start: {str(e)}")
            import traceback
            self.exp_results_text.append("\nTraceback:")
            self.exp_results_text.append(traceback.format_exc())
            
            # Reset UI
            self.btn_run_exp.setEnabled(True)
            self.btn_stop_exp.setEnabled(False)
            self.exp_progress.setVisible(False)
    
    def stop_experiment(self):
        """Stop running experiment"""
        if self.experiment_worker and self.experiment_worker.isRunning():
            reply = QMessageBox.question(
                self, "Confirm",
                "Stop the experiment?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.exp_results_text.append("\n[WARN] Stopping experiment...")
                self.experiment_worker.stop()
                self.experiment_worker.wait(2000)
                
                # Reset UI
                self.btn_run_exp.setEnabled(True)
                self.btn_stop_exp.setEnabled(False)
                self.exp_progress.setVisible(False)
                self.status_bar.showMessage("Experiment stopped")
    
    def on_experiment_progress(self, message):
        """Callback when experiment sends progress update"""
        self.exp_results_text.append(message)
        # Auto scroll to bottom
        scrollbar = self.exp_results_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def on_experiment_finished(self, result):
        """Callback when experiment completes"""
        # Display result
        self.display_experiment_result(result)
        
        # Reset UI
        self.btn_run_exp.setEnabled(True)
        self.btn_stop_exp.setEnabled(False)
        self.exp_progress.setVisible(False)
        self.status_bar.showMessage(f"Experiment completed - {time.strftime('%H:%M:%S')}")
        
        # Cleanup worker
        self.experiment_worker = None
    
    def on_experiment_error(self, error_msg):
        """Callback when error occurs"""
        self.exp_results_text.append(f"\n[ERROR] {error_msg}")
        
        # Reset UI
        self.btn_run_exp.setEnabled(True)
        self.btn_stop_exp.setEnabled(False)
        self.exp_progress.setVisible(False)
        self.status_bar.showMessage("Experiment error!")
        
        # Cleanup
        self.experiment_worker = None
    
    def display_experiment_result(self, result):
        """Display experiment result"""
        self.exp_results_text.append("\n" + "="*70)
        self.exp_results_text.append("EXPERIMENT RESULTS")
        self.exp_results_text.append("="*70 + "\n")
        
        if isinstance(result, dict):
            self._format_dict_display(result, 0)
        else:
            self.exp_results_text.append(str(result))
        
        self.exp_results_text.append("\n" + "="*70)
        
        # Auto scroll to bottom
        scrollbar = self.exp_results_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def _format_dict_display(self, data, indent=0):
        """Recursively format dictionary for display"""
        indent_str = "  " * indent
        
        for key, value in data.items():
            if isinstance(value, dict):
                self.exp_results_text.append(f"{indent_str}[{key}]:")
                self._format_dict_display(value, indent + 1)
            elif isinstance(value, list):
                self.exp_results_text.append(f"{indent_str}{key}:")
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
        if content.strip() and "EXPERIMENT RESULTS" in content:
            filename = f"experiment_results_{get_timestamp_for_filename()}.txt"
            handler = FileHandler()
            success = handler.export_text(content, filename, format="txt")
            
            if success:
                QMessageBox.information(self, "Success", 
                    f"Results exported to:\n{filename}")
            else:
                QMessageBox.warning(self, "Error", "Failed to export file!")
        else:
            QMessageBox.warning(self, "Warning", "No results to export")
        
    def create_config_panel(self):
        """Create configuration panel"""
        widget = QWidget()
        layout = QFormLayout()
        
        # Serial settings
        self.baud_input = QComboBox()
        self.baud_input.addItems(["9600", "19200", "38400", "57600", "115200", "230400"])
        self.baud_input.setCurrentText(str(self.config.get("serial.baudrate", 115200)))
        layout.addRow("Baud Rate:", self.baud_input)
        
        self.timeout_input = QSpinBox()
        self.timeout_input.setRange(100, 5000)
        self.timeout_input.setValue(int(self.config.get("serial.timeout", 1.0) * 1000))
        self.timeout_input.setSuffix(" ms")
        layout.addRow("Timeout:", self.timeout_input)
        
        # Monitor settings
        self.refresh_input = QSpinBox()
        self.refresh_input.setRange(100, 5000)
        self.refresh_input.setValue(self.config.get("monitor.refresh_interval", 500))
        self.refresh_input.setSuffix(" ms")
        layout.addRow("Refresh Interval:", self.refresh_input)
        
        # Port settings
        self.port_a_input = QLineEdit(self.config.get("ports.node_a", "COM4"))
        layout.addRow("Node A Port:", self.port_a_input)
        
        self.port_b_input = QLineEdit(self.config.get("ports.node_b", "COM5"))
        layout.addRow("Node B Port:", self.port_b_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("SAVE")
        save_btn.clicked.connect(self.save_config)
        button_layout.addWidget(save_btn)
        
        reset_btn = QPushButton("RESET")
        reset_btn.clicked.connect(self.reset_config)
        button_layout.addWidget(reset_btn)
        
        button_layout.addStretch()
        layout.addRow("", button_layout)
        
        widget.setLayout(layout)
        return widget
    
    def save_config(self):
        """Save configuration"""
        self.config.set("serial.baudrate", int(self.baud_input.currentText()))
        self.config.set("serial.timeout", self.timeout_input.value() / 1000.0)
        self.config.set("monitor.refresh_interval", self.refresh_input.value())
        self.config.set("ports.node_a", self.port_a_input.text())
        self.config.set("ports.node_b", self.port_b_input.text())
        
        QMessageBox.information(self, "Success", "Configuration saved!")
    
    def reset_config(self):
        """Reset configuration to defaults"""
        reply = QMessageBox.question(
            self, "Reset Configuration",
            "Reset all settings to defaults?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.config.config = self.config.DEFAULT_CONFIG.copy()
            self.config.save_config()
            QMessageBox.information(self, "Success", "Configuration reset!")
    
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
            "Monitoring tool for optical communication\n"
            "using CH9120 modules.\n\n"
            "2024 Optical Communication Research"
        )
    
    def update_status(self):
        """Update status bar"""
        with self.serial_manager.connections_lock:
            connected_ports = list(self.serial_manager.connections.keys())
        
        if connected_ports:
            status = f"Connected: {', '.join(connected_ports)} | {get_time()}"
        else:
            status = f"Not connected | {get_time()}"
        
        # Only update if no experiment is running
        if not (self.experiment_worker and self.experiment_worker.isRunning()):
            self.status_bar.showMessage(status)
    
    def closeEvent(self, event):
        """Handle window close event"""
        # Stop experiment if running
        if self.experiment_worker and self.experiment_worker.isRunning():
            reply = QMessageBox.question(
                self, "Confirm Exit",
                "Experiment is running. Exit anyway?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.No:
                event.ignore()
                return
            
            # Force stop worker
            self.experiment_worker.stop()
            self.experiment_worker.wait(1000)
        
        # Close serial connections
        self.serial_manager.close_all()
        event.accept()