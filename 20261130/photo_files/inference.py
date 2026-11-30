import os

import cv2
from ultralytics import YOLO


def discover_images(photo_dir):
    """사진 폴더에서 이미지 파일 이름을 찾아 정렬해 돌려줍니다."""
    if not os.path.isdir(photo_dir):
        return []

    photo_names = sorted(
        name
        for name in os.listdir(photo_dir)
        if name.lower().endswith((".jpg", ".jpeg", ".png"))
    )
    return photo_names


def create_run_dir(results_root):
    """이전 결과를 덮어쓰지 않도록 새 실행 폴더를 만듭니다."""
    run_number = 1
    while os.path.exists(os.path.join(results_root, f"run_{run_number:02d}")):
        run_number += 1

    run_dir = os.path.join(results_root, f"run_{run_number:02d}")
    os.makedirs(run_dir)
    return run_dir


def process_one_photo(photo_number, photo_name, photo_path, models, run_dir):
    """사진 한 장을 두 모델에 적용하고 모델별 결과 그림을 저장합니다."""
    found = {}
    print(f"{photo_number:02d}", photo_name, end=" | ")

    for label, model in models:
        result = model.predict(photo_path, conf=0.25, verbose=False)[0]
        scores = [float(box.conf) for box in result.boxes]
        found[label] = bool(scores)

        output = os.path.join(run_dir, f"{label}_{photo_number:02d}.jpg")
        if not cv2.imwrite(output, result.plot()):
            raise OSError(f"결과 그림을 저장하지 못했습니다: {output}")

        highest_score = max(scores, default=0)
        print(
            f"{label} {len(scores)}개 최고 {highest_score:.2f}",
            end=" | ",
        )

    print()
    return found


def main():
    """스크립트 폴더의 사진을 반복 처리하고 탐지 사진 수를 요약합니다."""
    # D38에서 익힌 방식대로 실행 파일이 있는 d40_photo 폴더를 기준으로 합니다.
    here = os.path.dirname(os.path.abspath(__file__))
    os.chdir(here)

    photo_dir = "test_images"
    photo_names = discover_images(photo_dir)
    if not photo_names:
        raise FileNotFoundError(
            "test_images 폴더가 없거나 JPG, JPEG, PNG 사진이 없습니다."
        )

    # 모델 파일이 없으면 YOLO를 열기 전에 파일명을 알려 줍니다.
    model_files = [("base", "yolo26n.pt"), ("mine", "best.pt")]
    for label, model_path in model_files:
        if not os.path.isfile(model_path):
            raise FileNotFoundError(f"{label} 모델 파일이 없습니다: {model_path}")

    models = [(label, YOLO(model_path)) for label, model_path in model_files]
    run_dir = create_run_dir("results")
    found = {"base": 0, "mine": 0}

    # 사진별 처리 결과를 base/mine 탐지 사진 수에 누적합니다.
    for photo_number, photo_name in enumerate(photo_names, start=1):
        photo_path = os.path.join(photo_dir, photo_name)
        one_photo_found = process_one_photo(
            photo_number,
            photo_name,
            photo_path,
            models,
            run_dir,
        )
        for label in found:
            found[label] += one_photo_found[label]

    total_photos = len(photo_names)
    print(
        "총 찾은 사진:",
        f"기본 모델 {found['base']}/{total_photos}장, "
        f"내 모델 {found['mine']}/{total_photos}장",
    )
    print("결과 폴더:", run_dir)


if name == "__main__":
    main()