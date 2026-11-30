import sys
import re
import joblib
import pdfplumber
import pytesseract
from PIL import Image
from nltk.corpus import stopwords

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
stop = set(stopwords.words("english"))

def read_text(path):
    if path.lower().endswith(".pdf"):
        with pdfplumber.open(path) as pdf:
            return " ".join((p.extract_text() or "") for p in pdf.pages)
    return pytesseract.image_to_string(Image.open(path))

def clean(text):
    text = text.lower().replace("&amp;", " ")
    text = re.sub(r"[^a-z\s]", " ", text)
    return " ".join(w for w in text.split() if w not in stop)

path = sys.argv[1]
raw = read_text(path)
print("EXTRACTED TEXT:")
print(raw)

svm = joblib.load("models/svm_model.pkl")
tfidf = joblib.load("models/tfidf.pkl")
vec = tfidf.transform([clean(raw)])
score = svm.decision_function(vec)[0]
label = "LIKELY FAKE" if svm.predict(vec)[0] == 1 else "LIKELY GENUINE"
print("PREDICTION:", label, "| score:", round(float(score), 2))