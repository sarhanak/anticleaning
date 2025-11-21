from fuzzywuzzy import process, fuzz

class ColumnMatcher:
    # Define standard columns and their potential aliases
    STANDARD_COLUMNS = {
        'date': ['bill date', 'invoice date', 'date', 'dated', 'doc date'],
        'invoice_no': ['invoice no', 'invoice number', 'inv no', 'invoice id', 'bill no', 'document no'],
        'gstin': ['gstin', 'gst number', 'gst no', 'party gst', 'supplier gst', 'gstin/uin'],
        'amount': ['total amount', 'net amount', 'grand total', 'invoice value', 'net amt', 'amount', 'total value'],
        'taxable_value': ['taxable value', 'taxable amt', 'taxable amount'],
        'igst': ['igst', 'integrated tax'],
        'cgst': ['cgst', 'central tax'],
        'sgst': ['sgst', 'state tax', 'utgst'],
        'cess': ['cess']
    }

    def map_columns(self, df_columns):
        """
        Maps dataframe columns to standard columns using fuzzy matching.
        Returns a dict with 'mapped', 'confidence', and 'unmapped'.
        """
        mapped = {}
        confidence = {}
        used_columns = set()
        
        for std_col, aliases in self.STANDARD_COLUMNS.items():
            best_match_col = None
            best_match_score = 0
            
            for col in df_columns:
                if col in used_columns:
                    continue
                
                # Check against all aliases
                match, score = process.extractOne(col, aliases, scorer=fuzz.token_set_ratio)
                
                # Also try token_sort_ratio as a fallback/confirmation
                score_sort = fuzz.token_sort_ratio(col, match) if match else 0
                final_score = max(score, score_sort)
                
                if final_score > 80 and final_score > best_match_score:
                    best_match_score = final_score
                    best_match_col = col
            
            if best_match_col:
                mapped[std_col] = best_match_col
                confidence[std_col] = best_match_score
                used_columns.add(best_match_col)

        unmapped = [col for col in df_columns if col not in used_columns]
        
        return {
            'mapped': mapped,
            'confidence': confidence,
            'unmapped': unmapped
        }
