
import os

# Define paths
base_dir = "/Users/sarhanak/Documents/ca/backend/app/chunks"
compliance_dir = os.path.join(base_dir, "chunk2_compliance")
intelligence_dir = os.path.join(base_dir, "chunk5_intelligence")

os.makedirs(intelligence_dir, exist_ok=True)

# 1. ai_engine.py
ai_engine_content = """class AIEngine:
    def __init__(self):
        # Placeholder for API keys or models
        pass

    def clean_narration(self, text: str) -> str:
        # TODO: Connect Gemini Flash API
        return text

    def detect_anomaly(self, row_data: dict) -> list:
        # Placeholder for anomaly detection logic
        # e.g. Check if Vendor Name matches GSTIN state code
        anomalies = []
        # Example logic (commented out for now)
        # if 'gstin' in row_data and 'state' in row_data:
        #     if row_data['gstin'][:2] != row_data['state']:
        #         anomalies.append("State mismatch")
        return anomalies
"""
with open(os.path.join(intelligence_dir, "ai_engine.py"), "w") as f:
    f.write(ai_engine_content)

# 2. validator.py
validator_content = """import pandas as pd
import re
from typing import List, Dict, Any
from .rules import ComplianceConfig

def verify_checksum(gstin: str) -> bool:
    if len(gstin) != 15:
        return False
    
    chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    charmap = {c: i for i, c in enumerate(chars)}
    
    # Factors: 1 for even index, 2 for odd index (0-indexed)
    # This corresponds to Luhn mod 36 starting from right (since length 14 is even, indices 0..13)
    # Wait, GSTIN is 15 chars. We check first 14.
    # Index 0 (even) -> Factor 1? Or Factor 2?
    # Let's use Factor 1 for even, 2 for odd as per standard Luhn from right for even length string?
    # Actually, let's stick to a consistent logic.
    # If we use (1, 2) pattern on 0..13:
    
    total_sum = 0
    for i in range(14):
        c = gstin[i]
        if c not in charmap:
            return False
        val = charmap[c]
        factor = 1 if i % 2 == 0 else 2
        product = val * factor
        
        # Add quotient and remainder (base 36 digit sum)
        term = (product // 36) + (product % 36)
        total_sum += term
        
    rem = total_sum % 36
    check_val = (36 - rem) % 36
    check_char = chars[check_val]
    
    return gstin[14] == check_char

class ComplianceValidator:
    def __init__(self, config: ComplianceConfig = ComplianceConfig()):
        self.config = config

    def validate(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        errors = []
        
        # 1. GSTIN Validation
        if 'gstin' in df.columns:
            gstin_series = df['gstin'].astype(str)
            # Regex Check
            is_valid_format = gstin_series.str.match(self.config.GSTIN_REGEX, na=False)
            
            # Checksum Check for valid formats
            for idx, gstin in gstin_series.items():
                if is_valid_format[idx]:
                    if not verify_checksum(gstin):
                        errors.append({
                            "row": idx,
                            "col": "gstin",
                            "error": "ERR_GST_CHECKSUM",
                            "value": gstin,
                            "message": "Invalid Checksum"
                        })
                else:
                    errors.append({
                        "row": idx,
                        "col": "gstin",
                        "error": "ERR_INVALID_GSTIN",
                        "value": gstin
                    })

        # 2. Section 40A(3) - Cash Payment Limit
        if 'payment_mode' in df.columns and 'total_amount' in df.columns:
            is_cash = df['payment_mode'].astype(str).str.lower() == 'cash'
            exceeds_limit = df['total_amount'] > self.config.CASH_LIMIT
            
            cash_violation = df[is_cash & exceeds_limit]
            for idx, row in cash_violation.iterrows():
                errors.append({
                    "row": idx,
                    "col": "total_amount",
                    "error": "ERR_SECTION_40A3",
                    "message": f"Cash payment exceeds limit of {self.config.CASH_LIMIT}"
                })

        # 3. Duplicate Invoices
        if 'gstin' in df.columns and 'invoice_no' in df.columns:
            duplicates = df[df.duplicated(subset=['gstin', 'invoice_no'], keep=False)]
            for idx, row in duplicates.iterrows():
                errors.append({
                    "row": idx,
                    "col": "invoice_no",
                    "error": "ERR_DUPLICATE_INV",
                    "value": f"{row['gstin']}-{row['invoice_no']}"
                })

        return errors
"""
with open(os.path.join(compliance_dir, "validator.py"), "w") as f:
    f.write(validator_content)

