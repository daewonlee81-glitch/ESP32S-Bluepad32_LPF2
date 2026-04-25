#!/bin/bash
# setup.sh
# PS5 + Spike Prime + NodeMCU ESP32S 전체 설정 스크립트
# macOS 기준

set -e

PORT="/dev/cu.usbserial-0001"
REPO="$HOME/bluepad32_arduino"
LPF2_REPO="$REPO/arduino_lpf2"
LIBS="$HOME/Documents/Arduino/libraries"

echo "=== 1. 저장소 클론 ==="
if [ ! -d "$REPO" ]; then
  git clone https://github.com/ste7anste7an/bluepad32_arduino.git "$REPO"
fi
if [ ! -d "$LPF2_REPO" ]; then
  git clone https://github.com/ste7anste7an/arduino_lpf2.git "$LPF2_REPO"
fi

echo "=== 2. 펌웨어 다운로드 ==="
curl -L -o /tmp/bluepad32_lpf2.bin \
  "https://github.com/ste7anste7an/bluepad32_arduino/raw/main/firmware/bluepad32_lpf2_pybricks.bin"

echo "=== 3. ESP32 플래시 ==="
esptool --port "$PORT" erase-flash
esptool --port "$PORT" --baud 460800 --chip esp32 \
  write-flash 0x0000 /tmp/bluepad32_lpf2.bin

echo "=== 4. arduino-cli 보드 설정 ==="
arduino-cli config init --overwrite
arduino-cli config set library.enable_unsafe_install true
arduino-cli config set board_manager.additional_urls \
  "https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json,https://raw.githubusercontent.com/ricardoquesada/esp32-arduino-lib-builder/master/bluepad32_files/package_esp32_bluepad32_index.json"
arduino-cli core update-index
arduino-cli core install esp32-bluepad32:esp32

echo "=== 5. 라이브러리 설치 ==="
arduino-cli lib install "Adafruit NeoPixel"
arduino-cli lib install "ESP32Servo"

cp -r "$LPF2_REPO/LPF2_arduino" "$LIBS/LPF2_arduino" 2>/dev/null || true

mkdir -p "$LIBS/CmdParser/src"
BASE="https://raw.githubusercontent.com/pvizeli/CmdParser/master/src"
for f in CmdBuffer.hpp CmdParser.hpp CmdCallback.hpp CmdBuffer.cpp CmdParser.cpp CmdCallback.cpp; do
  curl -sL -o "$LIBS/CmdParser/src/$f" "$BASE/$f"
done

cat > "$LIBS/CmdParser/library.properties" << 'EOF'
name=CmdParser
version=1.0.0
author=pvizeli
sentence=Command parser
architectures=*
EOF

echo "=== 6. 소스 컴파일 (선택) ==="
echo "실행하려면 아래 명령어를 직접 입력하세요:"
echo ""
echo "arduino-cli compile \\"
echo "  --fqbn esp32-bluepad32:esp32:nodemcu-32s \\"
echo "  $REPO/BluePad32_LPF2/BluePad32_LPF2.ino"
echo ""
echo "arduino-cli upload \\"
echo "  --fqbn esp32-bluepad32:esp32:nodemcu-32s \\"
echo "  --port $PORT \\"
echo "  $REPO/BluePad32_LPF2/BluePad32_LPF2.ino"
echo ""
echo "=== 설정 완료! ==="
echo "다음 단계:"
echo "1. code.pybricks.com 접속"
echo "2. bluepad.py, main.py 업로드"
echo "3. LPF2 케이블 연결 (Port C)"
echo "4. main.py 실행"
echo "5. PS5: Create + PS 버튼 5초 동시 누르기"
