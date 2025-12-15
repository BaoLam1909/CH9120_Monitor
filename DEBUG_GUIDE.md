# Debug Guide - CH9120 Monitor

## ✅ Debug Logging Added

Comprehensive debug logging has been added to experiments.py to help identify any blocking/hanging issues.

---

## 🔍 What to Look For in Debug Output

### Experiment 1: Basic Communication
**Expected output sequence:**
```
[DEBUG] Starting experiment 1...
[DEBUG] Checking COM4 connection...
[OK] COM4 connected
[DEBUG] Flushing serial buffer...
[DEBUG] Buffer flushed
[DEBUG] Sending packet at 1702665123.456
[TX] Sent: DATA|001|1702665123456|TEST_DATA_EXP1
[INFO] Waiting for ACK (timeout: 3.0s)...
[DEBUG] Waiting for ACK... attempt #1, elapsed: 0.050s
[DEBUG] Waiting for ACK... attempt #10, elapsed: 0.500s
[RX] Received: ACK|001|1702665123456|RECEIVED
[OK] ACK received successfully!
[STAT] RTT: 52.34 ms
[DEBUG] Experiment 1 complete
```

**If it hangs:**
- Check if you see `[DEBUG] Waiting for ACK...` messages
- If waiting count stops incrementing → data not being received
- If timeout triggers without any ACK messages → serial data not flowing

---

### Experiment 2: Latency Measurement (10 PINGs)
**Expected output sequence:**
```
[DEBUG] Starting experiment 2...
[OK] COM4 connected
[INFO] Starting 10 PING packets...
[DEBUG] Time now: 1702665130.123

[DEBUG] === PING LOOP 1/10 ===
[DEBUG] Waiting for PONG... attempt #1, elapsed: 0.001s
[TX] Sent: PING|001|...
[RX] Received: PONG|001|...
[OK] PONG received successfully!
[STAT] RTT: 45.23 ms
[DEBUG] PING #1 complete in 0.045s
[DEBUG] Waiting 0.3s before next PING...

[DEBUG] === PING LOOP 2/10 ===
...
[DEBUG] All PINGs complete. Received: 10/10
```

**If it hangs:**
- Check how many iterations you reach (look for `PING LOOP N/10`)
- Check if attempts counter increments during wait
- Look for elapsed time on waiting messages
- If stuck at a particular PING number → that iteration is blocking

---

### Experiment 3: Packet Loss (30 packets)
**Expected output sequence:**
```
[DEBUG] Starting experiment 3...
[OK] COM4 connected
[INFO] Sending 30 DATA packets...
[DEBUG] Flushing buffer...
[DEBUG] Buffer flushed

[DEBUG] Loop iteration 1, total elapsed: 0.012s
[INFO] Sending packets 1-10...
[OK] ACK #1 (attempts: 3)
[OK] ACK #2 (attempts: 5)
[OK] ACK #3 (attempts: 2)
...
[DEBUG] Loop iteration 11, total elapsed: 1.234s
[INFO] Sending packets 11-20...
...
[DEBUG] Loop iteration 21, total elapsed: 2.456s
[INFO] Sending packets 21-30...
...
[DEBUG] All packets sent. Total time: 3.456s

PACKET LOSS TEST RESULTS:
   Packets sent: 30
   Packets received: 30
   Packets lost: 0
   Loss rate: 0.0%
```

**If it hangs:**
- Check which packet batch is stuck
- Look at elapsed time to see if it's growing
- Count ACKs received to see where loss happens
- If stuck in a batch → check that packet sequence

---

## 🛠️ Debug Markers Explained

| Marker | Meaning | Action |
|--------|---------|--------|
| `[DEBUG]` | Execution flow tracking | Should see continuous progression |
| `[OK]` | Step completed successfully | Expected at key points |
| `[INFO]` | Informational message | Normal operation |
| `[ERROR]` | Something went wrong | Check the error message |
| `[TX]` | Data transmitted | Packet sent to serial port |
| `[RX]` | Data received | Data came back from serial port |
| `[STAT]` | Statistics/results | Final computed values |

---

## 🔴 Common Hang Patterns

### Pattern 1: Stuck in Flush
```
[DEBUG] Flushing buffer...
[DEBUG] Buffer flushed        ← Should appear immediately
```
**Issue:** `_flush_serial_buffer()` not completing
**Cause:** Infinite loop in receive_data, no data being received
**Fix:** Check serial_manager.receive_data() implementation

