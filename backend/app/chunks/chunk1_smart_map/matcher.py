class ColumnMatcher:
    STANDARD_HEADERS = {
        'date': ['date', 'invoice date', 'inv date', 'doc date', 'd.o.i'],
        'invoice_no': ['invoice no', 'inv no', 'bill no', 'bill #', 'document no', 'ref no'],
        'party_name': ['party name', 'vendor', 'supplier', 'biller', 'customer'],
        'gstin': ['gstin', 'gst no', 'gst number', 'party gst'],
        'amount': ['total', 'total amount', 'grand total', 'invoice value', 'net amount'],
        'narration': ['narration', 'description', 'particulars', 'remarks', 'details', 'nature of payment']
    }

    def match_columns(self, columns):
        mapping = {}
        for col in columns:
            col_lower = str(col).lower().strip()
            for std, synonyms in self.STANDARD_HEADERS.items():
                if col_lower in synonyms or any(s in col_lower for s in synonyms):
                    mapping[col] = std
                    break
        return mapping
