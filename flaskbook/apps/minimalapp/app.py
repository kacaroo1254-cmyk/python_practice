from __future__ import annotations

import base64
import io
from pathlib import Path

from flask import Flask, render_template, request
from PIL import Image
from werkzeug.utils import secure_filename

from rps_analyzer import analyze_image

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        uploaded = request.files.get("image")
        if not uploaded or not uploaded.filename:
            error = "분석할 이미지 파일을 선택해 주세요."
        elif Path(secure_filename(uploaded.filename)).suffix.lower() not in ALLOWED_EXTENSIONS:
            error = "JPG, PNG, WEBP 이미지 파일만 올릴 수 있습니다."
        else:
            try:
                image = Image.open(uploaded.stream).convert("RGB")
                if image.width * image.height > 20_000_000:
                    raise ValueError("이미지 크기는 2,000만 픽셀 이하로 올려 주세요.")
                result = analyze_image(image)
                output = io.BytesIO()
                result["image"].save(output, format="JPEG", quality=90)
                result["image_data"] = base64.b64encode(output.getvalue()).decode("ascii")
            except ValueError as exc:
                error = str(exc)
            except OSError:
                error = "이미지를 읽을 수 없습니다. 파일 형식과 내용을 확인해 주세요."
            except RuntimeError as exc:
                error = str(exc)

    return render_template("index.html", result=result, error=error)


@app.errorhandler(413)
def file_too_large(_error):
    return render_template("index.html", result=None, error="이미지 파일은 8MB 이하로 올려 주세요."), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
