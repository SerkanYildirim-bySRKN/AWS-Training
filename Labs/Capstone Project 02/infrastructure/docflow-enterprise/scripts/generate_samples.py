"""Generate synthetic fixtures. Pillow is optional for the PNG; PDF uses the standard library."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1] / "samples"
ROOT.mkdir(exist_ok=True)
PAGES = [
    ["DOCFLOW ENTERPRISE", "SYNTHETIC PURCHASE ORDER", "Document reference: DF-SYNTH-001",
     "Customer: Example Test Company", "Item: Cloud architecture review", "Total: USD 125.00"],
    ["DOCFLOW ENTERPRISE - PAGE 2", "SYNTHETIC ARCHIVE RECORD", "Archive reference: TEST-2026",
     "No real customer or financial information.", "End of synthetic document."]]
objects = [
    b"<< /Type /Catalog /Pages 2 0 R >>",
    b"<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >>",
    b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 6 0 R >>",
    b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 7 0 R >>",
    b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
for lines in PAGES:
    content = "BT\n/F1 20 Tf\n50 730 Td\n" + "\n".join(("0 -40 Td\n" if i else "")+f"({line}) Tj" for i,line in enumerate(lines)) + "\nET\n"
    raw = content.encode()
    objects.append(f"<< /Length {len(raw)} >>\nstream\n".encode()+raw+b"endstream")
pdf = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"
offsets = [0]
for i,obj in enumerate(objects,1):
    offsets.append(len(pdf))
    pdf += f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
xref = len(pdf)
pdf += f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode()
for offset in offsets[1:]:
    pdf += f"{offset:010d} 00000 n \n".encode()
pdf += f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
(ROOT/"synthetic-purchase-order.pdf").write_bytes(pdf)
(ROOT/"invalid-document.pdf").write_text("This is deliberately not a PDF. Synthetic negative test.\n")
try:
    from PIL import Image, ImageDraw, ImageFont
    image = Image.new("RGB",(1200,500),"white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("DejaVuSans.ttf",40)
    for i,line in enumerate(["DOCFLOW ENTERPRISE", "SYNTHETIC IMAGE DOCUMENT", "Reference: DF-IMAGE-001", "Approved for TEST ONLY"]):
        draw.text((60,60+i*100),line,fill="black",font=font)
    image.save(ROOT/"synthetic-image.png")
except (ImportError,OSError):
    print("Optional PNG not regenerated (Pillow/DejaVu Sans unavailable).")
