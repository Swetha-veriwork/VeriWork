import sys
import pdfplumber
from PIL import Image
from PIL.ExifTags import TAGS

path = sys.argv[1]
if path.lower().endswith(".pdf"):
    with pdfplumber.open(path) as pdf:
        for k, v in pdf.metadata.items():
            print(k, ":", v)
else:
    img = Image.open(path)
    print("Format:", img.format, "| Size:", img.size)
    exif = img.getexif()
    if not exif:
        print("No EXIF metadata found")
    for tag_id, v in exif.items():
        print(TAGS.get(tag_id, tag_id), ":", v)