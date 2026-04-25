# PS5 + Spike Prime 무선 제어 - 완전 가이드

**ESP32 (NodeMCU 38핀) + Bluepad32 LPF2 → Spike Prime (Pybricks)**

---

## 시스템 구성

```
PS5 DualSense ──BT──► NodeMCU ESP32S ──LPF2──► Spike Prime (Pybricks)
                       (Bluepad32 펌웨어)         (PUPDevice)
```

---

## 하드웨어

| 부품 | 사양 |
|------|------|
| ESP32 | NodeMCU ESP32S 38핀 (CP2102, ESP32-D0WD-V3 rev3.1) |
| 펌웨어 | BluePad32 LPF2 for Pybricks (ste7anste7an) |
| 허브 | LEGO Spike Prime |
| 환경 | Pybricks (code.pybricks.com) |
| 컨트롤러 | PS5 DualSense (또는 PS4, Xbox) |

---

## 배선

```
LPF2 케이블 6핀          NodeMCU ESP32S 38핀
────────────────────────────────────────────
핀1 (-)       미사용
핀2 (-)       미사용
핀3 (GND)  ──► GND
핀4 (3.3V) ──► 3V3
핀5 (Tx)   ──► GPIO18 (RXD2)
핀6 (Rx)   ◄── GPIO19 (TXD2)
```

> ⚠️ LPF2 케이블의 Tx→ESP32 RX, Rx←ESP32 TX (교차 연결)

---

## 1단계 - 펌웨어 플래시

### 펌웨어 다운로드

```bash
curl -L -o bluepad32_lpf2.bin \
  "https://github.com/ste7anste7an/bluepad32_arduino/raw/main/firmware/bluepad32_lpf2_pybricks.bin"
```

### 플래시

```bash
esptool --port /dev/cu.usbserial-0001 erase-flash

esptool --port /dev/cu.usbserial-0001 \
  --baud 460800 \
  --chip esp32 \
  write-flash 0x0000 bluepad32_lpf2.bin
```

> Mac 포트: `/dev/cu.usbserial-0001`  
> Windows 포트: `COM3` (장치 관리자 확인)

---

## 2단계 - Arduino 소스 빌드 (선택사항)

사전 빌드 바이너리 대신 직접 빌드하려면:

### 저장소 클론

```bash
git clone https://github.com/ste7anste7an/bluepad32_arduino.git
git clone https://github.com/ste7anste7an/arduino_lpf2.git
```

### arduino-cli 설정

```bash
arduino-cli config init --overwrite

arduino-cli config set board_manager.additional_urls \
  "https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json,https://raw.githubusercontent.com/ricardoquesada/esp32-arduino-lib-builder/master/bluepad32_files/package_esp32_bluepad32_index.json"

arduino-cli core update-index
arduino-cli core install esp32-bluepad32:esp32
```

### 라이브러리 설치

```bash
# Adafruit NeoPixel, ESP32Servo
arduino-cli lib install "Adafruit NeoPixel"
arduino-cli lib install "ESP32Servo"

# LPF2 라이브러리
cp -r arduino_lpf2/LPF2_arduino/LPF2 ~/Documents/Arduino/libraries/LPF2_arduino/LPF2

# CmdParser 라이브러리 (수동 설치)
mkdir -p ~/Documents/Arduino/libraries/CmdParser/src

BASE="https://raw.githubusercontent.com/pvizeli/CmdParser/master/src"
curl -L -o ~/Documents/Arduino/libraries/CmdParser/src/CmdBuffer.hpp  "$BASE/CmdBuffer.hpp"
curl -L -o ~/Documents/Arduino/libraries/CmdParser/src/CmdParser.hpp  "$BASE/CmdParser.hpp"
curl -L -o ~/Documents/Arduino/libraries/CmdParser/src/CmdCallback.hpp "$BASE/CmdCallback.hpp"
curl -L -o ~/Documents/Arduino/libraries/CmdParser/src/CmdParser.cpp  "$BASE/CmdParser.cpp"
curl -L -o ~/Documents/Arduino/libraries/CmdParser/src/CmdCallback.cpp "$BASE/CmdCallback.cpp"
curl -L -o ~/Documents/Arduino/libraries/CmdParser/src/CmdBuffer.cpp  "$BASE/CmdBuffer.cpp"

cat > ~/Documents/Arduino/libraries/CmdParser/library.properties << 'EOF'
name=CmdParser
version=1.0.0
author=pvizeli
sentence=Command parser
architectures=*
EOF
```

### 컴파일 & 업로드

```bash
arduino-cli compile \
  --fqbn esp32-bluepad32:esp32:nodemcu-32s \
  ~/bluepad32_arduino/BluePad32_LPF2/BluePad32_LPF2.ino

arduino-cli upload \
  --fqbn esp32-bluepad32:esp32:nodemcu-32s \
  --port /dev/cu.usbserial-0001 \
  ~/bluepad32_arduino/BluePad32_LPF2/BluePad32_LPF2.ino
```

---

## 3단계 - Pybricks 설정

### code.pybricks.com 접속

1. `+ 새 파일` → 이름: **`bluepad.py`** → 아래 코드 붙여넣기 → 저장
2. `+ 새 파일` → 이름: **`main.py`** → 아래 코드 붙여넣기 → 저장

