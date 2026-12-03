# 심화 문제: 아래 "원래 코드"를 함수로 나누세요.
# 1) 위쪽 뼈대(def 이름·설명)는 정해져 있습니다. pass 자리에 원래 코드의 해당 줄을 옮겨 채웁니다.
# 2) save_event 는 이미 함수입니다. 그대로 씁니다.
# 3) 다 채우면 맨 아래 반복문을 main() 안으로 옮기고, 마지막 줄에서 main() 을 호출합니다.
# 4) 확인: 손을 올렸다 내렸을 때 events.csv 에 같은 행이 생기면 정답입니다.
import csv
import time
import cv2
from ultralytics import YOLO

URL = "http://YOUR_ESP32_IP/stream"
model = YOLO("yolo26n-pose.pt")

def save_event(state):
    with open("events.csv", "a", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerow([time.strftime("%H:%M:%S"), "cam1", state])


def predict_pose(frame):
    """사진 한 장을 받아 -> 사람의 17점 결과를 돌려준다"""
    return model.predict(frame, conf=0.25, verbose=False)[0]




def is_hand_raised(result):
    """결과를 받아 -> 손을 들었으면 True, 사람이 없거나 아니면 False 를 돌려준다"""
    if len(result.keypoints.xy) > 0:
        p = result.keypoints.xy[0]     # 첫 번째 사람의 17점 좌표
        c = result.keypoints.conf[0]   # 점마다 모델이 매긴 신뢰도
        left_up = c[9] > 0.5 and p[9][1] < p[5][1]  # 왼손목이 왼어깨보다 위
        right_up = c[10] > 0.5 and p[10][1] < p[6][1]  # 오른손목이 오른어깨보다 위
        if left_up and right_up:
            state = "양손"
        elif left_up:
            state = "왼손"
        elif right_up:
            state = "오른손"
    return state


def show(result):
    """결과를 받아 -> 뼈대 화면을 띄우고, ESC 가 눌렸으면 True 를 돌려준다"""
    cv2.imshow("D45", result.plot())
    return cv2.waitKey(1) == 27


def main():
    """사진 읽기부터 기록까지 반복하는 일을 모은다"""

    before = "없음"
    cap = cv2.VideoCapture(URL)

    while True:
        success, frame = cap.read()

        if not success:
            break
        result = predict_pose(frame)
        state = "없음"

        state = is_hand_raised(result)

        if state != before:
            save_event(state)
            print(state)
            before = state
        cv2.imshow("D45", result.plot())

        if show(result):
            break

    cap.release()
    cv2.destroyAllWindows()


