from fastapi import APIRouter, UploadFile, File, HTTPException, Body
from fastapi.responses import JSONResponse, StreamingResponse
import io
import pandas as pd
from typing import List, Dict, Any
from datetime import datetime, timezone
from dotenv import load_dotenv
import os

# Load env vars immediately to ensure engines get the API Key
load_dotenv()

# Import chunks
from app.chunks.chunk1_smart_map.engine import IngestionEngine
from app.chunks.chunk2_compliance.validator import ComplianceValidator
from app.chunks.chunk3_export.generator import TallyGenerator
from app.chunks.chunk4_security.sanitizer import sanitize_filename, validate_file_size
from app.chunks.chunk7_tds.tds_engine import TDSEngine
from app.chunks.chunk8_audit.audit_log import AuditLogger, AuditEntry
from app.chunks.chunk9_deliverable import pdf_gen, packager
from app.chunks.chunk10_vision.vision_engine import VisionEngine

router = APIRouter()

# Initialize engines
smart_map = IngestionEngine()
compliance = ComplianceValidator()
generator = TallyGenerator()
tds_engine = TDSEngine()
audit_logger = AuditLogger()
vision_engine = VisionEngine()

@router.post("/scan-file")
async def scan_file(file: UploadFile = File(...)):
    # 1. Security Checks
    clean_filename = sanitize_filename(file.filename)
    content = await file.read()
    validate_file_size(len(content))
    
    try:
        preview = []
        df = pd.DataFrame()
        
        # Determine File Type & Process
        content_type = file.content_type
        if content_type in ["application/pdf", "image/jpeg", "image/png", "image/webp"]:
            # Case A: Vision Engine
            vision_data = vision_engine.extract_from_image(content, content_type)
            
            # Normalize vision data to expected format
            if 'preview_data' in vision_data:
                raw_data = vision_data['preview_data']
            else:
                raw_data = [vision_data]
                
            # Convert to DataFrame for standard processing
            df = pd.DataFrame(raw_data)
            
            # Map vision keys to standard keys if needed (Vision usually returns good keys)
            # Ensure 'narration' exists
            if 'narration' not in df.columns:
                df['narration'] = "Imported from Image"
                
        else:
            # Case B: Excel/CSV (Smart Map)
            file_stream = io.BytesIO(content)
            df = smart_map.ingest_file(file_stream, filename=clean_filename)
        
        # 3. Chunk 2: Compliance (Validate)
        errors = compliance.validate(df)
        
        # 4. Chunk 7: TDS Intelligence
        if 'narration' in df.columns:
            narrations = df['narration'].fillna("").astype(str).tolist()
            tds_predictions = tds_engine.predict_tds_batch(narrations)
        else:
            # Should be handled by engine.py, but double safety
            narrations = [""] * len(df)
            tds_predictions = [{'section': 'NA', 'confidence': 0.0} for _ in range(len(df))]
        df['tds_section'] = [p.get('section', 'NA') for p in tds_predictions]
        tds_data = df.apply(lambda row: tds_engine.calculate_tds(row), axis=1, result_type='expand')
        df = pd.concat([df, tds_data], axis=1)
        df['is_tds_locked'] = False
        
        # Preview Data
        preview = df.fillna("").to_dict(orient='records')
        
        # Log Event
        audit_logger.log_event(AuditEntry(
            timestamp=datetime.now(timezone.utc).isoformat(),
            event_type="AUTO_CLASSIFY",
            new_value=f"Processed {len(df)} rows from {clean_filename}"
        ))
        
        return {
            "filename": clean_filename,
            "risk_score": "CRITICAL" if errors else "SAFE",
            "total_errors": len(errors),
            "errors": errors,
            "preview_data": preview,
            "tally_json": None
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=400, content={"detail": str(e)})

@router.post("/generate-tally")
async def generate_tally(data: List[Dict[str, Any]] = Body(...)):
    try:
        # 1. Calculate Hash of Input Data
        data_hash = audit_logger.calculate_hash(data)
        
        # 2. Log Export Event
        audit_logger.log_event(AuditEntry(
            timestamp=datetime.now(timezone.utc).isoformat(),
            event_type="EXPORT",
            new_value=f"Exported {len(data)} rows. Hash: {data_hash}"
        ))
        
        # 3. Generate Tally JSON
        df = pd.DataFrame(data)
        tally_json = generator.generate_json(df)
        
        # 4. Inject Hash into Tally JSON (Last Voucher Narration)
        if tally_json.get('Voucher'):
            last_voucher = tally_json['Voucher'][-1]
            original_narration = last_voucher.get('Narration', '')
            last_voucher['Narration'] = f"{original_narration} | Data Integrity Hash: {data_hash[:10]}... Verified by Molian."
        
        # 5. Generate PDF Certificate
        stats = {
            "total_rows": len(data),
            "risk_score": "LOW", # Placeholder logic
            "tds_deducted": "₹0"
        }
        if 'tds_amount' in df.columns:
             total_tds = pd.to_numeric(df['tds_amount'], errors='coerce').sum()
             stats['tds_deducted'] = f"₹{total_tds:,.2f}"

        pdf_bytes = pdf_gen.generate_certificate(stats, data_hash)

        # 6. Retrieve Session Audit Log
        session_logs = audit_logger.get_logs()
        
        # 7. Create Compliance Packet
        zip_bytes = packager.create_compliance_packet(tally_json, session_logs, pdf_bytes)
        
        # 8. Return StreamingResponse
        return StreamingResponse(
            io.BytesIO(zip_bytes),
            media_type="application/zip",
            headers={"Content-Disposition": f"attachment; filename=Compliance_Packet.zip"}
        )

    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        print(error_msg) # Print to console
        
        # Log to file for inspection
        with open("backend_error.log", "a") as f:
            f.write(f"\n[{datetime.now()}] ERROR in /generate-tally:\n")
            f.write(error_msg)
            f.write("-" * 40 + "\n")
            
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
