# test_system.py
"""
Comprehensive system test for CH9120 Monitor
Tests all modules, calculations, and UI components
"""

import sys
import os
import time
from datetime import datetime

# Fix encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add paths
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Color codes for terminal output
class TestColors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class TestResult:
    """Store test result"""
    def __init__(self, name, category):
        self.name = name
        self.category = category
        self.passed = False
        self.error = None
        self.duration = 0
    
    def __str__(self):
        status = f"{TestColors.OKGREEN}✅ PASSED{TestColors.ENDC}" if self.passed else f"{TestColors.FAIL}❌ FAILED{TestColors.ENDC}"
        error_msg = f"\n    Error: {self.error}" if self.error else ""
        return f"    {status} | {self.name} ({self.duration:.3f}s){error_msg}"

class SystemTester:
    """System-wide tester"""
    
    def __init__(self):
        self.results = []
        self.passed_count = 0
        self.failed_count = 0
        self.skipped_count = 0
        
    def run_test(self, test_func, category, test_name):
        """Run a single test"""
        result = TestResult(test_name, category)
        start_time = time.time()
        
        try:
            test_func()
            result.passed = True
            self.passed_count += 1
        except AssertionError as e:
            result.passed = False
            result.error = f"Assertion: {str(e)}"
            self.failed_count += 1
        except Exception as e:
            result.passed = False
            result.error = str(e)
            self.failed_count += 1
        finally:
            result.duration = time.time() - start_time
            self.results.append(result)
        
        print(result)
    
    def print_summary(self):
        """Print test summary"""
        total = self.passed_count + self.failed_count
        pass_rate = (self.passed_count / total * 100) if total > 0 else 0
        
        print(f"\n{'='*80}")
        print(f"{TestColors.BOLD}TEST SUMMARY{TestColors.ENDC}")
        print(f"{'='*80}")
        print(f"Total Tests: {total}")
        print(f"Passed: {TestColors.OKGREEN}{self.passed_count}{TestColors.ENDC}")
        print(f"Failed: {TestColors.FAIL}{self.failed_count}{TestColors.ENDC}")
        print(f"Pass Rate: {TestColors.OKBLUE}{pass_rate:.1f}%{TestColors.ENDC}")
        print(f"{'='*80}\n")
        
        return self.failed_count == 0

def print_banner():
    """Print test banner"""
    banner = f"""
{TestColors.BOLD}{TestColors.OKCYAN}╔══════════════════════════════════════════════════════════════╗
║                    CH9120 MONITOR - SYSTEM TEST                 ║
║                                                                  ║
║  🧪 Testing: Imports, Calculations, Experiments & UI            ║
║  📊 Coverage: All core modules and utilities                    ║
╚══════════════════════════════════════════════════════════════╝{TestColors.ENDC}
"""
    print(banner)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

# ============================================================================
# TEST CATEGORY 1: IMPORTS
# ============================================================================

def test_import_utils():
    """Test importing utils modules"""
    from utils.timestamp import get_time, get_full_timestamp, get_time_millis
    from utils.colors import Colors
    from utils.file_handler import FileHandler
    from utils.optical_calculator import OpticalCalculator
    
    assert get_time() is not None, "get_time() returned None"
    assert get_full_timestamp() is not None, "get_full_timestamp() returned None"
    assert get_time_millis() is not None, "get_time_millis() returned None"
    assert hasattr(Colors, 'ONLINE'), "Colors.ONLINE not found"
    assert FileHandler is not None, "FileHandler is None"
    assert OpticalCalculator is not None, "OpticalCalculator is None"

def test_import_core():
    """Test importing core modules"""
    from core.config import Config, config
    from core.serial_manager import SerialManager
    from core.experiments import OpticalExperiments
    
    assert Config is not None, "Config is None"
    assert config is not None, "config is None"
    assert SerialManager is not None, "SerialManager is None"
    assert OpticalExperiments is not None, "OpticalExperiments is None"

