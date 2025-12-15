# experiments.py - WITH LOGGING CALLBACK
import time
from utils.timestamp import get_time
from utils.optical_calculator import OpticalCalculator

class OpticalExperiments:
    """Thí nghiệm truyền dẫn quang - với callback để update UI"""
    
    def __init__(self, serial_manager, log_callback=None):
        self.serial_manager = serial_manager
        self.calculator = OpticalCalculator()
        self.results = {}
        self.log_callback = log_callback  # Callback để gửi log lên UI
    
    def _log(self, message):
        """Log message - gửi lên UI nếu có callback"""
        print(message)  # Console
        if self.log_callback:
            self.log_callback(message)  # UI
    
    def _flush_serial_buffer(self, port):
        """Xóa buffer cũ"""
        count = 0
        while True:
            data = self.serial_manager.receive_data(port)
            if not data:
                break
            count += 1
            time.sleep(0.01)
        if count > 0:
            self._log(f"[FLUSH] Cleared {count} old packets from buffer")
    
    def test_connection(self):
        """Kiểm tra kết nối COM4 và COM5"""
        print(f"\n[EXP] {get_time()} === TEST CONNECTION ===")
        
        result = {
            'COM4': False,
            'COM5': False,
            'timestamp': get_time()
        }
        
        ports = ['COM4', 'COM5']
        
        for port in ports:
            try:
                if port not in self.serial_manager.connections:
                    print(f"[EXP] ❌ {port} chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                    result[port] = False
                    continue
                
                # Gửi PING test
                seq = 999
                ts = int(time.time() * 1000)
                test_packet = f"PING|{seq:03d}|{ts}|CONNECTION_TEST\n"
                
                self._flush_serial_buffer(port)
                self.serial_manager.send_data(port, test_packet)
                print(f"[EXP] 📤 {port} gửi: {test_packet.strip()}")
                
                # Đợi PONG
                timeout = 2.0
                start = time.time()
                received = False
                
                while (time.time() - start) < timeout:
                    response = self.serial_manager.receive_data(port)
                    if response and 'PONG|' in response:
                        print(f"[EXP] ✅ {port} phản hồi: {response.strip()}")
                        result[port] = True
                        received = True
                        break
                    time.sleep(0.05)
                
                if not received:
                    print(f"[EXP] ⚠️  {port} không có phản hồi")
                    result[port] = False
                    
            except Exception as e:
                print(f"[EXP] ❌ Lỗi kiểm tra {port}: {e}")
                result[port] = False
        
        self.results['test_connection'] = result
        return result
    
    def experiment_1_basic_communication(self):
        """BÀI 1: Truyền dữ liệu cơ bản"""
        self._log("\n" + "="*70)
        self._log("EXPERIMENT 1: BASIC COMMUNICATION")
        self._log("="*70)
        self._log("[DEBUG] Starting experiment 1...")
        
        result = {
            'experiment': 'basic_communication',
            'status': 'error',
            'rtt_ms': 0,
            'data_sent': 'TEST_DATA',
            'data_received': None,
            'timestamp': get_time()
        }
        
        try:
            # Check connection
            self._log("[DEBUG] Checking COM4 connection...")
            if 'COM4' not in self.serial_manager.connections:
                self._log("[ERROR] COM4 not connected!")
                result['error'] = 'COM4 not connected'
                return result
            
            self._log("[OK] COM4 connected")
            self._log("[INFO] Preparing to send DATA packet...")
            
            # Flush buffer
            self._log("[DEBUG] Flushing serial buffer...")
            self._flush_serial_buffer('COM4')
            self._log("[DEBUG] Buffer flushed")
            
            # Send DATA packet
            seq = 1
            ts = int(time.time() * 1000)
            data = "TEST_DATA_EXP1"
            packet = f"DATA|{seq:03d}|{ts}|{data}\n"
            
            start_time = time.time()
            self._log(f"[DEBUG] Sending packet at {start_time}")
            self.serial_manager.send_data('COM4', packet)
            self._log(f"[TX] Sent: {packet.strip()}")
            
            # Wait for ACK
            timeout = 3.0
            received = False
            response_data = None
            wait_attempts = 0
            
            self._log(f"[INFO] Waiting for ACK (timeout: {timeout}s)...")
            
            while (time.time() - start_time) < timeout:
                wait_attempts += 1
                elapsed = time.time() - start_time
                
                if wait_attempts % 10 == 1:
                    self._log(f"[DEBUG] Waiting for ACK... attempt #{wait_attempts}, elapsed: {elapsed:.3f}s")
                
                response = self.serial_manager.receive_data('COM4')
                if response:
                    self._log(f"[DEBUG] Received data: {response.strip()}")
                    self._log(f"[RX] Received: {response.strip()}")
                    
                    if 'ACK|' in response:
                        parts = response.split('|')
                        if len(parts) >= 2:
                            response_seq = parts[1]
                            if response_seq == f"{seq:03d}" or response_seq == str(seq):
                                response_data = response.strip()
                                received = True
                                break
                
                time.sleep(0.05)
            
            end_time = time.time()
            rtt = (end_time - start_time) * 1000
            
            if received:
                self._log("[OK] ACK received successfully!")
                self._log(f"[STAT] RTT: {rtt:.2f} ms")
                result['status'] = 'success'
                result['rtt_ms'] = round(rtt, 2)
                result['data_received'] = response_data
            else:
                self._log(f"[ERROR] Timeout! No ACK received (waited {rtt:.0f}ms)")
                result['status'] = 'timeout'
                result['rtt_ms'] = round(rtt, 2)
            
        except Exception as e:
            self._log(f"[ERROR] {e}")
            import traceback
            self._log(f"[ERROR] Traceback: {traceback.format_exc()}")
            result['error'] = str(e)
        
        self._log("[DEBUG] Experiment 1 complete")
        self.results['experiment_1'] = result
        return result
    
    def experiment_2_latency_measurement(self):
        """BÀI 2: Đo độ trễ - 10 PING"""
        self._log("\n" + "="*70)
        self._log("EXPERIMENT 2: LATENCY MEASUREMENT")
        self._log("="*70)
        self._log("[DEBUG] Starting experiment 2...")
        
        result = {
            'experiment': 'latency_measurement',
            'packets_sent': 10,
            'packets_received': 0,
            'rtt_values': [],
            'avg_rtt_ms': 0,
            'min_rtt_ms': 0,
            'max_rtt_ms': 0,
            'jitter_ms': 0,
            'timestamp': get_time()
        }
        
        try:
            if 'COM4' not in self.serial_manager.connections:
                self._log("[ERROR] COM4 not connected!")
                result['error'] = 'COM4 not connected'
                return result
            
            self._log("[OK] COM4 connected")
            self._log("[INFO] Starting 10 PING packets...")
            self._log(f"[DEBUG] Time now: {time.time()}")
            
            rtt_values = []
            packets_received = 0
            
            for i in range(1, 11):
                self._log(f"\n[DEBUG] === PING LOOP {i}/10 ===")
                self._log(f"[DEBUG] Starting iteration {i} at {time.time()}")
                
                # Flush buffer before each ping
                self._log(f"[DEBUG] Flushing buffer for PING {i}...")
                self._flush_serial_buffer('COM4')
                self._log(f"[DEBUG] Buffer flushed")
                
                seq = i
                ts = int(time.time() * 1000)
                ping_packet = f"PING|{seq:03d}|{ts}|\n"
                start_time = time.time()
                
                self._log(f"[DEBUG] Sending PING packet: {ping_packet.strip()}")
                self.serial_manager.send_data('COM4', ping_packet)
                self._log(f"[TX] Sent: {ping_packet.strip()}")
                self._log(f"[DEBUG] Packet sent, now waiting for PONG...")
                
                # Wait for PONG
                timeout = 2.0
                received = False
                wait_start = time.time()
                wait_attempts = 0
                
                while (time.time() - start_time) < timeout:
                    wait_attempts += 1
                    elapsed = time.time() - start_time
                    
                    if wait_attempts % 10 == 1:  # Log every 10 attempts
                        self._log(f"[DEBUG] Waiting for PONG {i}... attempt #{wait_attempts}, elapsed: {elapsed:.3f}s")
                    
                    response = self.serial_manager.receive_data('COM4')
                    if response:
                        self._log(f"[DEBUG] Received data: {response.strip()}")
                        self._log(f"[RX] Received: {response.strip()}")
                        
                        if 'PONG|' in response:
                            end_time = time.time()
                            rtt = (end_time - start_time) * 1000
                            
                            parts = response.split('|')
                            if len(parts) >= 2:
                                response_seq = parts[1]
                                if response_seq == f"{seq:03d}" or response_seq == str(seq):
                                    rtt_values.append(rtt)
                                    packets_received += 1
                                    self._log(f"[OK] PONG #{i}: RTT = {rtt:.2f} ms")
                                    received = True
                                    break
                    
                    time.sleep(0.05)
                
                elapsed_total = time.time() - start_time
                if not received:
                    self._log(f"[WARN] PING #{i} timeout! Total time: {elapsed_total:.3f}s, attempts: {wait_attempts}")
                else:
                    self._log(f"[DEBUG] PING #{i} complete in {elapsed_total:.3f}s")
                
                self._log(f"[DEBUG] Waiting 0.3s before next PING...")
                time.sleep(0.3)
                self._log(f"[DEBUG] Ready for next iteration")
            
            # Statistics
            self._log(f"\n[DEBUG] All PINGs complete. Received: {packets_received}/10")
            result['packets_received'] = packets_received
            result['rtt_values'] = [round(v, 2) for v in rtt_values]
            
            if rtt_values:
                avg_rtt = sum(rtt_values) / len(rtt_values)
                min_rtt = min(rtt_values)
                max_rtt = max(rtt_values)
                variance = sum((x - avg_rtt) ** 2 for x in rtt_values) / len(rtt_values)
                jitter = variance ** 0.5
                
                result['avg_rtt_ms'] = round(avg_rtt, 2)
                result['min_rtt_ms'] = round(min_rtt, 2)
                result['max_rtt_ms'] = round(max_rtt, 2)
                result['jitter_ms'] = round(jitter, 2)
                
                self._log("\n" + "="*70)
                self._log("LATENCY TEST RESULTS:")
                self._log(f"   Packets sent: {result['packets_sent']}")
                self._log(f"   Packets received: {result['packets_received']}")
                self._log(f"   Avg RTT: {result['avg_rtt_ms']} ms")
                self._log(f"   Min/Max RTT: {result['min_rtt_ms']}/{result['max_rtt_ms']} ms")
                self._log(f"   Jitter: {result['jitter_ms']} ms")
                self._log("="*70)
            else:
                self._log("[ERROR] No PONG responses received!")
                result['status'] = 'no_response'
            
        except Exception as e:
            self._log(f"[ERROR] {e}")
            import traceback
            self._log(f"[ERROR] Traceback: {traceback.format_exc()}")
            result['error'] = str(e)
        
        self._log("[DEBUG] Experiment 2 complete")
        self.results['experiment_2'] = result
        return result
    
    def experiment_3_packet_loss(self):
        """BÀI 3: Đo mất gói - 30 packets"""
        self._log("\n" + "="*70)
        self._log("EXPERIMENT 3: PACKET LOSS TEST")
        self._log("="*70)
        self._log("[DEBUG] Starting experiment 3...")
        
        result = {
            'experiment': 'packet_loss',
            'packets_sent': 30,
            'packets_received': 0,
            'packets_lost': 0,
            'loss_rate_percent': 0.0,
            'received_packets': [],
            'lost_packets': [],
            'timestamp': get_time()
        }
        
        try:
            if 'COM4' not in self.serial_manager.connections:
                self._log("[ERROR] COM4 not connected!")
                result['error'] = 'COM4 not connected'
                return result
            
            self._log("[OK] COM4 connected")
            self._log("[INFO] Sending 30 DATA packets...")
            
            # Flush entire buffer before starting
            self._log("[DEBUG] Flushing buffer...")
            self._flush_serial_buffer('COM4')
            self._log("[DEBUG] Buffer flushed")
            
            received_set = set()
            start_batch = time.time()
            
            # Send 30 packets
            for seq in range(1, 31):
                if seq % 10 == 1:  # Log every 10 packets
                    self._log(f"\n[DEBUG] Loop iteration {seq}, total elapsed: {time.time() - start_batch:.2f}s")
                    self._log(f"[INFO] Sending packets {seq}-{min(seq+9, 30)}...")
                
                ts = int(time.time() * 1000)
                data = f"PKT_{seq:03d}"
                packet = f"DATA|{seq:03d}|{ts}|{data}\n"
                
                self.serial_manager.send_data('COM4', packet)
                
                # Wait for ACK
                timeout_start = time.time()
                wait_count = 0
                while (time.time() - timeout_start) < 0.3:
                    wait_count += 1
                    response = self.serial_manager.receive_data('COM4')
                    if response and 'ACK|' in response:
                        parts = response.split('|')
                        if len(parts) >= 2:
                            try:
                                recv_seq = int(parts[1])
                                received_set.add(recv_seq)
                                if seq % 10 == 0 or seq == recv_seq:  # Log milestone
                                    self._log(f"[OK] ACK #{recv_seq} (attempts: {wait_count})")
                                break
                            except:
                                pass
                    time.sleep(0.01)
                
                if seq % 10 == 0:
                    self._log(f"[DEBUG] Sent {seq} packets so far, received: {len(received_set)}")
                
                time.sleep(0.05)
            
            self._log(f"\n[DEBUG] All packets sent. Total time: {time.time() - start_batch:.2f}s")
            
            # Calculate results
            packets_received = len(received_set)
            packets_lost = result['packets_sent'] - packets_received
            loss_rate = (packets_lost / result['packets_sent']) * 100
            
            result['packets_received'] = packets_received
            result['packets_lost'] = packets_lost
            result['loss_rate_percent'] = round(loss_rate, 2)
            
            all_packets = set(range(1, 31))
            lost_packets = all_packets - received_set
            result['lost_packets'] = sorted(list(lost_packets))
            result['received_packets'] = sorted(list(received_set))
            
            self._log("\n" + "="*70)
            self._log("PACKET LOSS TEST RESULTS:")
            self._log(f"   Packets sent: {result['packets_sent']}")
            self._log(f"   Packets received: {result['packets_received']}")
            self._log(f"   Packets lost: {result['packets_lost']}")
            self._log(f"   Loss rate: {result['loss_rate_percent']}%")
            
            if result['lost_packets']:
                lost_preview = result['lost_packets'][:10]
                self._log(f"   Lost packets: {lost_preview}{'...' if len(result['lost_packets']) > 10 else ''}")
            
            self._log("="*70)
            
        except Exception as e:
            self._log(f"[ERROR] {e}")
            import traceback
            self._log(f"[ERROR] Traceback: {traceback.format_exc()}")
            result['error'] = str(e)
        
        self._log("[DEBUG] Experiment 3 complete")
        self.results['experiment_3'] = result
        return result
    
    def experiment_4_link_budget_analysis(self):
        """BÀI 4: Link Budget (Simulation)"""
        self._log("\n" + "="*70)
        self._log("EXPERIMENT 4: LINK BUDGET ANALYSIS")
        self._log("="*70)
        
        result = {
            'experiment': 'link_budget_analysis',
            'module': 'Cisco GLC-LH-SMD (1310nm)',
            'analysis': [],
            'max_distance_km': 0,
            'timestamp': get_time()
        }
        
        try:
            distances = [0.001, 0.01, 0.1, 1, 10, 50, 100]
            
            self._log(f"TX Power: {self.calculator.TX_POWER_MAX} dBm")
            self._log(f"RX Sensitivity: {self.calculator.RX_SENSITIVITY} dBm")
            self._log(f"Fiber Loss: {self.calculator.FIBER_LOSS} dB/km\n")
            
            for distance in distances:
                budget = self.calculator.calculate_link_budget(
                    fiber_length_km=distance
                )
                
                result['analysis'].append({
                    'distance_km': distance,
                    'total_loss_db': budget['total_loss_db'],
                    'rx_power_dbm': budget['rx_power_dbm'],
                    'margin_db': budget['margin_db'],
                    'status': budget['status']
                })
                
                icon = "[OK]" if budget['status'] == 'OK' else "[FAIL]"
                self._log(f"{icon} {distance:7.3f} km | "
                         f"Loss: {budget['total_loss_db']:5.2f} dB | "
                         f"RX: {budget['rx_power_dbm']:6.2f} dBm | "
                         f"Margin: {budget['margin_db']:5.2f} dB")
            
            # Max distance
            max_dist = self.calculator.estimate_max_distance()
            result['max_distance_km'] = max_dist['max_distance_km']
            
            self._log(f"\n[STAT] Max distance: {result['max_distance_km']} km")
            
        except Exception as e:
            self._log(f"[ERROR] {e}")
            result['error'] = str(e)
        
        self.results['experiment_4'] = result
        return result
    
    def experiment_5_compare_media(self):
        """BÀI 5: So sánh Fiber vs Copper"""
        self._log("\n" + "="*70)
        self._log("EXPERIMENT 5: FIBER VS COPPER")
        self._log("="*70)
        
        result = {
            'experiment': 'media_comparison',
            'comparison': [],
            'timestamp': get_time()
        }
        
        try:
            distances = [1, 10, 50, 100]
            
            for distance in distances:
                comp = self.calculator.compare_fiber_vs_copper(distance_km=distance)
                
                result['comparison'].append({
                    'distance_km': distance,
                    'fiber': comp['fiber'],
                    'copper': comp['copper']
                })
                
                self._log(f"\n--- {distance} km ---")
                self._log(f"Fiber:  Loss={comp['fiber']['loss_db']:6.2f}dB | "
                         f"Margin={comp['fiber']['margin_db']:5.2f}dB")
                self._log(f"Copper: Loss={comp['copper']['loss_db']:6.2f}dB | "
                         f"Margin={comp['copper']['margin_db']:5.2f}dB")
            
            self._log("\n[CONCLUSION] Fiber is preferred for long distances")
            
        except Exception as e:
            self._log(f"[ERROR] {e}")
            result['error'] = str(e)
        
        self.results['experiment_5'] = result
        return result
    
    def experiment_5_link_budget_analysis(self):
        """Placeholder for compatibility"""
        return self.experiment_4_link_budget_analysis()
    
    def experiment_6_compare_media(self):
        """Placeholder for compatibility"""
        return self.experiment_5_compare_media()
    
    def get_results(self, experiment_name=None):
        """Get experiment results"""
        if experiment_name:
            return self.results.get(experiment_name)
        return self.results
