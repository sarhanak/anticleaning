import pandas as pd
from typing import List, Dict

class ComplianceValidator:
    def validate(self, df: pd.DataFrame) -> List[Dict[str, str]]:
        """
        Validates the DataFrame for compliance errors.
        """
        errors = []
        
        # Example Rule: Check for missing GSTIN if column exists
        if 'gstin' in df.columns:
            invalid_gstins = df[df['gstin'].notna() & (df['gstin'].str.len() != 15)]
            for idx, row in invalid_gstins.iterrows():
                errors.append({
                    "row": idx + 1,
                    "column": "gstin",
                    "error": "Invalid GSTIN format",
                    "value": row['gstin']
                })
                
        # Example Rule: Cash Payment Limit (Section 40A(3))
        if 'amount' in df.columns and 'mode' in df.columns:
            cash_limit_exceeded = df[
                (df['mode'].str.lower() == 'cash') & 
                (pd.to_numeric(df['amount'], errors='coerce') > 10000)
            ]
            for idx, row in cash_limit_exceeded.iterrows():
                errors.append({
                    "row": idx + 1,
                    "column": "amount",
                    "error": "Cash payment exceeds ₹10,000 limit (Sec 40A(3))",
                    "value": row['amount']
                })
                
        return errors
