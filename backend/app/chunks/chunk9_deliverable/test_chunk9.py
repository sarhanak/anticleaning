import sys
import os
import io
import zipfile
import json

# Add the current directory to sys.path to allow imports
sys.path.append(os.getcwd())

from backend.app.chunks.chunk9_deliverable.pdf_gen import generate_certificate
from backend.app.chunks.chunk9_deliverable.packager import create_compliance_packet

def test_pdf_generation():
    print("Testing PDF Generation...")
    stats = {
        "total_rows": 500,
        "risk_score": "LOW",
        "tds_deducted": "₹15,000"
    }
    audit_hash = "a1b2c3d4e5f67890" * 4
    
    pdf_bytes = generate_certificate(stats, audit_hash)
    
    if not pdf_bytes.startswith(b"%PDF"):
        print("FAIL: PDF does not start with %PDF")
        return False
        
    print("PASS: PDF generated successfully.")
    return True

def test_zip_packaging():
    print("Testing ZIP Packaging...")
    tally_json = {"Voucher": [{"Narration": "Test"}]}
    audit_log = [{"event": "test"}]
    pdf_bytes = b"%PDF-1.4 mock pdf content"
    
    zip_bytes = create_compliance_packet(tally_json, audit_log, pdf_bytes)
    
    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
            names = z.namelist()
            print(f"ZIP Contents: {names}")
            
            if "tally_output.json" not in names:
                print("FAIL: tally_output.json missing")
                return False
            if "audit_log.json" not in names:
                print("FAIL: audit_log.json missing")
                return False
            if "compliance_certificate.pdf" not in names:
                print("FAIL: compliance_certificate.pdf missing")
                return False
                
            # Verify content
            if json.loads(z.read("tally_output.json")) != tally_json:
                print("FAIL: tally_output.json content mismatch")
                return False
                
    except zipfile.BadZipFile:
        print("FAIL: Invalid ZIP file")
        return False
        
    print("PASS: ZIP packaged successfully.")
    return True

if __name__ == "__main__":
    if test_pdf_generation() and test_zip_packaging():
        print("\nALL TESTS PASSED")
        sys.exit(0)
    else:
        print("\nTESTS FAILED")
        sys.exit(1)