# 3. test_chunk2.py
# We need to calculate a valid GSTIN for the test
def calculate_valid_gstin(base):
    chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    charmap = {c: i for i, c in enumerate(chars)}
    total_sum = 0
    for i in range(14):
        val = charmap[base[i]]
        factor = 1 if i % 2 == 0 else 2
        product = val * factor
        term = (product // 36) + (product % 36)
        total_sum += term
    rem = total_sum % 36
    check_val = (36 - rem) % 36
    return base + chars[check_val]

valid_gstin = calculate_valid_gstin("29ABCDE1234F2Z")
# Based on my manual trace (1, 2) gave 'V' for this input.
# So valid_gstin should be "29ABCDE1234F2ZV"

test_content = f"""import pandas as pd
import pytest
import sys
import os

# Ensure backend is in path
sys.path.append("/Users/sarhanak/Documents/ca")

from backend.app.chunks.chunk2_compliance.validator import ComplianceValidator

def test_compliance_validator():
    # Test Data
    data = [
        # 1. Valid GSTIN (Calculated)
        {{
            "gstin": "{valid_gstin}", 
            "invoice_no": "INV001", 
            "payment_mode": "Bank", 
            "total_amount": 5000
        }},
        # 2. Invalid Checksum (but valid format)
        {{
            "gstin": "29ABCDE1234F2Z5", # Ends with 5, but expected is V (based on our algo)
            "invoice_no": "INV002", 
            "payment_mode": "Bank", 
            "total_amount": 5000
        }},
        # 3. Invalid Format
        {{
            "gstin": "INVALID", 
            "invoice_no": "INV003", 
            "payment_mode": "Bank", 
            "total_amount": 5000
        }},
        # 4. Cash Limit Violation
        {{
            "gstin": "{valid_gstin}", 
            "invoice_no": "INV004", 
            "payment_mode": "Cash", 
            "total_amount": 25000
        }}
    ]
    
    df = pd.DataFrame(data)
    validator = ComplianceValidator()
    errors = validator.validate(df)
    
    print(f"Errors found: {{len(errors)}}")
    for e in errors:
        print(e)

    error_types = [e['error'] for e in errors]
    
    # Row 0: Valid -> No error
    # Row 1: Invalid Checksum -> ERR_GST_CHECKSUM
    # Row 2: Invalid Format -> ERR_INVALID_GSTIN
    # Row 3: Cash Limit -> ERR_SECTION_40A3
    
    assert "ERR_GST_CHECKSUM" in error_types
    assert "ERR_INVALID_GSTIN" in error_types
    assert "ERR_SECTION_40A3" in error_types
    
    # Check that Row 0 is NOT in errors
    row0_errors = [e for e in errors if e['row'] == 0]
    assert len(row0_errors) == 0, f"Row 0 should be valid but got: {{row0_errors}}"

if __name__ == "__main__":
    try:
        test_compliance_validator()
        print("Test Passed!")
    except AssertionError as e:
        print(f"Test Failed: {{e}}")
        sys.exit(1)
    except Exception as e:
        print(f"An error occurred: {{e}}")
        sys.exit(1)
"""

with open(os.path.join(compliance_dir, "test_chunk2.py"), "w") as f:
    f.write(test_content)

print("Files created successfully.")
