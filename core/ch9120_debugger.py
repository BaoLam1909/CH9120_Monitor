# ch9120_debugger.py
# CH9120 Monitor - Main entry point
import sys
from PyQt5.QtWidgets import QApplication
from ui.main_window import MainWindow
from ui.styles import get_stylesheet
from core.config import config

def main():
    app = QApplication(sys.argv)
    
    # Apply stylesheet
    theme = config.get("ui.theme", "dark")
    app.setStyleSheet(get_stylesheet(theme))
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()