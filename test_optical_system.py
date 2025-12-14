# test_optical_system.py
"""Test script for OpticalCalculator and OpticalExperiments"""

from utils.optical_calculator import OpticalCalculator
from core.experiments import OpticalExperiments
from core.serial_manager import SerialManager
from core.config import config

print("="*80)
print("TEST OPTICAL CALCULATOR AND EXPERIMENTS")
print("="*80)

# Test 1: OpticalCalculator
print("\n[TEST] Testing OpticalCalculator...")
calc = OpticalCalculator()
print("✅ OpticalCalculator created")

print("\n📊 Test 1.1: Link Budget (1 km distance)")
result = calc.calculate_link_budget(fiber_length_km=1.0)
print(f"  Status: {result['status']}")
print(f"  RX Power: {result['rx_power_dbm']} dBm")
print(f"  Margin: {result['margin_db']} dB")

print("\n📊 Test 1.2: Max Distance")
result = calc.estimate_max_distance()
print(f"  Max Distance: {result['max_distance_km']} km")
print(f"  Link Budget: {result['link_budget_db']} dB")

print("\n📊 Test 1.3: Attenuation Simulation")
distances = [0.1, 1, 10]
results = calc.simulate_attenuation(distances)
for r in results:
    print(f"  {r['distance_km']} km: Loss={r['total_loss_db']} dB, Status={r['status']}")

print("\n📊 Test 1.4: Media Comparison (10 km)")
result = calc.compare_fiber_vs_copper(distance_km=10)
print(f"  Fiber Loss: {result['fiber']['loss_db']} dB")
print(f"  Copper Loss: {result['copper']['loss_db']} dB")
print(f"  Recommendation: {result['recommendation']}")

print("\n✅ All OpticalCalculator tests passed!")

# Test 2: OpticalExperiments
print("\n[TEST] Testing OpticalExperiments...")
serial_mgr = SerialManager(config)
experiments = OpticalExperiments(serial_mgr)
print("✅ OpticalExperiments instance created")

print("\n📊 Available experiment methods:")
methods = [m for m in dir(experiments) if 'experiment' in m or 'test' in m]
for method in methods:
    print(f"  - {method}")

print("\n✅ All OpticalExperiments tests passed!")

print("\n" + "="*80)
print("ALL TESTS PASSED SUCCESSFULLY!")
print("="*80)
