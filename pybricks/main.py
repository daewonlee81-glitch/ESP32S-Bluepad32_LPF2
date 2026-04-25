# main.py
# PS5 + Spike Prime 탱크드라이브 제어
# code.pybricks.com 에서 실행
#
# 필수: bluepad.py 가 같은 환경에 업로드되어 있어야 함
#
# 배선:
#   LPF2 케이블 → Spike Prime Port C
#   모터 A: 왼쪽 (COUNTERCLOCKWISE)
#   모터 B: 오른쪽

from pybricks.hubs import PrimeHub
from pybricks.pupdevices import Motor
from pybricks.parameters import Port, Direction
from pybricks.tools import wait
from bluepad import BluePad

hub = PrimeHub()
left_motor  = Motor(Port.A, Direction.COUNTERCLOCKWISE)
right_motor = Motor(Port.B)

# ESP32 LPF2 케이블이 연결된 포트
bp = BluePad(Port.C)

hub.speaker.beep(frequency=440, duration=200)
print("BluePad32 Ready - PS5 컨트롤러를 페어링하세요")
print("페어링: Create버튼 + PS버튼 동시에 5초 누르기")

while True:
    try:
        gp = bp.gamepad()

        # 스틱값 읽기
        ly = gp[1]   # 왼쪽 스틱 Y  (-128 전진 ~ 127 후진)
        rx = gp[2]   # 오른쪽 스틱 X (-128 좌회전 ~ 127 우회전)

        # 탱크 드라이브 믹싱
        # 전진: ly 음수 → 모터 정방향
        # 회전: rx 양수 → 우회전
        L = max(-100, min(100, int((-ly + rx) / 128 * 100)))
        R = max(-100, min(100, int((-ly - rx) / 128 * 100)))

        left_motor.run(L * 9)   # Pybricks 속도: deg/s (900 = 최대)
        right_motor.run(R * 9)

        # 버튼 처리
        btns = gp[4]
        pressed = bp.btns_pressed(btns)

        if 'X' in pressed:      # PS5: X버튼 / Xbox: A버튼
            hub.speaker.beep(frequency=500, duration=100)

        if 'O' in pressed:      # PS5: O버튼 / Xbox: B버튼
            hub.speaker.beep(frequency=800, duration=100)

        if '[]' in pressed:     # PS5: □버튼 / Xbox: X버튼
            left_motor.stop()
            right_motor.stop()

    except Exception as e:
        print("오류:", e)
        left_motor.stop()
        right_motor.stop()

    wait(20)
