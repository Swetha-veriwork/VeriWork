import sys
import re
import joblib
import pdfplumber
import pytesseract
from datetime import datetime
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
    ("Asks to chat on WhatsApp/Telegram", 1, ["whatsapp", "telegram"]),
]
EDITORS = ["ilovepdf", "smallpdf", "sejda", "canva", "photoshop", "gimp", "pdfescape", "pdf24"]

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

def parse_date(s):
    try:
        return datetime.strptime(s[2:16], "%Y%m%d%H%M%S")
    except Exception:
        return None

def check_metadata(path):
    points, reasons = 0, []
    if path.lower().endswith(".pdf"):
        with pdfplumber.open(path) as pdf:
            meta = pdf.metadata or {}
        if not meta:
            return 1, ["Metadata missing (may have been removed)"]
        software = (str(meta.get("Producer", "")) + " " + str(meta.get("Creator", ""))).lower()
        created = parse_date(str(meta.get("CreationDate", "")))
        modified = parse_date(str(meta.get("ModDate", "")))
    else:
        software = str(Image.open(path).getexif().get(305, "")).lower()
        created = modified = None
    hits = [e for e in EDITORS if e in software]
    if hits:
        points += 2
        reasons.append("Made or edited with an online/image editing tool (" + ", ".join(hits) + ")")
    if created and modified and (modified - created).days >= 1:
        points += 2
        reasons.append("File was modified " + str((modified - created).days) + " day(s) after creation")
    return points, reasons

path = sys.argv[1]
raw = read_text(path)
print("EXTRACTED TEXT:")
print(raw)

svm = joblib.load("models/svm_model.pkl")
tfidf = joblib.load("models/tfidf.pkl")
ml_fake = svm.predict(tfidf.transform([clean(raw)]))[0] == 1

points, reasons = run_rules(raw)
if ml_fake:
    points += 3
    reasons.append("ML model flagged the wording as suspicious")
mp, mr = check_metadata(path)
points += mp
reasons += mr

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