### bluepad.py (라이브러리)

```python
from pybricks.iodevices import PUPDevice
import ustruct

FILL   = 0x10
ZERO   = 0x20
SET    = 0x30
CONFIG = 0x40
WRITE  = 0x80

class BluePad:
    def __init__(self, port):
        self.pup = PUPDevice(port)
        self.sensor_id = self.pup.info()['id']
        self.cur_mode = 0

    def gamepad(self):
        vals = self.pup.read(self.cur_mode)
        if self.sensor_id == 64:
            return list(vals[:4]) + [vals[4] & 255, vals[5] & 255]
        else:
            byte_vals = ustruct.unpack('16b', ustruct.pack('8H', *vals))
            return [(i & 255) - 128 for i in byte_vals[:4]] + \
                   [(byte_vals[4] + 256) % 256, (byte_vals[5] + 256) % 256]

    def btns_pressed(self, btns):
        bits = [int(i) for i in bin(btns)[2:]]
        bits.reverse()
        btn_val = ['X', 'O', '[]', 'V']
        return [j for i, j in zip(bits, btn_val) if i]
```

### main.py (메인 제어 코드)

```python
from pybricks.hubs import PrimeHub
from pybricks.pupdevices import Motor
from pybricks.parameters import Port, Direction
from pybricks.tools import wait
from bluepad import BluePad

hub = PrimeHub()
left_motor  = Motor(Port.A, Direction.COUNTERCLOCKWISE)
right_motor = Motor(Port.B)

# ESP32 LPF2 연결 포트 (케이블 꽂은 포트로 변경)
bp = BluePad(Port.C)

hub.speaker.beep()

while True:
    try:
        gp = bp.gamepad()

        ly = gp[1]  # 왼쪽 스틱 Y  (-128 ~ 127)
        rx = gp[2]  # 오른쪽 스틱 X (-128 ~ 127)

        # 탱크 드라이브 믹싱
        L = max(-100, min(100, int((-ly + rx) / 128 * 100)))
        R = max(-100, min(100, int((-ly - rx) / 128 * 100)))

        left_motor.run(L * 9)
        right_motor.run(R * 9)

        # 버튼 처리
        btns = gp[4]
        pressed = bp.btns_pressed(btns)
        if 'X' in pressed:
            hub.speaker.beep(frequency=500, duration=100)

    except Exception as e:
        left_motor.stop()
        right_motor.stop()

    wait(20)
```

---

## 4단계 - PS5 페어링

```
1. Spike Prime에 LPF2 케이블 연결 (Port C)
2. ESP32 USB 전원 연결
3. Pybricks에서 main.py 실행
4. PS5 컨트롤러:
   Create 버튼 + PS 버튼 동시에 5초 누르기
   → 흰색 LED 빠르게 깜빡임 = 페어링 모드
5. 자동 연결 완료 → LED 고정
```

---

## 게임패드 데이터 구조

| 인덱스 | 값 | 범위 |
|--------|-----|------|
| gp[0] | 왼쪽 스틱 X | -128 ~ 127 |
| gp[1] | 왼쪽 스틱 Y | -128 ~ 127 |
| gp[2] | 오른쪽 스틱 X | -128 ~ 127 |
| gp[3] | 오른쪽 스틱 Y | -128 ~ 127 |
| gp[4] | 버튼 비트마스크 | 0~255 |
| gp[5] | 트리거/기타 | 0~255 |

### 버튼 비트마스크

| 버튼 | PS5 | Xbox |
|------|-----|------|
| X / A | bit 0 | bit 0 |
| O / B | bit 1 | bit 1 |
| [] / X | bit 2 | bit 2 |
| △ / Y | bit 3 | bit 3 |

---

## 지원 컨트롤러

| 컨트롤러 | 지원 | 비고 |
|----------|------|------|
| PS5 DualSense | ✅ | 오리지널 ESP32만 |
| PS4 DualShock | ✅ | 모든 ESP32 |
| Xbox Wireless | ✅ | 모든 ESP32 |
| Nintendo Switch Pro | ✅ | 모든 ESP32 |

> PS5는 BR/EDR 클래식 블루투스 필요 → ESP32-C3 불가

---

## 트러블슈팅

| 증상 | 원인 | 해결 |
|------|------|------|
| `OSError: ENODEV` | LPF2 연결 불량 또는 핀 오류 | 배선 재확인, GPIO18/19 |
| `ImportError: bluepad` | bluepad.py 미업로드 | Pybricks에 파일 추가 |
| 컨트롤러 연결 안됨 | 페어링 모드 미진입 | Create+PS 5초 동시 누르기 |
| 포트 busy | 이전 연결 미해제 | USB 재연결 |

---

## 참고 링크

- [ste7anste7an/bluepad32_arduino](https://github.com/ste7anste7an/bluepad32_arduino)
- [ste7anste7an/arduino_lpf2](https://github.com/ste7anste7an/arduino_lpf2)
- [firmware.antonsmindstorms.com](https://firmware.antonsmindstorms.com)
- [Pybricks](https://code.pybricks.com)
- [pvizeli/CmdParser](https://github.com/pvizeli/CmdParser)