def test_import_ui():
    """Test importing UI modules"""
    from ui.styles import get_stylesheet
    
    assert get_stylesheet is not None, "get_stylesheet is None"

# ============================================================================
# TEST CATEGORY 2: OPTICAL CALCULATOR
# ============================================================================

def test_optical_calculator_init():
    """Test OpticalCalculator initialization"""
    from utils.optical_calculator import OpticalCalculator
    
    calc = OpticalCalculator()
    assert calc.TX_POWER_MAX == -3.0, "TX_POWER_MAX incorrect"
    assert calc.RX_SENSITIVITY == -20, "RX_SENSITIVITY incorrect"
    assert calc.FIBER_LOSS == 0.4, "FIBER_LOSS incorrect"
    assert calc.total_connector_loss == 1.2, "total_connector_loss incorrect (should be 0.3 * 4)"

def test_optical_calculator_link_budget():
    """Test link budget calculation"""
    from utils.optical_calculator import OpticalCalculator
    
    calc = OpticalCalculator()
    
    # Test 1 km
    result_1km = calc.calculate_link_budget(fiber_length_km=1.0)
    assert result_1km['status'] == 'OK', "1km link budget should be OK"
    assert result_1km['fiber_length_km'] == 1.0, "Fiber length mismatch"
    assert result_1km['margin_db'] > 0, "Margin should be positive for 1km"
    
    # Test 10 km
    result_10km = calc.calculate_link_budget(fiber_length_km=10.0)
    assert result_10km['status'] == 'OK', "10km link budget should be OK"
    
    # Test 30 km
    result_30km = calc.calculate_link_budget(fiber_length_km=30.0)
    assert result_30km['status'] == 'OK', "30km link budget should be OK"
    
    # Verify margins decrease with distance
    assert result_1km['margin_db'] > result_10km['margin_db'], "Margin should decrease with distance"
    assert result_10km['margin_db'] > result_30km['margin_db'], "Margin should decrease with distance"

def test_optical_calculator_max_distance():
    """Test max distance estimation"""
    from utils.optical_calculator import OpticalCalculator
    
    calc = OpticalCalculator()
    result = calc.estimate_max_distance()
    
    assert result['max_distance_km'] > 0, "Max distance should be positive"
    assert isinstance(result['max_distance_km'], (int, float)), "Max distance should be numeric"
    assert 'link_budget_db' in result, "link_budget_db missing"
    assert 'margin_db' in result, "margin_db missing"

def test_optical_calculator_attenuation():
    """Test attenuation simulation"""
    from utils.optical_calculator import OpticalCalculator
    
    calc = OpticalCalculator()
    distances = [0.1, 1, 10, 50]
    results = calc.simulate_attenuation(distances)
    
    assert len(results) == 4, "Should return 4 results"
    
    for i, result in enumerate(results):
        assert result['distance_km'] == distances[i], "Distance mismatch"
        assert 'total_loss_db' in result, "total_loss_db missing"
        assert 'rx_power_dbm' in result, "rx_power_dbm missing"
        assert 'status' in result, "status missing"

def test_optical_calculator_fiber_vs_copper():
    """Test fiber vs copper comparison"""
    from utils.optical_calculator import OpticalCalculator
    
    calc = OpticalCalculator()
    
    # Test at different distances
    for distance in [1, 10, 100]:
        result = calc.compare_fiber_vs_copper(distance_km=distance)
        
        assert 'fiber' in result, "fiber key missing"
        assert 'copper' in result, "copper key missing"
        assert 'recommendation' in result, "recommendation missing"
        
        fiber = result['fiber']
        copper = result['copper']
        
        assert 'loss_db' in fiber, "fiber loss_db missing"
        assert 'rx_power_dbm' in fiber, "fiber rx_power_dbm missing"
        assert 'status' in fiber, "fiber status missing"

