import pandas as pd
from typing import Dict, Any
# Changed relative import to absolute for test compatibility or fix relative import
try:
    from .tally_schema import TallyMessage, Voucher, LedgerEntry
except ImportError:
    from app.chunks.chunk3_export.tally_schema import TallyMessage, Voucher, LedgerEntry

class TallyGenerator:
    def _safe_float(self, val):
        try:
            if pd.isna(val) or val == "":
                return 0.0
            val_str = str(val).replace(",", "").replace("₹", "").strip()
            return float(val_str)
        except:
            return 0.0

    def generate_json(self, df: pd.DataFrame) -> Dict[str, Any]:
        vouchers = []
        for _, row in df.iterrows():
            # Date handling
            try:
                dt = pd.to_datetime(row.get('date'), errors='coerce')
                if pd.isna(dt):
                    date_str = datetime.today().strftime('%Y%m%d') # Fallback to today
                else:
                    date_str = dt.strftime('%Y%m%d')
            except:
                date_str = datetime.today().strftime('%Y%m%d')

            amount = self._safe_float(row.get('amount'))
            tds_amount = self._safe_float(row.get('tds_amount'))
            
            ledgers = []

            # 1. Debit (Expense) - Full Amount
            # Check for ledger_override
            override = row.get('ledger_override')
            debit_ledger_name = str(override) if override and pd.notna(override) else "Purchase"
            
            ledgers.append(LedgerEntry(
                LedgerName=debit_ledger_name,
                Amount=abs(amount)
            ))

            # 2. Credit (Party) - (Amount - TDS)
            party_amount = abs(amount) - abs(tds_amount)
            ledgers.append(LedgerEntry(
                LedgerName=str(row.get('party_name', 'Unknown Party')),
                Amount=-abs(party_amount)
            ))

            # 3. Credit (TDS Duty) - TDS Amount (if > 0)
            if tds_amount > 0:
                tds_section = str(row.get('tds_section', 'NA'))
                tds_ledger_name = f"TDS Payable - {tds_section}"
                ledgers.append(LedgerEntry(
                    LedgerName=tds_ledger_name,
                    Amount=-abs(tds_amount)
                ))

            voucher = Voucher(
                Date=date_str,
                VoucherTypeName="Purchase",
                VoucherNumber=str(row.get('invoice_no', 'INV-UNKNOWN')),
                Narration=f"Purchase from {row.get('party_name', 'Unknown')}",
                Ledgers=ledgers,
                ledger_override=debit_ledger_name if override else None
            )
            vouchers.append(voucher)

        message = TallyMessage(Voucher=vouchers)
        return message.model_dump() if hasattr(message, 'model_dump') else message.dict()
