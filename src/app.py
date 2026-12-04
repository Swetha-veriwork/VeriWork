import os
import sys
import subprocess
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from document_extractor import extract_text

app = Flask(__name__)

PROJECT_FOLDER = os.path.dirname(app.root_path)
UPLOAD_FOLDER = os.path.join(app.root_path, "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    if "document" not in request.files:
        return "No document selected"

    file = request.files["document"]
    document_type = request.form.get("document_type")

    if file.filename == "":
        return "Please select a document"

    filename = secure_filename(file.filename)
    extension = filename.rsplit(".", 1)[-1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return "Unsupported file format"

    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    if extension == "pdf":
        extracted_text = extract_text(filepath)
    else:
        import pytesseract
        from PIL import Image

        pytesseract.pytesseract.tesseract_cmd = (
            r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        )
        extracted_text = pytesseract.image_to_string(
            Image.open(filepath)
        )

    analysis = subprocess.run(
        [
            sys.executable,
            os.path.join(app.root_path, "analyze_v2.py"),
            filepath
        ],
        capture_output=True,
        text=True,
        cwd=PROJECT_FOLDER
    )

    analysis_output = analysis.stdout

    if analysis.returncode != 0:
        analysis_output = "Analysis error:\n" + analysis.stderr

    return render_template(
        "result.html",
        document_type=document_type,
        extracted_text=extracted_text,
        analysis_output=analysis_output
    )


if __name__ == "__main__":
    app.run(debug=True)