### Pattern 2: Stuck Waiting for Response
```
[DEBUG] Waiting for ACK... attempt #50, elapsed: 2.500s
[DEBUG] Waiting for ACK... attempt #50, elapsed: 2.500s  ← Stuck here
```
**Issue:** receive_data() returns nothing repeatedly
**Cause:** Serial port not receiving data from board
**Fix:** Check:
- Board is powered and responding
- Serial cable is properly connected
- Correct COM port (COM4 vs COM5)
- Board baud rate matches (115200)

### Pattern 3: Stuck in Loop
```
[DEBUG] === PING LOOP 3/10 ===
[DEBUG] Starting iteration 3 at ...
[DEBUG] Flushing buffer for PING 3...
[DEBUG] Buffer flushed
[TX] Sent: PING|003|...|
[DEBUG] Packet sent, now waiting for PONG...
[DEBUG] Waiting for PONG 3... attempt #200, elapsed: 10.000s  ← Way too long
```
**Issue:** Waiting forever for a response that never comes
**Cause:** Board not responding to that particular PING
**Fix:** Check if board firmware stops at certain packet numbers

---

## 📊 How to Read Total Time

Each experiment logs total execution time:

**Exp 1:** Should complete in ~100ms (flush + send + wait for ACK)
**Exp 2:** Should complete in ~3-5s (10 PINGs × 300-500ms each)
**Exp 3:** Should complete in ~2-3s (30 packets × 50-100ms each)

If actual time >> expected time → blocking occurred

---

## 🧪 Quick Debug Checklist

Before reporting a hang:

1. **Does the experiment start?**
   ```
   Look for: [DEBUG] Starting experiment N...
   ```

2. **Does it detect COM4 connection?**
   ```
   Look for: [OK] COM4 connected
   ```

3. **Does buffer flush complete?**
   ```
   Look for: [DEBUG] Buffer flushed
   ```

4. **Does first packet send?**
   ```
   Look for: [TX] Sent: ...
   ```

5. **Does any response arrive?**
   ```
   Look for: [RX] Received: ...
   Or: [DEBUG] Waiting for ... attempt #N
   ```

6. **How many iterations before hang?**
   ```
   Look for: PING LOOP N/10 or packet N/30
   ```

---

## 💾 Capturing Debug Output

To save debug logs for analysis:

```python
# In main_window.py
def on_experiment_progress(self, message):
    self.exp_results_text.append(message)
    
    # Also log to file for debugging
    with open('debug_log.txt', 'a') as f:
        f.write(message + '\n')
    
    scrollbar = self.exp_results_text.verticalScrollBar()
    scrollbar.setValue(scrollbar.maximum())
```

Then after a hang, check `debug_log.txt` to see exact sequence.

---

## 🎯 Next Steps If Still Hanging

If you still see hanging after checking all above:

1. **Test serial_manager directly:**
   ```python
   from core.serial_manager import SerialManager
   from core.config import config
   
   sm = SerialManager(config)
   sm.connect('COM4')
   
   # Manual test
   sm.send_data('COM4', 'PING|001|1234|TEST\n')
   resp = sm.receive_data('COM4')  # Should return data or None quickly
   
   sm.disconnect('COM4')
   ```

2. **Check board with PuTTY/Tera Term:**
   - Connect to COM4 at 115200 baud
   - Send `PING|001|1234|\n`
   - Check if board responds with PONG

3. **Verify serial_manager thread is running:**
   - Check if monitoring thread started in `connect()`
   - Verify Queue is getting data

---

## 📝 Debug Output Template

When reporting a hang issue, include:

```
[HANG REPORT]
Experiment: 2 (Latency Measurement)
Stuck at: PING #5 of 10
Total elapsed: 2.34s

Last debug messages:
[DEBUG] === PING LOOP 5/10 ===
[DEBUG] Starting iteration 5 at 1702665135.123
[DEBUG] Buffer flushed
[TX] Sent: PING|005|1702665135123|
[DEBUG] Packet sent, now waiting for PONG...
[DEBUG] Waiting for PONG 5... attempt #30, elapsed: 1.500s
[DEBUG] Waiting for PONG 5... attempt #30, elapsed: 1.500s  ← STUCK
```

This helps identify exactly where and why the hang occurs.

---

## ✅ Success Indicators

You'll know everything is working when you see:

1. ✅ All debug messages flowing continuously
2. ✅ Each PING/packet gets a response [RX] message  
3. ✅ No elapsed time exceeds timeout values
4. ✅ Experiment completes with statistics
5. ✅ Results show 100% packet delivery (Exp 1, 2, 3)
6. ✅ RTT values are reasonable (<200ms)

Good luck debugging! 🚀
