from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import io
from datetime import datetime

def generate_certificate(stats: dict, audit_hash: str) -> bytes:
    """
    Generates a PDF Compliance Certificate.
    
    Args:
        stats (dict): Dictionary containing stats like total_rows, risk_score, etc.
        audit_hash (str): The SHA-256 hash of the audit log/data.
        
    Returns:
        bytes: The PDF content as bytes.
    """
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Draw Header
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 50, "Section 348 Compliance Report")
    
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 70, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Draw Separator
    c.line(50, height - 80, width - 50, height - 80)
    
    # Draw Stats
    y_position = height - 120
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y_position, "Audit Summary")
    y_position -= 30
    
    c.setFont("Helvetica", 14)
    for key, value in stats.items():
        # Format key for display (e.g., "total_rows" -> "Total Rows")
        display_key = key.replace("_", " ").title()
        c.drawString(50, y_position, f"{display_key}: {value}")
        y_position -= 25
        
    # Draw Seal
    y_position -= 50
    c.setStrokeColor(colors.green)
    c.setFillColor(colors.lightgreen)
    c.circle(width - 100, y_position, 40, fill=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(width - 100, y_position, "Verified by")
    c.drawCentredString(width - 100, y_position - 12, "Molian")
    
    # Draw Hash
    c.setFont("Helvetica", 10)
    c.drawString(50, 100, "SHA-256 Audit Hash:")
    c.setFont("Courier", 10)
    c.drawString(50, 85, audit_hash)
    
    # Footer
    c.setFont("Helvetica-Oblique", 8)
    c.drawCentredString(width / 2, 30, "This document is electronically generated and is valid without signature.")
    
    c.showPage()
    c.save()
    
    buffer.seek(0)
    return buffer.getvalue()
