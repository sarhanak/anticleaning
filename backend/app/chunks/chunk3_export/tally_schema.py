from pydantic import BaseModel
from typing import List, Optional

class LedgerEntry(BaseModel):
    LedgerName: str
    Amount: float

class Voucher(BaseModel):
    Date: str
    VoucherTypeName: str
    VoucherNumber: str
    Narration: str
    Ledgers: List[LedgerEntry]
    ledger_override: Optional[str] = None

class TallyMessage(BaseModel):
    Voucher: List[Voucher]
