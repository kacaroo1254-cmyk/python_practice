
"""30장 사진을 두 YOLO 모델로 처리하는 D40 실행 파일입니다."""

from pathlib import Path
import sys

from ultralytics import YOLO

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parent

if __package__:
    from .inference import process_one_photo
    from .photo_files import create_run_dir, discover_images
else:
    sys.path.insert(0, str(PROJECT_ROOT))
    from photo_files.inference import process_one_photo
    from photo_files.photo_files import create_run_dir, discover_images


def main() -> None:
    """
    사진을 처리하고 콘솔 요약과 결과 파일을 만듭니다.

    Returns:
        None

    File I/O:
        test_images/와 모델 파일을 읽고 results/에 결과 그림을 씁니다.

    Raises:
        FileNotFoundError: 사진 또는 모델 파일이 없는 경우
    """

    photo_names = discover_images(PACKAGE_DIR / "test_images")

    if not photo_names:
        raise FileNotFoundError(
            "test_images 폴더가 없거나 JPG, JPEG, PNG 사진이 없습니다."
        )

    # 가중치 파일이 있는지 YOLO를 불러오기 전에 확인합니다.
    model_files = [
        ("base", PACKAGE_DIR / "yolo26n.pt"),
        ("mine", PACKAGE_DIR / "best.pt"),
    ]

    for label, model_path in model_files:
        if not model_path.is_file():
            raise FileNotFoundError(
                f"{label} 모델 파일이 없습니다: {model_path}"
            )

    models = [
        (label, YOLO(str(model_path)))
        for label, model_path in model_files
    ]

    run_dir = create_run_dir(PACKAGE_DIR / "results")

    found = {"base": 0, "mine": 0}

    # 사진별 결과를 모델별 탐지 사진 수에 누적합니다.
    for photo_number, photo_path in enumerate(photo_names, start=1):

        one_photo_found = process_one_photo(
            photo_number,
            photo_path,
            models,
            run_dir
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


if __name__ == "__main__":
    main()