def test_optical_calculator_power_budget():
    """Test power budget margin calculation"""
    from utils.optical_calculator import OpticalCalculator
    
    calc = OpticalCalculator()
    result = calc.calculate_power_budget_margin()
    
    assert 'margin_db' in result, "margin_db missing"
    assert 'margin_status' in result, "margin_status missing"
    assert result['margin_status'] in ['GOOD', 'ACCEPTABLE', 'POOR'], "Invalid margin_status"

# ============================================================================
# TEST CATEGORY 3: OPTICAL EXPERIMENTS
# ============================================================================

def test_experiments_init():
    """Test OpticalExperiments initialization"""
    from core.experiments import OpticalExperiments
    from core.serial_manager import SerialManager
    from core.config import config
    
    serial_mgr = SerialManager(config)
    experiments = OpticalExperiments(serial_mgr)
    
    assert experiments.serial_manager is not None, "serial_manager not set"
    assert experiments.calculator is not None, "calculator not set"
    assert experiments.results == {}, "results should be empty dict"

def test_experiments_methods_exist():
    """Test that all experiment methods exist"""
    from core.experiments import OpticalExperiments
    from core.serial_manager import SerialManager
    from core.config import config
    
    serial_mgr = SerialManager(config)
    experiments = OpticalExperiments(serial_mgr)
    
    methods = [
        'test_connection',
        'experiment_1_basic_communication',
        'experiment_2_latency_measurement',
        'experiment_3_packet_loss',
        'experiment_4_link_budget_analysis',
        'experiment_5_compare_media',
        'run_all_experiments',
        'get_results',
        'print_summary'
    ]
    
    for method_name in methods:
        assert hasattr(experiments, method_name), f"Method {method_name} not found"
        assert callable(getattr(experiments, method_name)), f"{method_name} is not callable"

def test_experiment_4_link_budget():
    """Test Experiment 4: Link Budget Analysis (simulation)"""
    from core.experiments import OpticalExperiments
    from core.serial_manager import SerialManager
    from core.config import config
    
    serial_mgr = SerialManager(config)
    experiments = OpticalExperiments(serial_mgr)
    
    # Run experiment 4 (doesn't require hardware)
    result = experiments.experiment_4_link_budget_analysis()
    
    assert result is not None, "Result is None"
    assert 'experiment' in result, "experiment key missing"
    assert result['experiment'] == 'link_budget_analysis', "Wrong experiment"
    assert 'analysis' in result, "analysis key missing"
    assert isinstance(result['analysis'], list), "analysis should be list"
    assert len(result['analysis']) > 0, "analysis should not be empty"
    assert 'max_distance_km' in result, "max_distance_km missing"

def test_experiment_5_media_comparison():
    """Test Experiment 5: Media Comparison (simulation)"""
    from core.experiments import OpticalExperiments
    from core.serial_manager import SerialManager
    from core.config import config
    
    serial_mgr = SerialManager(config)
    experiments = OpticalExperiments(serial_mgr)
    
    # Run experiment 5 (doesn't require hardware)
    result = experiments.experiment_5_compare_media()
    
    assert result is not None, "Result is None"
    assert 'experiment' in result, "experiment key missing"
    assert result['experiment'] == 'media_comparison', "Wrong experiment"
    assert 'comparison' in result, "comparison key missing"
    assert isinstance(result['comparison'], list), "comparison should be list"
    assert 'recommendation' in result, "recommendation missing"

# ============================================================================
# TEST CATEGORY 4: CONFIGURATION
# ============================================================================

def test_config_load():
    """Test configuration loading"""
    from core.config import Config, config
    
    assert config is not None, "config is None"
    assert config.config is not None, "config.config is None"
    
    # Test get method
    baudrate = config.get("serial.baudrate")
    assert baudrate == 115200, f"Expected baudrate 115200, got {baudrate}"
    
    timeout = config.get("serial.timeout")
    assert timeout == 0.1, f"Expected timeout 0.1, got {timeout}"

def test_config_ports():
    """Test port configuration"""
    from core.config import config
    
    node_a = config.get("ports.node_a")
    node_b = config.get("ports.node_b")
    
    assert node_a == "COM4", f"Expected COM4, got {node_a}"
    assert node_b == "COM5", f"Expected COM5, got {node_b}"

