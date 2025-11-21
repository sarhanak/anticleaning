import pandas as pd
import io

from app.chunks.chunk1_smart_map.matcher import ColumnMatcher

class IngestionEngine:
    def __init__(self):
        self.matcher = ColumnMatcher()

    def ingest_file(self, file_stream: io.BytesIO, filename: str) -> pd.DataFrame:
        """
        Ingests a file (CSV or Excel) and returns a DataFrame.
        Implements 'Header Hunter' to find the true header row.
        """
        try:
            # 1. Read first 20 rows to find header
            header_row_index = 0
            if filename.endswith(('.xls', '.xlsx')):
                # Read without header first to inspect rows
                df_preview = pd.read_excel(file_stream, header=None, nrows=20)
                header_row_index = self._find_header_row(df_preview)
                
                # Reload with correct header
                file_stream.seek(0)
                df = pd.read_excel(file_stream, header=header_row_index)
                
            elif filename.endswith('.csv'):
                df_preview = pd.read_csv(file_stream, header=None, nrows=20)
                header_row_index = self._find_header_row(df_preview)
                
                file_stream.seek(0)
                df = pd.read_csv(file_stream, header=header_row_index)
            else:
                raise ValueError("Unsupported file format")
            
            # 2. Smart Column Mapping
            # Use ColumnMatcher to map raw headers (e.g. "Bill #") to standard keys (e.g. "invoice_no")
            print(f"DEBUG: Original Columns: {df.columns.tolist()}")
            mapping = self.matcher.match_columns(df.columns)
            print(f"DEBUG: Computed Mapping: {mapping}")
            df.rename(columns=mapping, inplace=True)
            print(f"DEBUG: Renamed Columns: {df.columns.tolist()}")
            
            # 3. Basic normalization for any remaining columns
            df.columns = [str(c).lower().strip().replace(" ", "_") for c in df.columns]
            
            # Ensure 'narration' column exists (mapping logic would go here)
            if 'narration' not in df.columns:
                # Fallback: look for description, particulars, etc.
                # (Matcher might have already caught these, but double check)
                synonyms = ['narration', 'description', 'particulars', 'remarks', 'details', 'nature of payment']
                found = False
                for col in synonyms:
                    if col in df.columns:
                        df['narration'] = df[col]
                        found = True
                        break
                
                if not found:
                    # Create empty narration column to prevent crashes
                    df['narration'] = ""
            
            return df
        except Exception as e:
            raise ValueError(f"Failed to ingest file: {str(e)}")

    def _find_header_row(self, df: pd.DataFrame) -> int:
        """
        Scans rows to find the one with the most keyword matches.
        """
        keywords = ['date', 'bill', 'inv', 'gst', 'total', 'amount', 'party', 'description', 'particulars']
        max_score = 0
        best_row = 0
        
        for idx, row in df.iterrows():
            # Convert row to string and count keywords
            row_str = " ".join([str(x).lower() for x in row.values])
            score = sum(1 for k in keywords if k in row_str)
            
            if score > max_score:
                max_score = score
                best_row = idx
                
        # Threshold: If no good match found (score < 2), assume row 0
        return best_row if max_score >= 2 else 0
