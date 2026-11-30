import sys
import re
import cv2
import pytesseract
from datetime import datetime
from urllib.parse import urlparse
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

path = sys.argv[1]
text = pytesseract.image_to_string(Image.open(path))
print("EXTRACTED TEXT:")
print(text)

points, reasons, passed = 0, [], []

# 1. Certificate ID
m = re.search(r"(?:certificate\s*(?:id|no)[:\s]*)([A-Z0-9\-]{6,})", text, re.I)
cert_id = m.group(1).strip() if m else None
if cert_id:
    passed.append("Certificate ID found: " + cert_id)
else:
    points += 2
    reasons.append("No certificate ID found")

# 2. QR code
qr_data, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(path))
qr_domain = None
if qr_data:
    passed.append("QR code found: " + qr_data)
    qr_domain = urlparse(qr_data).netloc.lower().replace("www.", "")
    if cert_id and cert_id.lower() not in qr_data.lower():
        points += 3
        reasons.append("QR code does not contain the printed certificate ID")
else:
    points += 1
    reasons.append("No readable QR code found")

# 3. Domain consistency
d = re.search(r"(?:verify at|website)[:\s]*(?:https?://)?(?:www\.)?([a-z0-9\.\-]+\.[a-z]{2,})", text, re.I)
printed_domain = d.group(1).lower() if d else None
if printed_domain and qr_domain:
    if printed_domain == qr_domain:
        passed.append("Printed website matches QR domain: " + qr_domain)
    else:
        points += 3
        reasons.append("Printed website (" + printed_domain + ") differs from QR domain (" + qr_domain + ")")

# 4. Dates
dates = []
for s in re.findall(r"\b\d{2}-\d{2}-\d{4}\b", text):
    try:
        dates.append(datetime.strptime(s, "%d-%m-%Y"))
    except ValueError:
        points += 1
        reasons.append("Invalid date found: " + s)
if len(dates) >= 3:
    start, end, issued = dates[0], dates[1], dates[2]
    if end < start:
        points += 3
        reasons.append("End date is before start date")
    elif issued < end:
        points += 2
        reasons.append("Certificate issued before internship ended")
    else:
        passed.append("Dates are consistent")
else:
    points += 1
    reasons.append("Could not find start, end and issue dates")

# 5. Signatory
if re.search(r"signed[:\s]+\S+", text, re.I):
    passed.append("Signatory present")
else:
    points += 1
    reasons.append("No signatory found")

if points >= 3:
    verdict = "RED - LIKELY FAKE"
elif points >= 1:
    verdict = "AMBER - VERIFY WITH ISSUER"
else:
    verdict = "GREEN - NO WARNING SIGNS FOUND"

print("\nCERTIFICATE RISK SCORE:", points)
print("VERDICT:", verdict)
print("CHECKS PASSED:")
for p in passed:
    print(" +", p)
print("WARNINGS:")
for r in reasons:
    print(" -", r)
if not reasons:
    print(" - None")
print("\nNote: passing these checks does not prove the certificate is genuine.")
print("Confirm with the issuing company using their official contact details.")