# ============================================================================
# TEST CATEGORY 5: FILE HANDLING
# ============================================================================

def test_file_handler_export():
    """Test file export functionality"""
    from utils.file_handler import FileHandler
    from utils.timestamp import get_timestamp_for_filename
    import os
    
    test_data = "Test data for export\nLine 2\nLine 3"
    filename = f"test_export_{get_timestamp_for_filename()}.txt"
    export_dir = "test_exports"
    
    # Create export directory
    os.makedirs(export_dir, exist_ok=True)
    
    try:
        # Export text
        handler = FileHandler()
        result = handler.export_text(test_data, filename, format="txt")
        assert result is not None, "Export failed"
        assert os.path.exists(result), f"File not created: {result}"
        
        # Verify content
        with open(result, 'r', encoding='utf-8') as f:
            content = f.read()
        assert content == test_data, "Content mismatch"
        
        # Cleanup
        os.remove(result)
        os.rmdir(export_dir)
        
    except Exception as e:
        # Cleanup on error
        if os.path.exists(export_dir):
            import shutil
            shutil.rmtree(export_dir)
        raise

# ============================================================================
# TEST CATEGORY 6: SERIAL MANAGER
# ============================================================================

def test_serial_manager_init():
    """Test SerialManager initialization"""
    from core.serial_manager import SerialManager
    from core.config import config
    
    mgr = SerialManager(config)
    assert mgr.config is not None, "config not set"
    assert mgr.connections == {}, "connections should be empty"
    assert mgr.rx_queues == {}, "rx_queues should be empty"
    assert mgr.tx_queues == {}, "tx_queues should be empty"

def test_serial_manager_discover_ports():
    """Test port discovery"""
    from core.serial_manager import SerialManager
    from core.config import config
    
    mgr = SerialManager(config)
    ports = mgr.discover_ports()
    
    assert isinstance(ports, list), "discover_ports should return list"

# ============================================================================
# TEST CATEGORY 7: TIMESTAMP UTILITIES
# ============================================================================

def test_timestamp_functions():
    """Test timestamp functions"""
    from utils.timestamp import get_time, get_full_timestamp, get_time_millis, get_timestamp_for_filename
    import re
    
    # Test get_time (HH:MM:SS format)
    time_str = get_time()
    assert re.match(r'\d{2}:\d{2}:\d{2}', time_str), f"Invalid time format: {time_str}"
    
    # Test get_full_timestamp (YYYY-MM-DD HH:MM:SS format)
    full_time = get_full_timestamp()
    assert re.match(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}', full_time), f"Invalid full timestamp: {full_time}"
    
    # Test get_time_millis (HH:MM:SS.mmm format)
    time_ms = get_time_millis()
    assert re.match(r'\d{2}:\d{2}:\d{2}\.\d{3}', time_ms), f"Invalid millisecond time: {time_ms}"
    
    # Test get_timestamp_for_filename (YYYYMMDD_HHMMSS format)
    filename_time = get_timestamp_for_filename()
    assert re.match(r'\d{8}_\d{6}', filename_time), f"Invalid filename timestamp: {filename_time}"

# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

