# styles.py
# CH9120 Monitor - UI Stylesheets

STYLESHEET = """
QMainWindow {
    background-color: #2E2E2E;
}

QWidget {
    color: #FFFFFF;
    font-family: 'Segoe UI', Arial, sans-serif;
}

QTabWidget::pane {
    border: 1px solid #555555;
    background-color: #1E1E1E;
    border-radius: 4px;
}

QTabBar::tab {
    background-color: #3E3E3E;
    color: #CCCCCC;
    padding: 8px 16px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: #1E1E1E;
    color: #FFFFFF;
    border-bottom: 2px solid #4CAF50;
}

QTabBar::tab:hover {
    background-color: #4E4E4E;
}

QGroupBox {
    font-weight: bold;
    border: 1px solid #555555;
    border-radius: 5px;
    margin-top: 10px;
    padding-top: 10px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px 0 5px;
}

QPushButton {
    background-color: #4CAF50;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #45a049;
}

QPushButton:pressed {
    background-color: #3d8b40;
}

QPushButton:disabled {
    background-color: #666666;
    color: #999999;
}

QTextEdit {
    background-color: #1E1E1E;
    border: 1px solid #555555;
    border-radius: 4px;
    padding: 5px;
    font-family: 'Consolas', monospace;
}

QComboBox {
    background-color: #3E3E3E;
    border: 1px solid #555555;
    border-radius: 4px;
    padding: 5px;
    min-width: 100px;
}

QComboBox:hover {
    border: 1px solid #777777;
}

QComboBox::drop-down {
    border: none;
}

QComboBox QAbstractItemView {
    background-color: #3E3E3E;
    color: #FFFFFF;
    selection-background-color: #4CAF50;
}

QSpinBox {
    background-color: #3E3E3E;
    border: 1px solid #555555;
    border-radius: 4px;
    padding: 5px;
}

QLineEdit {
    background-color: #3E3E3E;
    border: 1px solid #555555;
    border-radius: 4px;
    padding: 5px;
}

QLineEdit:focus {
    border: 1px solid #4CAF50;
}

QCheckBox {
    spacing: 5px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
}

QStatusBar {
    background-color: #1E1E1E;
    color: #AAAAAA;
    border-top: 1px solid #555555;
}

QListWidget {
    background-color: #1E1E1E;
    border: 1px solid #555555;
    border-radius: 4px;
    padding: 5px;
}

QListWidget::item {
    padding: 5px;
    border-radius: 3px;
}

QListWidget::item:selected {
    background-color: #4CAF50;
    color: white;
}

QMenuBar {
    background-color: #2E2E2E;
    color: #FFFFFF;
}

QMenuBar::item {
    background-color: transparent;
    padding: 5px 10px;
}

QMenuBar::item:selected {
    background-color: #4CAF50;
    border-radius: 3px;
}

QMenu {
    background-color: #3E3E3E;
    border: 1px solid #555555;
}

QMenu::item {
    padding: 8px 20px;
}

QMenu::item:selected {
    background-color: #4CAF50;
}
"""

LIGHT_STYLESHEET = """
/* Light theme would go here */
"""

def get_stylesheet(theme="dark"):
    """Get stylesheet based on theme"""
    if theme == "dark":
        return STYLESHEET
    else:
        return LIGHT_STYLESHEET