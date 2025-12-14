# colors.py
# CH9120 Monitor - Color definitions

class Colors:
    """Color constants for UI"""
    
    # Status colors
    ONLINE = "#4CAF50"      # Green
    OFFLINE = "#f44336"     # Red
    WARNING = "#FF9800"     # Orange
    INFO = "#2196F3"        # Blue
    DEBUG = "#9C27B0"       # Purple
    
    # UI colors
    BACKGROUND_DARK = "#1E1E1E"
    BACKGROUND_LIGHT = "#FFFFFF"
    TEXT_DARK = "#FFFFFF"
    TEXT_LIGHT = "#000000"
    BORDER = "#555555"
    
    # Data flow colors
    TX = "#4CAF50"          # Transmit (Green)
    RX = "#2196F3"          # Receive (Blue)
    ERROR = "#f44336"       # Error (Red)
    
    @staticmethod
    def get_theme_colors(theme="dark"):
        """Get color scheme based on theme"""
        if theme == "dark":
            return {
                "background": Colors.BACKGROUND_DARK,
                "text": Colors.TEXT_DARK,
                "button": "#2E2E2E",
                "hover": "#3E3E3E"
            }
        else:
            return {
                "background": Colors.BACKGROUND_LIGHT,
                "text": Colors.TEXT_LIGHT,
                "button": "#E0E0E0",
                "hover": "#D0D0D0"
            }