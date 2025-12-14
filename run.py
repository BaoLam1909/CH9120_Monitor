# run.py - CH9120 Monitor - Main Application Entry Point
"""
🚀 ĐỒ ÁN TRUYỀN DẪN QUANG
📡 CH9120 + RP2350 + Fiber Optic System
🧪 Phần mềm thí nghiệm và giám sát quang học
"""

import sys
import os
import argparse
import logging
from datetime import datetime

# Fix encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Fix import paths
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Setup logging
log_dir = os.path.join(current_dir, 'logs')
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'app.log')),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Print startup banner
BANNER = """
╔══════════════════════════════════════════════════════════════╗
║                    🚀 CH9120 MONITOR 1.0                     ║
╠══════════════════════════════════════════════════════════════╣
║  📡 Đồ án: Truyền dẫn quang học song công                   ║
║  🔧 Thiết bị: CH9120 + RP2350 + Fiber Optic                 ║
║  🧪 Chức năng: Giám sát, Debug & Thí nghiệm quang học       ║
╠══════════════════════════════════════════════════════════════╣
║  Version: 1.0.0                                              ║
║  Author: Optical Communication Research Team                 ║
║  License: Open Source                                        ║
╚══════════════════════════════════════════════════════════════╝
"""

def print_banner():
    """Print application startup banner"""
    print(BANNER)
    logger.info("=" * 62)
    logger.info("CH9120 Monitor Application Started")
    logger.info("=" * 62)

def test_imports():
    """Test all imports in test mode"""
    print("\n[TEST] Testing module imports...")
    logger.info("Testing module imports")
    
    tests_passed = 0
    tests_failed = 0
    
    test_cases = [
        ("PyQt5.QtWidgets", "PyQt5 GUI Framework"),
        ("serial", "PySerial Library"),
        ("core.config", "Core Configuration"),
        ("core.serial_manager", "Serial Port Manager"),
        ("core.experiments", "Optical Experiments"),
        ("utils.timestamp", "Timestamp Utilities"),
        ("utils.colors", "Color Definitions"),
        ("utils.file_handler", "File Handler"),
        ("utils.optical_calculator", "Optical Calculator"),
    ]
    
    for module_name, description in test_cases:
        try:
            __import__(module_name)
            print(f"  [OK] {description:30s} ({module_name})")
            logger.info(f"[OK] {description}")
            tests_passed += 1
        except ImportError as e:
            print(f"  [FAIL] {description:30s} ({module_name})")
            print(f"     Error: {str(e)}")
            logger.error(f"[FAIL] {description} - {str(e)}")
            tests_failed += 1
        except Exception as e:
            print(f"  [WARN] {description:30s} ({module_name})")
            print(f"     Warning: {str(e)}")
            logger.warning(f"[WARN] {description} - {str(e)}")
    
    print(f"\n[TEST] Results: {tests_passed} passed, {tests_failed} failed")
    logger.info(f"Test Results: {tests_passed} passed, {tests_failed} failed")
    
    return tests_failed == 0

