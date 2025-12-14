# experiments.py
# CH9120 Monitor - Optical communication experiments
import time
import threading
from utils.timestamp import get_time
from utils.optical_calculator import OpticalCalculator

class OpticalExperiments:
    """
    Lớp thực hiện các thí nghiệm truyền dẫn quang
    Gồm 5 bài thí nghiệm về communication, latency, packet loss, link budget và media comparison
    """
    
    def __init__(self, serial_manager):
        """
        Khởi tạo OpticalExperiments
        
        Args:
            serial_manager: SerialManager instance từ core.serial_manager
        """
        self.serial_manager = serial_manager
        self.calculator = OpticalCalculator()
        self.results = {}
        self.rx_buffer = {}  # Lưu dữ liệu nhận được
        
        # Khởi tạo rx_buffer cho COM4 và COM5
        self.rx_buffer['COM4'] = []
        self.rx_buffer['COM5'] = []
    
    def test_connection(self):
        """
        Kiểm tra kết nối COM4 và COM5
        
        Returns:
            dict: Thông tin trạng thái kết nối
        """
        print(f"\n[EXP] {get_time()} === TEST CONNECTION ===")
        
        result = {
            'COM4': False,
            'COM5': False,
            'timestamp': get_time()
        }
        
        ports = ['COM4', 'COM5']
        
        for port in ports:
            try:
                # Kiểm tra xem port có kết nối không
                if port not in self.serial_manager.connections:
                    print(f"[EXP] ❌ {port} chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                    result[port] = False
                    continue
                
                # Gửi lệnh TEST
                test_cmd = "AT\n"
                self.serial_manager.send_data(port, test_cmd)
                print(f"[EXP] 📤 {port} gửi: {test_cmd.strip()}")
                
                # Chờ phản hồi
                time.sleep(0.5)
                response = self.serial_manager.receive_data(port)
                
                if response:
                    print(f"[EXP] ✅ {port} phản hồi: {response}")
                    result[port] = True
                else:
                    print(f"[EXP] ⚠️  {port} không có phản hồi")
                    result[port] = False
                    
            except Exception as e:
                print(f"[EXP] ❌ Lỗi kiểm tra {port}: {e}")
                result[port] = False
        
        self.results['test_connection'] = result
        return result
    
    def experiment_1_basic_communication(self):
        """
        BÀI 1: Truyền dữ liệu cơ bản qua fiber
        
        Gửi DATA packet: DATA|001|<timestamp>|TEST_DATA
        Đợi ACK packet: ACK|001|<timestamp>|OK
        
        Returns:
            dict: {'status': 'success/error', 'rtt_ms': ..., 'data': ...}
        """
        print(f"\n[EXP] {get_time()} === EXPERIMENT 1: TRUYỀN DỮ LIỆU CƠ BẢN ===")
        print("[EXP] Bài 1: Truyền dữ liệu qua fiber")
        
        result = {
            'experiment': 'basic_communication',
            'status': 'error',
            'rtt_ms': 0,
            'data_sent': 'TEST_DATA',
            'data_received': None,
            'timestamp': get_time()
        }
        
        try:
            # Kiểm tra kết nối
            if 'COM4' not in self.serial_manager.connections:
                print("[EXP] ❌ COM4 chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                result['error'] = 'COM4 not connected'
                self.results['experiment_1'] = result
                return result
            
            if 'COM5' not in self.serial_manager.connections:
                print("[EXP] ❌ COM5 chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                result['error'] = 'COM5 not connected'
                self.results['experiment_1'] = result
                return result
            
            # Xóa buffer cũ
            self.rx_buffer['COM5'].clear()
            
            # Gửi DATA packet theo giao thức chuẩn
            seq = 1
            ts = int(time.time() * 1000)
            data = "TEST_DATA"
            packet = f"DATA|{seq:03d}|{ts}|{data}\n"
            start_time = time.time()
            
            self.serial_manager.send_data('COM4', packet)
            print(f"[EXP] 📤 COM4 đã gửi: {packet.strip()}")
            
            # Đợi ACK packet từ COM5 (timeout 2 giây)
            timeout = 2.0
            received = False
            response_data = None
            
            while (time.time() - start_time) < timeout:
                response = self.serial_manager.receive_data('COM5')
                if response and response.startswith('ACK|'):
                    response_data = response
                    received = True
                    break
                time.sleep(0.05)
            
            end_time = time.time()
            rtt = (end_time - start_time) * 1000  # Convert to milliseconds
            
            if received:
                print(f"[EXP] ✅ COM5 đã nhận: {response_data.strip()}")
                print(f"[EXP] 📊 Thời gian khứ hồi: {rtt:.2f} ms")
                
                result['status'] = 'success'
                result['rtt_ms'] = round(rtt, 2)
                result['data_received'] = response_data
            else:
                print(f"[EXP] ❌ Hết thời gian chờ: Không nhận được ACK trong {timeout}s")
                result['status'] = 'timeout'
                result['rtt_ms'] = round(rtt, 2)
            
        except Exception as e:
            print(f"[EXP] ❌ Lỗi: {e}")
            result['error'] = str(e)
        
        self.results['experiment_1'] = result
        return result
    
    def experiment_2_latency_measurement(self):
        """
        BÀI 2: Đo độ trễ (Ping Test)
        
        Gửi 10 PING packets: PING|<seq>|<timestamp>|
        Nhận PONG packets: PONG|<seq>|<timestamp>|<rtt_ms>
        
        Returns:
            dict: {avg_rtt, min_rtt, max_rtt, jitter, packets_sent, packets_received}
        """
        print(f"\n[EXP] {get_time()} === EXPERIMENT 2: ĐO ĐỘ TRỄ ===")
        print("[EXP] Bài 2: Ping test (10 packets)")
        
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
            # Kiểm tra kết nối
            if 'COM4' not in self.serial_manager.connections:
                print("[EXP] ❌ COM4 chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                result['error'] = 'COM4 not connected'
                self.results['experiment_2'] = result
                return result
            
            if 'COM5' not in self.serial_manager.connections:
                print("[EXP] ❌ COM5 chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                result['error'] = 'COM5 not connected'
                self.results['experiment_2'] = result
                return result
            
            rtt_values = []
            packets_received = 0
            
            # Gửi 10 PING packets theo giao thức chuẩn
            for i in range(1, 11):
                seq = i
                ts = int(time.time() * 1000)
                ping_packet = f"PING|{seq:03d}|{ts}|\n"
                start_time = time.time()
                
                self.serial_manager.send_data('COM4', ping_packet)
                print(f"[EXP] 📤 COM4 đã gửi: {ping_packet.strip()}")
                
                # Đợi phản hồi PONG
                timeout = 1.0
                received = False
                
                while (time.time() - start_time) < timeout:
                    response = self.serial_manager.receive_data('COM5')
                    if response and response.startswith('PONG|'):
                        end_time = time.time()
                        rtt = (end_time - start_time) * 1000
                        rtt_values.append(rtt)
                        packets_received += 1
                        print(f"[EXP] ✅ COM5 đã nhận PING_{i}: Thời gian khứ hồi = {rtt:.2f} ms")
                        received = True
                        break
                    time.sleep(0.05)
                
                if not received:
                    print(f"[EXP] ⚠️  PING_{i} hết thời gian chờ")
                
                # Chờ trước khi gửi packet tiếp theo
                time.sleep(0.1)
            
            # Tính toán thống kê
            result['packets_received'] = packets_received
            result['rtt_values'] = [round(v, 2) for v in rtt_values]
            
            if rtt_values:
                avg_rtt = sum(rtt_values) / len(rtt_values)
                min_rtt = min(rtt_values)
                max_rtt = max(rtt_values)
                
                # Tính jitter (độ lệch chuẩn của RTT)
                variance = sum((x - avg_rtt) ** 2 for x in rtt_values) / len(rtt_values)
                jitter = variance ** 0.5
                
                result['avg_rtt_ms'] = round(avg_rtt, 2)
                result['min_rtt_ms'] = round(min_rtt, 2)
                result['max_rtt_ms'] = round(max_rtt, 2)
                result['jitter_ms'] = round(jitter, 2)
                
                print(f"\n[EXP] 📊 KẾT QUẢ PING TEST:")
                print(f"[EXP]    Gói tin gửi: {result['packets_sent']}")
                print(f"[EXP]    Gói tin đã nhận: {result['packets_received']}")
                print(f"[EXP]    Thời gian khứ hồi trung bình: {result['avg_rtt_ms']} ms")
                print(f"[EXP]    Thời gian khứ hồi tối thiểu: {result['min_rtt_ms']} ms")
                print(f"[EXP]    Thời gian khứ hồi tối đa: {result['max_rtt_ms']} ms")
                print(f"[EXP]    Độ lệch: {result['jitter_ms']} ms")
            else:
                print("[EXP] ❌ Không nhận được phản hồi nào")
                result['status'] = 'no_response'
            
        except Exception as e:
            print(f"[EXP] ❌ Lỗi: {e}")
            result['error'] = str(e)
        
        self.results['experiment_2'] = result
        return result
    
    def experiment_3_packet_loss(self):
        """
        BÀI 3: Đo tỉ lệ mất gói
        
        Gửi 30 DATA packets: DATA|<seq>|<timestamp>|<data>
        Đếm số ACK nhận được: ACK|<seq>|<timestamp>|OK
        
        Returns:
            dict: {packets_sent, packets_received, packets_lost, loss_rate_%}
        """
        print(f"\n[EXP] {get_time()} === EXPERIMENT 3: MẤT GÓI ===")
        print("[EXP] Bài 3: Đo tỉ lệ mất gói (30 packets)")
        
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
            # Kiểm tra kết nối
            if 'COM4' not in self.serial_manager.connections:
                print("[EXP] ❌ COM4 chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                result['error'] = 'COM4 not connected'
                self.results['experiment_3'] = result
                return result
            
            if 'COM5' not in self.serial_manager.connections:
                print("[EXP] ❌ COM5 chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                result['error'] = 'COM5 not connected'
                self.results['experiment_3'] = result
                return result
            
            received_set = set()
            
            # Gửi 30 DATA packets theo giao thức chuẩn
            for seq in range(1, 31):
                ts = int(time.time() * 1000)
                pkt_data = f"DATA|{seq:03d}|{ts}|PKT_{seq:03d}\n"
                self.serial_manager.send_data('COM4', pkt_data)
                print(f"[EXP] 📤 COM4 đã gửi: {pkt_data.strip()}")
                
                # Chờ và cố gắng nhận ACK
                time.sleep(0.05)
                response = self.serial_manager.receive_data('COM5')
                
                if response and response.startswith('ACK|'):
                    received_set.add(seq)
                    print(f"[EXP] ✅ COM5 đã nhận PKT_{seq:03d}")
                else:
                    print(f"[EXP] ⚠️  PKT_{seq:03d} bị mất")
                
                time.sleep(0.05)
            
            # Tính toán kết quả
            packets_received = len(received_set)
            packets_lost = result['packets_sent'] - packets_received
            loss_rate = (packets_lost / result['packets_sent']) * 100
            
            result['packets_received'] = packets_received
            result['packets_lost'] = packets_lost
            result['loss_rate_percent'] = round(loss_rate, 2)
            
            # Tìm packets bị mất
            all_packets = set(range(1, 31))
            lost_packets = all_packets - received_set
            result['lost_packets'] = sorted(list(lost_packets))
            result['received_packets'] = sorted(list(received_set))
            
            print(f"\n[EXP] 📊 KẾT QUẢ MẤT GÓI:")
            print(f"[EXP]    Gói tin gửi: {result['packets_sent']}")
            print(f"[EXP]    Gói tin đã nhận: {result['packets_received']}")
            print(f"[EXP]    Gói tin bị mất: {result['packets_lost']}")
            print(f"[EXP]    Tỉ lệ mất gói: {result['loss_rate_percent']}%")
            
            if result['lost_packets']:
                print(f"[EXP]    Gói tin bị mất: {result['lost_packets']}")
            
        except Exception as e:
            print(f"[EXP] ❌ Lỗi: {e}")
            result['error'] = str(e)
        
        self.results['experiment_3'] = result
        return result
    
    def experiment_5_link_budget_analysis(self):
        """
        BÀI 5: Phân tích ngân sách liên kết (Link Budget)
        
        Sử dụng OpticalCalculator để tính link budget cho các khoảng cách khác nhau
        Xác định khoảng cách truyền tối đa
        
        Returns:
            dict: Bảng kết quả link budget
        """
        print(f"\n[EXP] {get_time()} === EXPERIMENT 5: PHÂN TÍCH LINK BUDGET ===")
        print("[EXP] Bài 5: Phân tích ngân sách liên kết (Link Budget)")
        
        result = {
            'experiment': 'link_budget_analysis',
            'module': 'Cisco GLC-LH-SMD (1310nm Single-Mode)',
            'tx_power_dbm': self.calculator.TX_POWER_MAX,
            'rx_sensitivity_dbm': self.calculator.RX_SENSITIVITY,
            'analysis': [],
            'max_distance_km': 0,
            'timestamp': get_time()
        }
        
        try:
            # Các khoảng cách cần phân tích (km)
            distances = [0.001, 0.01, 0.1, 1, 10, 50, 100]
            
            print(f"\n[EXP] Phân tích cho khoảng cách khác nhau:")
            print(f"[EXP] TX Power: {self.calculator.TX_POWER_MAX} dBm")
            print(f"[EXP] RX Sensitivity: {self.calculator.RX_SENSITIVITY} dBm")
            print(f"[EXP] Fiber Loss: {self.calculator.FIBER_LOSS} dB/km")
            print(f"[EXP] Connector Loss: {self.calculator.CONNECTOR_LOSS} dB (x{self.calculator.NUM_CONNECTORS})")
            
            for distance in distances:
                budget = self.calculator.calculate_link_budget(
                    tx_power_dbm=self.calculator.TX_POWER_MAX,
                    rx_sensitivity_dbm=self.calculator.RX_SENSITIVITY,
                    fiber_length_km=distance
                )
                
                analysis_entry = {
                    'distance_km': distance,
                    'fiber_loss_db': budget['fiber_loss_db'],
                    'total_loss_db': budget['total_loss_db'],
                    'rx_power_dbm': budget['rx_power_dbm'],
                    'margin_db': budget['margin_db'],
                    'status': budget['status']
                }
                
                result['analysis'].append(analysis_entry)
                
                status_icon = "✅" if budget['status'] == 'OK' else "❌"
                print(f"[EXP] {status_icon} {distance:7.3f} km | Loss: {budget['total_loss_db']:5.2f} dB | "
                      f"RX: {budget['rx_power_dbm']:6.2f} dBm | Margin: {budget['margin_db']:5.2f} dB")
            
            # Tìm khoảng cách tối đa
            max_distance = self.calculator.estimate_max_distance(
                tx_power_dbm=self.calculator.TX_POWER_MAX,
                rx_sensitivity_dbm=self.calculator.RX_SENSITIVITY,
                margin_db=3.0
            )
            
            result['max_distance_km'] = max_distance['max_distance_km']
            result['max_distance_info'] = max_distance
            
            print(f"\n[EXP] 📊 KẾT QUẢ LINK BUDGET ANALYSIS:")
            print(f"[EXP]    Khoảng cách truyền tối đa (margin 3dB): {result['max_distance_km']} km")
            print(f"[EXP]    Link budget: {result['max_distance_info']['link_budget_db']} dB")
            
        except Exception as e:
            print(f"[EXP] ❌ Lỗi: {e}")
            result['error'] = str(e)
        
        self.results['experiment_5'] = result
        return result
    
    def experiment_6_compare_media(self):
        """
        BÀI 6: So sánh Fiber vs Copper
        
        Simulate và so sánh thông số: attenuation, bandwidth, distance, cost
        
        Returns:
            dict: Bảng so sánh Fiber vs Copper
        """
        print(f"\n[EXP] {get_time()} === EXPERIMENT 6: SO SÁNH FIBER VS COPPER ===")
        print("[EXP] Bài 6: So sánh Fiber quang vs Copper")
        
        result = {
            'experiment': 'media_comparison',
            'comparison': [],
            'recommendation': '',
            'timestamp': get_time()
        }
        
        try:
            # Các khoảng cách so sánh
            distances = [10, 50, 100, 500, 1000]
            
            print(f"\n[EXP] So sánh Fiber quang vs Copper tại các khoảng cách:")
            
            for distance in distances:
                comparison = self.calculator.compare_fiber_vs_copper(distance_km=distance)
                
                # Tạo entry cho bảng so sánh
                entry = {
                    'distance_km': distance,
                    'fiber': {
                        'loss_db': comparison['fiber']['loss_db'],
                        'rx_power_dbm': comparison['fiber']['rx_power_dbm'],
                        'margin_db': comparison['fiber']['margin_db'],
                        'status': comparison['fiber']['status']
                    },
                    'copper': {
                        'loss_db': comparison['copper']['loss_db'],
                        'rx_power_dbm': comparison['copper']['rx_power_dbm'],
                        'margin_db': comparison['copper']['margin_db'],
                        'status': comparison['copper']['status']
                    }
                }
                
                result['comparison'].append(entry)
                
                fiber_icon = "✅" if comparison['fiber']['status'] == 'OK' else "❌"
                copper_icon = "✅" if comparison['copper']['status'] == 'OK' else "❌"
                
                print(f"\n[EXP] --- {distance} km ---")
                print(f"[EXP] Fiber:  {fiber_icon} Loss={comparison['fiber']['loss_db']:6.2f}dB | "
                      f"RX={comparison['fiber']['rx_power_dbm']:6.2f}dBm | "
                      f"Margin={comparison['fiber']['margin_db']:5.2f}dB")
                print(f"[EXP] Copper:  {copper_icon} Loss={comparison['copper']['loss_db']:6.2f}dB | "
                      f"RX={comparison['copper']['rx_power_dbm']:6.2f}dBm | "
                      f"Margin={comparison['copper']['margin_db']:5.2f}dB")
            
            # Chi tiết lợi thế và hạn chế
            print(f"\n[EXP] 📊 SO SÁNH CHI TIẾT:")
            
            # Fiber advantages
            print(f"\n[EXP] ✅ LỢI ĐIểM FIBER QUANG:")
            fiber_advantages = [
                "Khoảng cách xa (50+ km dễ dàng)",
                "Không ảnh hưởng bởi EMI (Electromagnetic Interference)",
                "Băng thông cao (>100 Gbps)",
                "Bảo mật tốt (khó dò tìm tín hiệu)",
                "Chi phí điều hành thấp (lâu dài)"
            ]
            for adv in fiber_advantages:
                print(f"[EXP]    • {adv}")
            
            # Copper limitations
            print(f"\n[EXP] ⚠️  HẠN CHẾ CỦA COPPER:")
            copper_limitations = [
                "Giới hạn khoảng cách (~100m tiêu chuẩn)",
                "Dễ bị ảnh hưởng EMI",
                "Chi phí cao ở khoảng cách xa",
                "Khó bảo mật thông tin",
                "Suy hao tăng ở tần số cao"
            ]
            for lim in copper_limitations:
                print(f"[EXP]    • {lim}")
            
            result['fiber_advantages'] = fiber_advantages
            result['copper_limitations'] = copper_limitations
            result['recommendation'] = "Fiber quang được khuyến nghị cho hầu hết các ứng dụng quang xuyên tiếp"
            
            print(f"\n[EXP] 🎯 KẾT LUẬN: {result['recommendation']}")
            
        except Exception as e:
            print(f"[EXP] ❌ Lỗi: {e}")
            result['error'] = str(e)
        
        self.results['experiment_6'] = result
        return result
    
    def experiment_4_speed_test(self):
        """
        BÀI 4: Đo tốc độ truyền dữ liệu
        
        Gửi SPEED packets với kích thước tăng dần: 100B, 500B, 1KB, 5KB, 10KB
        Nhận SPEED_ACK với throughput
        
        Returns:
            dict: {tests[], avg_throughput_kbps, avg_throughput_mbps}
        """
        print(f"\n[EXP] {get_time()} === EXPERIMENT 4: ĐO TỐC ĐỘ ===")
        print("[EXP] Bài 4: Đo tốc độ truyền dữ liệu")
        
        result = {
            'experiment': 'speed_test',
            'tests': [],
            'avg_throughput_kbps': 0,
            'avg_throughput_mbps': 0,
            'timestamp': get_time()
        }
        
        try:
            # Kiểm tra kết nối
            if 'COM4' not in self.serial_manager.connections:
                print("[EXP] ❌ COM4 chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                result['error'] = 'COM4 not connected'
                self.results['experiment_4'] = result
                return result
            
            if 'COM5' not in self.serial_manager.connections:
                print("[EXP] ❌ COM5 chưa kết nối. Vui lòng kết nối trong tab Monitor trước.")
                result['error'] = 'COM5 not connected'
                self.results['experiment_4'] = result
                return result
            
            # Test với các kích thước khác nhau
            test_sizes = [100, 500, 1000, 5000, 10000]  # bytes
            throughputs = []
            
            for size in test_sizes:
                # Tạo data
                data = 'X' * size
                seq = len(result['tests']) + 1
                ts = int(time.time() * 1000)
                
                # Gửi SPEED packet theo giao thức chuẩn
                packet = f"SPEED|{seq:03d}|{ts}|{size}|{data}\n"
                start = time.time()
                
                self.serial_manager.send_data('COM4', packet)
                print(f"[EXP] 📤 Đã gửi {size} bytes")
                
                # Đợi SPEED_ACK
                timeout = 2.0
                received = False
                
                while (time.time() - start) < timeout:
                    response = self.serial_manager.receive_data('COM5')
                    if response and "SPEED_ACK|" in response:
                        parts = response.split('|')
                        if len(parts) >= 4:
                            try:
                                throughput = float(parts[3])
                                throughputs.append(throughput)
                                
                                rtt = (time.time() - start) * 1000
                                
                                test_entry = {
                                    'size_bytes': size,
                                    'rtt_ms': round(rtt, 2),
                                    'throughput_kbps': round(throughput, 2)
                                }
                                result['tests'].append(test_entry)
                                
                                print(f"[EXP] ✅ {size}B: {throughput:.2f} kbps, RTT: {rtt:.2f}ms")
                                received = True
                                break
                            except ValueError:
                                pass
                    time.sleep(0.05)
                
                if not received:
                    print(f"[EXP] ❌ Hết thời gian chờ cho {size} bytes")
                
                time.sleep(0.2)
            
            # Tính trung bình
            if throughputs:
                avg = sum(throughputs) / len(throughputs)
                result['avg_throughput_kbps'] = round(avg, 2)
                result['avg_throughput_mbps'] = round(avg / 1000, 2)
                
                print(f"\n[EXP] 📊 KẾT QUẢ ĐO TỐC ĐỘ:")
                print(f"[EXP]    Số lần test: {len(throughputs)}")
                print(f"[EXP]    Tốc độ trung bình: {result['avg_throughput_kbps']} kbps ({result['avg_throughput_mbps']} Mbps)")
                print(f"[EXP]    Chi tiết:")
                for test in result['tests']:
                    print(f"[EXP]       {test['size_bytes']}B: {test['throughput_kbps']} kbps")
            
        except Exception as e:
            print(f"[EXP] ❌ Lỗi: {e}")
            result['error'] = str(e)
        
        self.results['experiment_4'] = result
        return result
    
    def run_all_experiments(self):
        """
        Chạy tất cả các bài thí nghiệm
        
        Returns:
            dict: Kết quả tất cả các thí nghiệm
        """
        print(f"\n{'='*80}")
        print(f"[EXP] {get_time()} === CHẠY TẤT CẢ THÍ NGHIỆM ===")
        print(f"{'='*80}")
        
        # 1. Kiểm tra kết nối
        self.test_connection()
        time.sleep(1)
        
        # 2. Bài 1: Truyền dữ liệu cơ bản
        self.experiment_1_basic_communication()
        time.sleep(1)
        
        # 3. Bài 2: Đo độ trễ
        self.experiment_2_latency_measurement()
        time.sleep(1)
        
        # 4. Bài 3: Mất gói
        self.experiment_3_packet_loss()
        time.sleep(1)
        
        # 5. Bài 4: Đo tốc độ
        self.experiment_4_speed_test()
        time.sleep(1)
        
        # 6. Bài 5: Phân tích link budget
        self.experiment_5_link_budget_analysis()
        time.sleep(1)
        
        # 7. Bài 6: So sánh fiber vs copper
        self.experiment_6_compare_media()
        
        print(f"\n{'='*80}")
        print(f"[EXP] {get_time()} === HOÀN THÀNH TẤT CẢ THÍ NGHIỆM ===")
        print(f"{'='*80}\n")
        
        return self.results
    
    def get_results(self, experiment_name=None):
        """
        Lấy kết quả thí nghiệm
        
        Args:
            experiment_name: Tên thí nghiệm cụ thể (None = tất cả)
            
        Returns:
            dict: Kết quả thí nghiệm
        """
        if experiment_name:
            return self.results.get(experiment_name)
        return self.results
    
    def print_summary(self):
        """In tóm tắt kết quả tất cả các thí nghiệm"""
        print(f"\n{'='*80}")
        print(f"[EXP] TÓMO TẮT KẾT QUẢ CÁC THÍ NGHIỆM")
        print(f"{'='*80}")
        
        for exp_name, exp_result in self.results.items():
            print(f"\n[EXP] {exp_name.upper()}:")
            
            if isinstance(exp_result, dict):
                for key, value in exp_result.items():
                    if key not in ['timestamp', 'analysis', 'comparison']:
                        print(f"[EXP]    {key}: {value}")
        
        print(f"\n{'='*80}\n")
