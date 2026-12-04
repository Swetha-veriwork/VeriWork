from pypdf import PdfReader, PdfWriter

reader = PdfReader("data/sample2.pdf")
writer = PdfWriter()
for page in reader.pages:
    writer.add_page(page)
writer.add_metadata({
    "/Producer": "iLovePDF",
    "/CreationDate": "D:20261001090000+05'30'",
    "/ModDate": "D:20261130100000+05'30'",
})
with open("data/sample4.pdf", "wb") as f:
    writer.write(f)
print("Created data/sample4.pdf")