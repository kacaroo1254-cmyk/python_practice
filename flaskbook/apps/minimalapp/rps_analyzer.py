from __future__ import annotations

import urllib.request
from math import hypot
from pathlib import Path

import mediapipe as mp
import numpy as np
from PIL import Image, ImageDraw

MODEL_PATH = Path(__file__).with_name("hand_landmarker.task")
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/1/hand_landmarker.task"
)
CONNECTIONS = mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS


def _ensure_model() -> None:
    if MODEL_PATH.exists():
        return
    temporary_path = MODEL_PATH.with_suffix(".download")
    try:
        urllib.request.urlretrieve(MODEL_URL, temporary_path)
        temporary_path.replace(MODEL_PATH)
    except OSError as exc:
        temporary_path.unlink(missing_ok=True)
        raise RuntimeError(
            "MediaPipe 손 모델을 다운로드할 수 없습니다. 인터넷 연결을 확인한 뒤 다시 시도해 주세요."
        ) from exc


def _classify(landmarks) -> tuple[str, str]:
    """손바닥 방향에 덜 민감하도록 손가락 뿌리에서 끝/관절까지의 거리로 구분한다."""
    fingers = ((5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20))
    extended = []
    for base_index, pip_index, tip_index in fingers:
        base = landmarks[base_index]
        pip = landmarks[pip_index]
        tip = landmarks[tip_index]
        pip_distance = hypot(pip.x - base.x, pip.y - base.y)
        tip_distance = hypot(tip.x - base.x, tip.y - base.y)
        extended.append(tip_distance > pip_distance * 1.7)
    if extended == [True, True, False, False]:
        return "가위", "검지와 중지가 펴져 있어 가위로 판단했습니다."
    if all(extended):
        return "보", "네 손가락이 펴져 있어 보로 판단했습니다."
    if not any(extended):
        return "바위", "네 손가락이 접혀 있어 바위로 판단했습니다."
    return "판별하기 어려움", "가위·바위·보의 손 모양이 뚜렷하게 보이도록 다시 올려 주세요."


def analyze_image(image: Image.Image) -> dict:
    _ensure_model()
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(image))
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=mp.tasks.vision.RunningMode.IMAGE,
        num_hands=1,
    )
    with mp.tasks.vision.HandLandmarker.create_from_options(options) as landmarker:
        detection = landmarker.detect(mp_image)

    annotated = image.copy()
    draw = ImageDraw.Draw(annotated)
    label = "손을 찾지 못했습니다"
    detail = "손이 잘 보이는 이미지로 다시 시도해 주세요."
    if detection.hand_landmarks:
        points = detection.hand_landmarks[0]
        label, detail = _classify(points)
        width, height = annotated.size
        pixel_points = [(int(point.x * width), int(point.y * height)) for point in points]
        for connection in CONNECTIONS:
            draw.line(
                (pixel_points[connection.start], pixel_points[connection.end]),
                fill=(31, 190, 145),
                width=max(3, width // 300),
            )
        radius = max(4, width // 180)
        for x, y in pixel_points:
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=(255, 212, 71))

    return {"label": label, "detail": detail, "image": annotated}
