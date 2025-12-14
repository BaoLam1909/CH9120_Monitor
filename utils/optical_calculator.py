# optical_calculator.py
# CH9120 Monitor - Optical communication calculation utilities

class OpticalCalculator:
    """
    Máy tính quang học cho hệ thống CH9120
    Tính toán các thông số liên quan đến truyền dẫn quang
    """
    
    # Thông số module Cisco GLC-LH-SMD (1310nm Single-Mode)
    TX_POWER_MIN = -9.5  # dBm (tối thiểu)
    TX_POWER_MAX = -3.0  # dBm (tối đa)
    RX_SENSITIVITY = -20  # dBm (độ nhạy)
    
    # Thông số fiber quang
    FIBER_LOSS = 0.4  # dB/km (Single-mode @1310nm)
    CONNECTOR_LOSS = 0.3  # dB/connector
    NUM_CONNECTORS = 4  # 2 TX + 2 RX connectors
    
    def __init__(self):
        """Khởi tạo máy tính quang học"""
        self.total_connector_loss = self.CONNECTOR_LOSS * self.NUM_CONNECTORS
    
    def calculate_link_budget(self, tx_power_dbm=None, rx_sensitivity_dbm=None, 
                             fiber_length_km=None):
        """
        Tính toán ngân sách liên kết quang học
        
        Args:
            tx_power_dbm (float): Công suất phát (dBm). Mặc định: TX_POWER_MAX
            rx_sensitivity_dbm (float): Độ nhạy thu (dBm). Mặc định: RX_SENSITIVITY
            fiber_length_km (float): Chiều dài fiber (km). Mặc định: 2 km
            
        Returns:
            dict: Các thông số ngân sách liên kết
        """
        # Sử dụng giá trị mặc định nếu không được cung cấp
        if tx_power_dbm is None:
            tx_power_dbm = self.TX_POWER_MAX
        if rx_sensitivity_dbm is None:
            rx_sensitivity_dbm = self.RX_SENSITIVITY
        if fiber_length_km is None:
            fiber_length_km = 2.0
        
        # Tính tổng suy hao
        fiber_loss = self.FIBER_LOSS * fiber_length_km
        total_loss = fiber_loss + self.total_connector_loss
        
        # Tính ngân sách liên kết (dB)
        link_budget = tx_power_dbm - rx_sensitivity_dbm
        
        # Tính margin (dB)
        margin = link_budget - total_loss
        
        # Tính công suất nhận (dBm)
        rx_power = tx_power_dbm - total_loss
        
        return {
            'tx_power_dbm': tx_power_dbm,
            'rx_sensitivity_dbm': rx_sensitivity_dbm,
            'fiber_length_km': fiber_length_km,
            'fiber_loss_db': round(fiber_loss, 2),
            'connector_loss_db': self.total_connector_loss,
            'total_loss_db': round(total_loss, 2),
            'link_budget_db': round(link_budget, 2),
            'rx_power_dbm': round(rx_power, 2),
            'margin_db': round(margin, 2),
            'status': 'OK' if margin > 0 else 'FAILED',
            'description': f"Margin: {margin:.2f} dB {'(Đạt)' if margin > 0 else '(Không đạt)'}"
        }
    
    def estimate_max_distance(self, tx_power_dbm=None, rx_sensitivity_dbm=None, 
                             margin_db=3.0):
        """
        Ước tính khoảng cách truyền tối đa
        
        Args:
            tx_power_dbm (float): Công suất phát (dBm)
            rx_sensitivity_dbm (float): Độ nhạy thu (dBm)
            margin_db (float): Margin an toàn (dB). Mặc định: 3 dB
            
        Returns:
            dict: Thông tin khoảng cách tối đa
        """
        if tx_power_dbm is None:
            tx_power_dbm = self.TX_POWER_MAX
        if rx_sensitivity_dbm is None:
            rx_sensitivity_dbm = self.RX_SENSITIVITY
        
        # Tính toán
        link_budget = tx_power_dbm - rx_sensitivity_dbm
        available_loss = link_budget - margin_db
        fiber_only_loss = available_loss - self.total_connector_loss
        
        if fiber_only_loss <= 0:
            max_distance = 0
        else:
            max_distance = fiber_only_loss / self.FIBER_LOSS
        
        return {
            'tx_power_dbm': tx_power_dbm,
            'rx_sensitivity_dbm': rx_sensitivity_dbm,
            'link_budget_db': round(link_budget, 2),
            'margin_db': margin_db,
            'available_loss_db': round(available_loss, 2),
            'connector_loss_db': self.total_connector_loss,
            'fiber_loss_allowance_db': round(fiber_only_loss, 2),
            'max_distance_km': round(max_distance, 2),
            'message': f"Khoảng cách tối đa: {max_distance:.2f} km (với margin {margin_db} dB)"
        }
    
    def simulate_attenuation(self, distances_km):
        """
        Mô phỏng suy hao công suất theo khoảng cách
        
        Args:
            distances_km (list): Danh sách khoảng cách cần mô phỏng (km)
            
        Returns:
            list: Danh sách các thông số suy hao tại từng khoảng cách
        """
        results = []
        
        for distance in distances_km:
            fiber_loss = self.FIBER_LOSS * distance
            total_loss = fiber_loss + self.total_connector_loss
            rx_power = self.TX_POWER_MAX - total_loss
            margin = self.TX_POWER_MAX - self.RX_SENSITIVITY - total_loss
            
            results.append({
                'distance_km': distance,
                'fiber_loss_db': round(fiber_loss, 2),
                'total_loss_db': round(total_loss, 2),
                'rx_power_dbm': round(rx_power, 2),
                'margin_db': round(margin, 2),
                'status': 'OK' if rx_power >= self.RX_SENSITIVITY else 'FAILED'
            })
        
        return results
    
    def compare_fiber_vs_copper(self, distance_km=2.0):
        """
        So sánh hiệu suất Fiber quang vs Đồng (Copper)
        
        Args:
            distance_km (float): Khoảng cách (km)
            
        Returns:
            dict: So sánh các thông số
        """
        # Thông số Fiber quang
        fiber_loss = self.FIBER_LOSS * distance_km + self.total_connector_loss
        fiber_rx_power = self.TX_POWER_MAX - fiber_loss
        
        # Thông số Copper (ước tính cho CAT6A)
        # Suy hao CAT6A: ~2.3 dB/100m tại tần số cao
        copper_loss_per_100m = 2.3
        copper_loss_total = (copper_loss_per_100m * (distance_km * 1000 / 100)) + 0.5
        copper_rx_power = self.TX_POWER_MAX - copper_loss_total
        
        return {
            'distance_km': distance_km,
            'fiber': {
                'type': 'Single-Mode Fiber (1310nm)',
                'loss_db': round(fiber_loss, 2),
                'rx_power_dbm': round(fiber_rx_power, 2),
                'margin_db': round(fiber_rx_power - self.RX_SENSITIVITY, 2),
                'status': 'OK' if fiber_rx_power >= self.RX_SENSITIVITY else 'FAILED',
                'advantages': [
                    'Khoảng cách xa (50+ km)',
                    'Không ảnh hưởng EMI',
                    'Băng thông cao',
                    'Bảo mật tốt'
                ]
            },
            'copper': {
                'type': 'CAT6A Ethernet',
                'loss_db': round(copper_loss_total, 2),
                'rx_power_dbm': round(copper_rx_power, 2),
                'margin_db': round(copper_rx_power - self.RX_SENSITIVITY, 2),
                'status': 'OK' if copper_rx_power >= self.RX_SENSITIVITY else 'FAILED',
                'limitations': [
                    'Giới hạn ~100m',
                    'Dễ bị EMI',
                    'Chi phí cao ở khoảng cách xa',
                    'Khó bảo mật'
                ]
            },
            'recommendation': 'Fiber quang' if fiber_loss < copper_loss_total else 'Copper'
        }
    
    def calculate_power_budget_margin(self, tx_power_dbm=None, rx_sensitivity_dbm=None,
                                     fiber_loss_db=None, connector_loss_db=None):
        """
        Tính toán margin ngân sách công suất
        
        Args:
            tx_power_dbm (float): Công suất phát (dBm)
            rx_sensitivity_dbm (float): Độ nhạy thu (dBm)
            fiber_loss_db (float): Suy hao fiber (dB)
            connector_loss_db (float): Suy hao connector (dB)
            
        Returns:
            dict: Thông tin margin
        """
        if tx_power_dbm is None:
            tx_power_dbm = self.TX_POWER_MAX
        if rx_sensitivity_dbm is None:
            rx_sensitivity_dbm = self.RX_SENSITIVITY
        if fiber_loss_db is None:
            fiber_loss_db = 0
        if connector_loss_db is None:
            connector_loss_db = self.total_connector_loss
        
        total_loss = fiber_loss_db + connector_loss_db
        margin = tx_power_dbm - rx_sensitivity_dbm - total_loss
        
        return {
            'tx_power_dbm': tx_power_dbm,
            'rx_sensitivity_dbm': rx_sensitivity_dbm,
            'total_loss_db': round(total_loss, 2),
            'margin_db': round(margin, 2),
            'margin_status': 'GOOD' if margin > 6 else 'ACCEPTABLE' if margin > 3 else 'POOR',
            'margin_description': {
                'GOOD': 'Margin tốt, hệ thống ổn định',
                'ACCEPTABLE': 'Margin chấp nhận được',
                'POOR': 'Margin yếu, cần kiểm tra'
            }[('GOOD' if margin > 6 else 'ACCEPTABLE' if margin > 3 else 'POOR')]
        }
