import serial
import time
from abc import ABC, abstractmethod
from typing import Optional, Tuple

class ScaleInterface(ABC):
    @abstractmethod
    def connect(self) -> bool:
        pass
    
    @abstractmethod
    def disconnect(self) -> bool:
        pass
    
    @abstractmethod
    def get_weight(self) -> Tuple[bool, float, str]:
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        pass

class SerialScale(ScaleInterface):
    def __init__(self, port: str, baudrate: int = 9600, timeout: float = 2.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser: Optional[serial.Serial] = None
        self._connected = False
    
    def connect(self) -> bool:
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS,
                timeout=self.timeout
            )
            self._connected = True
            return True
        except serial.SerialException as e:
            print(f"连接磅秤失败: {e}")
            self._connected = False
            return False
    
    def disconnect(self) -> bool:
        if self.ser and self.ser.is_open:
            self.ser.close()
        self._connected = False
        return True
    
    def is_connected(self) -> bool:
        return self._connected and self.ser and self.ser.is_open
    
    def get_weight(self) -> Tuple[bool, float, str]:
        if not self.is_connected():
            return False, 0.0, "磅秤未连接"
        
        try:
            self.ser.reset_input_buffer()
            time.sleep(0.1)
            
            if self.ser.in_waiting > 0:
                data = self.ser.readline().decode('utf-8', errors='ignore').strip()
                weight = self._parse_weight(data)
                if weight is not None:
                    return True, weight, "读取成功"
                return False, 0.0, f"数据解析失败: {data}"
            else:
                return False, 0.0, "无数据"
        except Exception as e:
            return False, 0.0, f"读取错误: {str(e)}"
    
    def _parse_weight(self, data: str) -> Optional[float]:
        import re
        numbers = re.findall(r'\d+\.?\d*', data)
        if numbers:
            try:
                return float(numbers[-1])
            except ValueError:
                pass
        return None

class MockScale(ScaleInterface):
    def __init__(self):
        self._connected = False
        self._base_weight = 0.0
    
    def connect(self) -> bool:
        self._connected = True
        return True
    
    def disconnect(self) -> bool:
        self._connected = False
        return True
    
    def is_connected(self) -> bool:
        return self._connected
    
    def get_weight(self) -> Tuple[bool, float, str]:
        if not self._connected:
            return False, 0.0, "磅秤未连接"
        
        import random
        fluctuation = random.uniform(-2.0, 2.0)
        weight = self._base_weight + fluctuation
        return True, round(weight, 2), "模拟数据"
    
    def set_base_weight(self, weight: float):
        self._base_weight = weight

_scale_instance: Optional[ScaleInterface] = None

def get_scale() -> Optional[ScaleInterface]:
    global _scale_instance
    return _scale_instance

def init_scale(config: dict = None):
    global _scale_instance
    
    if config is None:
        config = {}
    
    if config.get('mock', False):
        _scale_instance = MockScale()
    else:
        port = config.get('port', 'COM1')
        baudrate = config.get('baudrate', 9600)
        _scale_instance = SerialScale(port, baudrate)
    
    return _scale_instance.connect()