def main():
    """Run all tests"""
    print_banner()
    
    tester = SystemTester()
    
    # Category 1: Imports
    print(f"{TestColors.BOLD}[CATEGORY 1] IMPORTS{TestColors.ENDC}")
    tester.run_test(test_import_utils, "imports", "Import utils modules")
    tester.run_test(test_import_core, "imports", "Import core modules")
    tester.run_test(test_import_ui, "imports", "Import UI modules")
    
    # Category 2: Optical Calculator
    print(f"\n{TestColors.BOLD}[CATEGORY 2] OPTICAL CALCULATOR{TestColors.ENDC}")
    tester.run_test(test_optical_calculator_init, "calculator", "Calculator initialization")
    tester.run_test(test_optical_calculator_link_budget, "calculator", "Link budget calculation")
    tester.run_test(test_optical_calculator_max_distance, "calculator", "Max distance estimation")
    tester.run_test(test_optical_calculator_attenuation, "calculator", "Attenuation simulation")
    tester.run_test(test_optical_calculator_fiber_vs_copper, "calculator", "Fiber vs Copper comparison")
    tester.run_test(test_optical_calculator_power_budget, "calculator", "Power budget margin")
    
    # Category 3: Optical Experiments
    print(f"\n{TestColors.BOLD}[CATEGORY 3] OPTICAL EXPERIMENTS{TestColors.ENDC}")
    tester.run_test(test_experiments_init, "experiments", "Experiments initialization")
    tester.run_test(test_experiments_methods_exist, "experiments", "Experiment methods exist")
    tester.run_test(test_experiment_4_link_budget, "experiments", "Experiment 4: Link Budget")
    tester.run_test(test_experiment_5_media_comparison, "experiments", "Experiment 5: Media Comparison")
    
    # Category 4: Configuration
    print(f"\n{TestColors.BOLD}[CATEGORY 4] CONFIGURATION{TestColors.ENDC}")
    tester.run_test(test_config_load, "config", "Configuration loading")
    tester.run_test(test_config_ports, "config", "Port configuration")
    
    # Category 5: File Handling
    print(f"\n{TestColors.BOLD}[CATEGORY 5] FILE HANDLING{TestColors.ENDC}")
    tester.run_test(test_file_handler_export, "files", "Text file export")
    
    # Category 6: Serial Manager
    print(f"\n{TestColors.BOLD}[CATEGORY 6] SERIAL MANAGER{TestColors.ENDC}")
    tester.run_test(test_serial_manager_init, "serial", "SerialManager initialization")
    tester.run_test(test_serial_manager_discover_ports, "serial", "Port discovery")
    
    # Category 7: Timestamp Utilities
    print(f"\n{TestColors.BOLD}[CATEGORY 7] TIMESTAMP UTILITIES{TestColors.ENDC}")
    tester.run_test(test_timestamp_functions, "timestamp", "Timestamp functions")
    
    # Print summary
    all_passed = tester.print_summary()
    
    # Group results by category
    print(f"{TestColors.BOLD}RESULTS BY CATEGORY:{TestColors.ENDC}")
    categories = {}
    for result in tester.results:
        if result.category not in categories:
            categories[result.category] = {'passed': 0, 'failed': 0}
        if result.passed:
            categories[result.category]['passed'] += 1
        else:
            categories[result.category]['failed'] += 1
    
    for category in sorted(categories.keys()):
        passed = categories[category]['passed']
        failed = categories[category]['failed']
        total = passed + failed
        status = f"{TestColors.OKGREEN}✅{TestColors.ENDC}" if failed == 0 else f"{TestColors.FAIL}❌{TestColors.ENDC}"
        print(f"  {status} {category.upper():15} - {passed}/{total} passed")
    
    print(f"\n{TestColors.BOLD}Detailed Results:{TestColors.ENDC}")
    failed_tests = [r for r in tester.results if not r.passed]
    if failed_tests:
        for result in failed_tests:
            print(f"  ❌ {result.name}")
            print(f"     Error: {result.error}\n")
    else:
        print(f"  {TestColors.OKGREEN}All tests passed!{TestColors.ENDC}")
    
    # Exit with appropriate code
    exit_code = 0 if all_passed else 1
    
    if all_passed:
        print(f"\n{TestColors.OKGREEN}{TestColors.BOLD}✅ ALL TESTS PASSED!{TestColors.ENDC}")
    else:
        print(f"\n{TestColors.FAIL}{TestColors.BOLD}❌ SOME TESTS FAILED!{TestColors.ENDC}")
    
    return exit_code

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print(f"\n{TestColors.WARNING}⚠️  Tests interrupted by user{TestColors.ENDC}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{TestColors.FAIL}❌ CRITICAL ERROR: {e}{TestColors.ENDC}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
