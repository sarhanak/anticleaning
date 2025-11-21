import os
import json
import google.generativeai as genai
from typing import List, Dict, Any

class TDSEngine:
    def __init__(self):
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            print("Warning: GEMINI_API_KEY not found in environment variables.")
        
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(
                model_name="gemini-2.0-flash",
                generation_config={"response_mime_type": "application/json"}
            )
        else:
            self.model = None

    def predict_tds_batch(self, narrations: List[str]) -> List[Dict[str, Any]]:
        if not narrations:
            return []
            
        if not self.model:
            return [{"section": "NA", "confidence": 0.0} for _ in narrations]

        prompt = f"""
        Analyze these invoice narrations for Indian TDS (Tax Deducted at Source). 
        Return JSON List: {{'section': '194C' | '194J' | '194I' | 'NA', 'confidence': float}}.

        Logic:
        - Legal, Professional, Audit, Technical -> 194J
        - Labour, Contractor, Works, Repair, Security -> 194C
        - Rent, Lease, Office Space -> 194I
        - Goods, Purchase, Material -> NA

        Narrations:
        {json.dumps(narrations)}
        """

        try:
            response = self.model.generate_content(prompt)
            return json.loads(response.text)
        except Exception as e:
            print(f"Error calling Gemini: {e}")
            return [{"section": "NA", "confidence": 0.0} for _ in narrations]

    def calculate_tds(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculates TDS amount based on section and thresholds.
        Returns updated row with tds_rate and tds_amount.
        """
        section = row.get('tds_section', 'NA')
        amount = float(row.get('amount', 0))
        
        rate = 0.0
        
        if section == '194C':
            # Simplified: Assuming Company (2%) for now. 
            # Real world needs status of deductee (Individual/HUF = 1%, Others = 2%)
            rate = 2.0 
            # Threshold: > 30,000 single payment or > 1,00,000 aggregate
            # We only have single row context here, so using single payment threshold
            if amount <= 30000:
                rate = 0.0
                
        elif section == '194J':
            # Professional/Technical -> 10% (Technical can be 2% in some cases, sticking to 10% for simplicity)
            rate = 10.0
            if amount <= 30000:
                rate = 0.0
                
        elif section == '194I':
            # Rent: Land/Building -> 10%, Plant/Machinery -> 2%
            # Defaulting to 10% for Building
            rate = 10.0
            if amount <= 240000: # Annual threshold, tricky for single invoice
                # For safety, let's apply if amount > 20000 (assuming monthly)
                if amount <= 20000:
                    rate = 0.0
        
        tds_amount = (amount * rate) / 100.0
        
        return {
            "tds_rate": rate,
            "tds_amount": round(tds_amount, 2)
        }
