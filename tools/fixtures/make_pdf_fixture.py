"""Generate the inert, two-page native PDF viewer fixture (host-only ReportLab)."""
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

target = Path(__file__).with_name("data") / "native-viewer.pdf"
target.parent.mkdir(exist_ok=True)
pdf = Canvas(str(target), pagesize=(612, 792), invariant=True, pageCompression=0)
pdf.setTitle("VOID HORIZON PDF fixture")
pdf.setAuthor("VOID HORIZON tests")
for page, color in ((1, "#0ff09e"), (2, "#21d4ed")):
    pdf.setFillColor(HexColor(color))
    pdf.rect(72, 560, 468, 90, fill=1, stroke=0)
    pdf.setFillColor(HexColor("#05080b"))
    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawString(72, 704, f"PDF page {page}")
    pdf.setFont("Helvetica", 14)
    pdf.drawString(72, 520, "VOID HORIZON native viewer fixture")
    pdf.drawString(72, 490, "zephyr searchable text - no external resources")
    pdf.drawString(72, 450, "Open fixture link")
    pdf.linkURL("http://localhost:8711/history/page.html?run=pdf-link-target",
                (72, 445, 240, 470), relative=0)
    pdf.showPage()
pdf.save()
print(f"Generated {target.name}: {target.stat().st_size} bytes, two pages")
