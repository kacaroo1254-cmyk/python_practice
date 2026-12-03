import csv
import time
import cv2
from ultralytics import YOLO

URL = "http://YOUR_ESP32_IP/stream"
model = YOLO("yolo26n-pose.pt")


def predict_pose(frame):
    """사진 한 장에서 사람의 17점을 찾아 결과를 돌려준다"""
    return model.predict(frame, conf=0.25, verbose=False)[0]


def is_hand_raised(result):
    """손목이 어깨보다 위면 True, 사람이 없거나 아니면 False"""
    if len(result.keypoints.xy) == 0:
        return False
    p = result.keypoints.xy[0]     # 첫 번째 사람의 17점 좌표
    c = result.keypoints.conf[0]   # 점마다 모델이 매긴 신뢰도
    left_up = c[9] > 0.5 and p[9][1] < p[5][1]
    right_up = c[10] > 0.5 and p[10][1] < p[6][1]
    return bool(left_up or right_up)


def save_event(raised):
    """시각·카메라·판정을 events.csv 에 한 줄 추가한다"""
    with open("events.csv", "a", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerow([time.strftime("%H:%M:%S"), "cam1", raised])


def show(result):
    """뼈대가 그려진 화면을 띄우고, ESC 가 눌렸으면 True"""
    cv2.imshow("D45", result.plot())
    return cv2.waitKey(1) == 27


def main():
    before = False
    cap = cv2.VideoCapture(URL)
    while True:
        success, frame = cap.read()
        if not success:
            break
        result = predict_pose(frame)
        raised = is_hand_raised(result)
        if raised != before:
            save_event(raised)
            print("손 듦" if raised else "손 내림")
            before = raised
        if show(result):
            break
    cap.release()
    cv2.destroyAllWindows()


main()