import os

# Define paths
base_dir = "/Users/sarhanak/Documents/ca/backend/app/chunks/chunk3_export"
os.makedirs(base_dir, exist_ok=True)

# 1. tally_schema.py
schema_content = """from pydantic import BaseModel
from typing import List

class LedgerEntry(BaseModel):
    LedgerName: str
    Amount: float

class Voucher(BaseModel):
    Date: str
    VoucherTypeName: str
    VoucherNumber: str
    Narration: str
    Ledgers: List[LedgerEntry]

class TallyMessage(BaseModel):
    Voucher: List[Voucher]
"""
with open(os.path.join(base_dir, "tally_schema.py"), "w") as f:
    f.write(schema_content)

# 2. generator.py
generator_content = """import pandas as pd
from typing import Dict, Any
from .tally_schema import TallyMessage, Voucher, LedgerEntry

class TallyJsonGenerator:
    def __init__(self, df: pd.DataFrame):
        self.df = df

    def generate(self) -> Dict[str, Any]:
        vouchers = []
        for _, row in self.df.iterrows():
            # Date handling
            try:
                dt = pd.to_datetime(row['date'])
                date_str = dt.strftime('%Y%m%d')
            except:
                date_str = str(row['date'])

            amount = float(row['amount'])
            
            # Debit (Purchase) - Positive
            debit_ledger = LedgerEntry(
                LedgerName="Purchase",
                Amount=abs(amount)
            )

            # Credit (Party) - Negative
            credit_ledger = LedgerEntry(
                LedgerName=row['party_name'],
                Amount=-abs(amount)
            )

            voucher = Voucher(
                Date=date_str,
                VoucherTypeName="Purchase",
                VoucherNumber=str(row['invoice_no']),
                Narration=f"Purchase from {row['party_name']}",
                Ledgers=[debit_ledger, credit_ledger]
            )
            vouchers.append(voucher)

        message = TallyMessage(Voucher=vouchers)
        # Support both Pydantic v1 and v2
        return message.model_dump() if hasattr(message, 'model_dump') else message.dict()
"""
with open(os.path.join(base_dir, "generator.py"), "w") as f:
    f.write(generator_content)

# 3. test_chunk3.py
test_content = """import pandas as pd
import pytest
import sys
import os

# Ensure backend is in path
sys.path.append("/Users/sarhanak/Documents/ca")

from backend.app.chunks.chunk3_export.generator import TallyJsonGenerator

def test_tally_generation():
    data = {
        'date': ['2023-10-01', '2023-10-02'],
        'invoice_no': ['INV001', 'INV002'],
        'party_name': ['Vendor A', 'Vendor B'],
        'amount': [1000.0, 2000.0]
    }
    df = pd.DataFrame(data)
    generator = TallyJsonGenerator(df)
    result = generator.generate()

    assert 'Voucher' in result
    assert len(result['Voucher']) == 2
    
    first_voucher = result['Voucher'][0]
    assert first_voucher['VoucherTypeName'] == 'Purchase'
    assert len(first_voucher['Ledgers']) == 2
    
    # Check Debit/Credit logic
    ledgers = first_voucher['Ledgers']
    amounts = [l['Amount'] for l in ledgers]
    
    # Verify one positive (Debit) and one negative (Credit)
    assert max(amounts) > 0, "Debit entry missing or negative"
    assert min(amounts) < 0, "Credit entry missing or positive"
    
    # Verify Credit is the Party Ledger
    party_ledger = next(l for l in ledgers if l['LedgerName'] == 'Vendor A')
    assert party_ledger['Amount'] < 0, "Party Ledger should be Credit (negative)"
"""
with open(os.path.join(base_dir, "test_chunk3.py"), "w") as f:
    f.write(test_content)

print("Files created successfully.")
