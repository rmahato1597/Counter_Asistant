from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def generate_invoice_pdf(sale_id, items, total, gst_total, customer=None, filename="invoice.pdf"):
    c = canvas.Canvas(filename, pagesize=A4)
    c.drawString(100, 800, f"Invoice No: {sale_id}")
    c.drawString(100, 780, f"Customer: {customer if customer else 'Walk-in'}")
    c.drawString(100, 760, "Items:")
    y = 740
    for item in items:
        c.drawString(100, y, f"{item['name']} x {item['qty']} @ {item['rate']} = {item['qty']*item['rate']}")
        y -= 20
    c.drawString(100, y-20, f"GST Total: {gst_total}")
    c.drawString(100, y-40, f"Grand Total: {total}")
    c.save()
