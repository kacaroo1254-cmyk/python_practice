import csv, time, cv2
from ultralytics import YOLO

URL = "http://192.168.1.192:8080/video"
model = YOLO("yolo26n-pose.pt")

def save_event(raised):
    with open("events.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([time.strftime("%H:%M:%S"), "cam1", raised])

before = 0
cap = cv2.VideoCapture(URL)
while True:
    success, frame = cap.read()
    if not success:
        break
    result = model.predict(frame, conf=0.25, verbose=False)[0]
    raised = False
    if len(result.keypoints.xy) > 0:
        p = result.keypoints.xy[0]          # 첫 번째 사람의 17점 좌표
        c = result.keypoints.conf[0]        # 점마다 모델이 매긴 신뢰도
        # 9번 왼손목, 5번 왼어깨, 10번 오른손목, 6번 오른어깨, 화면은 아래로 갈수록 y값이 커져서 손목 y가 작으면 위다.
        left_up = c[9] > 0.5 and p[9][1] < p[5][1]
        right_up = c[10] > 0.5 and p[10][1] < p[6][1]
        if left_up and right_up:
            raised = 2
        elif left_up or right_up:
            raised = 1
        elif not left_up and not right_up:
            raised = 0
    if raised != before:
        save_event(raised)
        if raised == 2:
            print("두 손 듦")
        elif raised == 1:
            print("한 손 듦")
        elif raised == 0:
            print("손 내 림")
        before = raised
    cv2.imshow("D46", result.plot())
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()