def test_serial_ports():
    """Test serial port detection"""
    print("\n[TEST] Testing serial port detection...")
    logger.info("Testing serial port detection")
    
    try:
        import serial.tools.list_ports
        ports = list(serial.tools.list_ports.comports())
        
        print(f"  Found {len(ports)} COM port(s):")
        logger.info(f"Found {len(ports)} COM port(s)")
        
        for port in ports:
            print(f"    - {port.device}: {port.description}")
            logger.info(f"    - {port.device}: {port.description}")
        
        return True
    except Exception as e:
        print(f"  [FAIL] Error detecting ports: {e}")
        logger.error(f"Error detecting ports: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    print("\n[TEST] Testing configuration...")
    logger.info("Testing configuration")
    
    try:
        from core.config import config
        
        baudrate = config.get("serial.baudrate")
        timeout = config.get("serial.timeout")
        node_a = config.get("ports.node_a")
        node_b = config.get("ports.node_b")
        
        print(f"  Configuration loaded successfully:")
        print(f"    - Baudrate: {baudrate}")
        print(f"    - Timeout: {timeout}")
        print(f"    - Node A: {node_a}")
        print(f"    - Node B: {node_b}")
        
        logger.info(f"Configuration loaded: baudrate={baudrate}, timeout={timeout}")
        
        return True
    except Exception as e:
        print(f"  [FAIL] Error loading configuration: {e}")
        logger.error(f"Error loading configuration: {e}")
        return False

def test_optical_calculator():
    """Test optical calculator"""
    print("\n[TEST] Testing OpticalCalculator...")
    logger.info("Testing OpticalCalculator")
    
    try:
        from utils.optical_calculator import OpticalCalculator
        
        calc = OpticalCalculator()
        
        # Test link budget calculation
        result = calc.calculate_link_budget(fiber_length_km=1.0)
        print(f"  Link Budget (1 km):")
        print(f"    - Status: {result['status']}")
        print(f"    - RX Power: {result['rx_power_dbm']} dBm")
        print(f"    - Margin: {result['margin_db']} dB")
        
        # Test max distance
        max_dist = calc.estimate_max_distance()
        print(f"  Max Distance: {max_dist['max_distance_km']} km")
        
        logger.info(f"OpticalCalculator test - OK")
        
        return True
    except Exception as e:
        print(f"  [FAIL] Error testing OpticalCalculator: {e}")
        logger.error(f"Error testing OpticalCalculator: {e}")
        return False

def run_test_mode():
    """Run application in test mode"""
    print_banner()
    
    print("\n" + "=" * 62)
    print("RUNNING IN TEST MODE")
    print("=" * 62)
    
    all_passed = True
    
    # Run all tests
    all_passed = test_imports() and all_passed
    all_passed = test_serial_ports() and all_passed
    all_passed = test_configuration() and all_passed
    all_passed = test_optical_calculator() and all_passed
    
    # Print summary
    print("\n" + "=" * 62)
    if all_passed:
        print("[OK] ALL TESTS PASSED - Application is ready to run!")
        logger.info("All tests passed - Application ready")
    else:
        print("[WARN] SOME TESTS FAILED - Please check the errors above")
        logger.warning("Some tests failed - Check errors")
    print("=" * 62)
    
    return 0 if all_passed else 1

def run_ui_mode():
    """Run application in normal UI mode"""
    print_banner()
    
    print("\n[APP] Initializing application...")
    logger.info("Initializing application")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from PyQt5.QtCore import Qt
        
        from core.config import config
        from ui.styles import get_stylesheet
        
        print("[APP] Creating application instance...")
        app = QApplication(sys.argv)
        app.setApplicationName("CH9120 Monitor")
        app.setApplicationVersion("1.0.0")
        
        # Apply stylesheet
        theme = config.get("ui.theme", "dark")
        app.setStyleSheet(get_stylesheet(theme))
        
        # Import and create main window
        from ui.main_window import MainWindow
        
        print("[APP] Creating main window...")
        window = MainWindow()
        window.show()
        
        print("[APP] OK - Application started successfully!")
        logger.info("Application started successfully")
        
        sys.exit(app.exec_())
        
    except Exception as e:
        print(f"\n[FAIL] FATAL ERROR: {e}")
        logger.error(f"Fatal error: {e}", exc_info=True)
        return 1

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="CH9120 Optical Communication Monitor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py              # Run normal UI mode
  python run.py --test       # Run test mode
  python run.py --version    # Show version
        """
    )
    
    parser.add_argument('--test', action='store_true', 
                       help='Run in test mode (no UI)')
    parser.add_argument('--version', action='store_true',
                       help='Show application version')
    
    args = parser.parse_args()
    
    if args.version:
        print("CH9120 Monitor v1.0.0")
        return 0
    
    if args.test:
        return run_test_mode()
    else:
        return run_ui_mode()

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n[APP] Application interrupted by user")
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[FAIL] CRITICAL ERROR: {e}")
        logger.critical(f"Critical error: {e}", exc_info=True)
        sys.exit(1)
