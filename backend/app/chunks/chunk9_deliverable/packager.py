import zipfile
import io
import json
from datetime import datetime

def create_compliance_packet(tally_json: dict, audit_log: list, pdf_bytes: bytes) -> bytes:
    """
    Creates a ZIP packet containing the Tally JSON, Audit Log, and PDF Certificate.
    
    Args:
        tally_json (dict): The generated Tally JSON data.
        audit_log (list): The session audit log.
        pdf_bytes (bytes): The generated PDF certificate.
        
    Returns:
        bytes: The ZIP file content as bytes.
    """
    zip_buffer = io.BytesIO()
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f"Compliance_Packet_{timestamp}.zip"
    
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        # Add Tally JSON
        zip_file.writestr("tally_output.json", json.dumps(tally_json, indent=2))
        
        # Add Audit Log
        zip_file.writestr("audit_log.json", json.dumps(audit_log, indent=2))
        
        # Add PDF Certificate
        zip_file.writestr("compliance_certificate.pdf", pdf_bytes)
        
    zip_buffer.seek(0)
    return zip_buffer.getvalue()
