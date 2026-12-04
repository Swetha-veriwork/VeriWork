import qrcode
from PIL import Image, ImageDraw, ImageFont

img = Image.new("RGB", (1000, 700), "white")
d = ImageDraw.Draw(img)
big = ImageFont.load_default(size=40)
mid = ImageFont.load_default(size=26)

d.text((250, 50), "CERTIFICATE OF INTERNSHIP", fill="black", font=big)
d.text((60, 160), "This is to certify that Ravi Kumar completed an internship", fill="black", font=mid)
d.text((60, 200), "as Marketing Intern at ABC Pvt Ltd from 01-06-2026 to 31-07-2026.", fill="black", font=mid)
d.text((60, 280), "Certificate ID: ABC-INT-2026-0142", fill="black", font=mid)
d.text((60, 320), "Issued on: 05-08-2026", fill="black", font=mid)
d.text((60, 360), "Verify at: www.abcpvtltd.com/verify", fill="black", font=mid)
d.text((60, 560), "Signed: Priya Sharma, HR Manager", fill="black", font=mid)
qr = qrcode.make("https://www.abcpvtltd.com/verify/ABC-INT-2026-0142").get_image().convert("RGB").resize((200, 200))
img.paste(qr, (740, 440))
img.save("data/cert1.png")
print("Created data/cert1.png")