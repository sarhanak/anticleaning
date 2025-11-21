import os
import json
import google.generativeai as genai
from typing import List, Dict, Any

class BankReconciler:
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

    def classify_batch(self, narrations: List[str]) -> List[Dict[str, Any]]:
        if not self.model:
            return [{"narration": n, "ledger": "Suspense A/c", "confidence": 0.0} for n in narrations]

        prompt = f"""
        You are an expert Indian Chartered Accountant. Map these bank narrations to standard Tally Ledgers.

        Cheat Sheet:
        UPI/SWIGGY, ZOMATO -> Staff Welfare Expenses
        ZERODHA, GROWW, NSE -> Investment in Shares
        UBER, OLA, IRCTC -> Travelling Expenses
        ACH/NETFLIX, SPOTIFY -> Drawings (Personal)
        NEFT/SALARY, PAYROLL -> Salary Payable
        BANK CHG -> Bank Charges
        Unknown Personal Name -> Suspense A/c

        Classify these {len(narrations)} narrations. 
        Return a JSON List of objects: {{'narration': str, 'ledger': str, 'confidence': float}}.
        
        Confidence Logic:
        If exact keyword match (e.g. "Swiggy") -> Confidence 0.95.
        If generic company name -> Confidence 0.70.
        If "Suspense A/c" -> Confidence 0.10.

        Narrations:
        {json.dumps(narrations)}
        """

        try:
            response = self.model.generate_content(prompt)
            return json.loads(response.text)
        except Exception as e:
            print(f"Error calling Gemini: {e}")
            return [{"narration": n, "ledger": "Suspense A/c", "confidence": 0.0} for n in narrations]
