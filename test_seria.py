from core.serial_manager import SerialManager
from core.config import config
import time

print("Testing SerialManager...")

sm = SerialManager(config)
print("1. Connecting to COM4...")
sm.connect('COM4', 115200, timeout=1.0)

time.sleep(2)  # Đợi thread start

print("2. Sending test packet...")
sm.send_data('COM4', 'PING|999|1234|TEST\n')

print("3. Waiting for response...")
for i in range(10):
    data = sm.receive_data('COM4')
    if data:
        print(f"   ✅ Received: {data}")
        break
    else:
        print(f"   ⏳ Attempt {i+1}/10...")
    time.sleep(0.5)

print("4. Disconnecting...")
sm.disconnect('COM4')
print("Done!")