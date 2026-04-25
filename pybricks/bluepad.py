# bluepad.py
# Pybricks용 BluePad32 LPF2 라이브러리
# code.pybricks.com 에서 새 파일로 추가
#
# 출처: https://github.com/ste7anste7an/bluepad32_arduino/blob/main/Library/bluepad.py
# 작성: Anton Vanhoucke & Ste7an

from pybricks.iodevices import PUPDevice
import ustruct

FILL   = 0x10
ZERO   = 0x20
SET    = 0x30
CONFIG = 0x40
WRITE  = 0x80

class BluePad:
    """
    NodeMCU ESP32S에 BluePad32 LPF2 펌웨어가 설치된 보드와
    Spike Prime을 LPF2 케이블로 연결하여 게임패드를 읽는 라이브러리.

    배선:
      LPF2 핀3 (GND)  → ESP32 GND
      LPF2 핀4 (3.3V) → ESP32 3V3
      LPF2 핀5 (Tx)   → ESP32 GPIO18 (RXD2)
      LPF2 핀6 (Rx)   ← ESP32 GPIO19 (TXD2)

    사용 예:
      from bluepad import BluePad
      bp = BluePad(Port.C)
      gp = bp.gamepad()
      ly, rx = gp[1], gp[2]
    """

    def __init__(self, port):
        self.pup = PUPDevice(port)
        self.sensor_id = self.pup.info()['id']
        self.cur_mode = 0

    def gamepad(self):
        """
        게임패드 상태 반환.

        Returns:
            list: [lx, ly, rx, ry, buttons, extra]
              lx, ly : 왼쪽 스틱 X, Y  (-128 ~ 127)
              rx, ry : 오른쪽 스틱 X, Y (-128 ~ 127)
              buttons: 버튼 비트마스크  (0 ~ 255)
                       bit0=X/A, bit1=O/B, bit2=□/X, bit3=△/Y
              extra  : 트리거 등        (0 ~ 255)
        """
        vals = self.pup.read(self.cur_mode)
        if self.sensor_id == 64:
            return list(vals[:4]) + [vals[4] & 255, vals[5] & 255]
        else:
            byte_vals = ustruct.unpack('16b', ustruct.pack('8H', *vals))
            return [(i & 255) - 128 for i in byte_vals[:4]] + \
                   [(byte_vals[4] + 256) % 256, (byte_vals[5] + 256) % 256]

    def btns_pressed(self, btns):
        """
        눌린 버튼 이름 목록 반환.

        Args:
            btns: gamepad()[4] 값

        Returns:
            list: 눌린 버튼 이름 ['X', 'O', '[]', 'V'] 중 해당되는 것
        """
        bits = [int(i) for i in bin(btns)[2:]]
        bits.reverse()
        btn_val = ['X', 'O', '[]', 'V']
        return [j for i, j in zip(bits, btn_val) if i]
