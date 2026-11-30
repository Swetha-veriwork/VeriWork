import sys
import re
import joblib
import pdfplumber
import pytesseract
from PIL import Image
from nltk.corpus import stopwords

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
stop = set(stopwords.words("english"))

RULES = [
    ("Asks for payment or fee", 3,
     ["registration fee", "security deposit", "processing fee", "training fee",
      "refundable", "pay rs", "pay inr", "deposit", "payment", "fee"]),
    ("Creates urgency", 1,
     ["urgent", "urgently", "immediately", "within 24 hours", "last chance", "limited slots"]),
    ("Free email domain used", 1,
     ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com"]),
    ("Asks to chat on WhatsApp/Telegram", 1,
     ["whatsapp", "telegram"]),
]

def read_text(path):
    if path.lower().endswith(".pdf"):
        with pdfplumber.open(path) as pdf:
            return " ".join((p.extract_text() or "") for p in pdf.pages)
    return pytesseract.image_to_string(Image.open(path))

def clean(text):
    text = text.lower().replace("&amp;", " ")
    text = re.sub(r"[^a-z\s]", " ", text)
    return " ".join(w for w in text.split() if w not in stop)

def run_rules(text):
    t = text.lower()
    points, reasons = 0, []
    for name, weight, words in RULES:
        hits = [w for w in words if re.search(r"\b" + re.escape(w), t)]
        if hits:
            points += weight
            reasons.append(f"{name} ({', '.join(hits)})")
    return points, reasons

path = sys.argv[1]
raw = read_text(path)
print("EXTRACTED TEXT:")
print(raw)

svm = joblib.load("models/svm_model.pkl")
tfidf = joblib.load("models/tfidf.pkl")
vec = tfidf.transform([clean(raw)])
ml_fake = svm.predict(vec)[0] == 1

points, reasons = run_rules(raw)
if ml_fake:
    points += 3
    reasons.append("ML model flagged the wording as suspicious")

if points >= 3:
    verdict = "RED - LIKELY FAKE"
elif points >= 1:
    verdict = "AMBER - SUSPICIOUS, VERIFY BEFORE PROCEEDING"
else:
    verdict = "GREEN - LIKELY GENUINE"

print("\nRISK SCORE:", points)
print("VERDICT:", verdict)
print("REASONS:")
for r in reasons:
    print(" -", r)
if not reasons:
    print(" - No warning signs found")
print("\nNote: this is a screening result. Confirm with the company directly.")