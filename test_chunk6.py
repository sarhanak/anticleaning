import sys
import os
import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
import json

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from backend.app.chunks.chunk6_bank.bank_engine import BankReconciler
from backend.app.chunks.chunk3_export.generator import TallyJsonGenerator
from backend.app.chunks.chunk3_export.tally_schema import Voucher

class TestChunk6(unittest.TestCase):
    def test_bank_reconciler_mock(self):
        # Mock the Gemini model
        with patch('google.generativeai.GenerativeModel') as MockModel:
            mock_instance = MockModel.return_value
            mock_instance.generate_content.return_value.text = json.dumps([
                {"narration": "UPI/SWIGGY", "ledger": "Staff Welfare Expenses", "confidence": 0.95},
                {"narration": "ZERODHA", "ledger": "Investment in Shares", "confidence": 0.95}
            ])
            
            reconciler = BankReconciler()
            # Force model to be set even if no API key in env (for test)
            reconciler.model = mock_instance
            
            narrations = ["UPI/SWIGGY", "ZERODHA"]
            results = reconciler.classify_batch(narrations)
            
            self.assertEqual(len(results), 2)
            self.assertEqual(results[0]['ledger'], "Staff Welfare Expenses")
            self.assertEqual(results[1]['ledger'], "Investment in Shares")

    def test_tally_generator_override(self):
        data = {
            'date': ['2023-10-27'],
            'amount': [100.0],
            'party_name': ['Test Party'],
            'invoice_no': ['INV001'],
            'ledger_override': ['Office Expenses']
        }
        df = pd.DataFrame(data)
        
        generator = TallyJsonGenerator(df)
        result = generator.generate()
        
        voucher = result['Voucher'][0]
        # Check if the first ledger (Debit) is "Office Expenses"
        self.assertEqual(voucher['Ledgers'][0]['LedgerName'], "Office Expenses")
        # Check if override field is set
        self.assertEqual(voucher['ledger_override'], "Office Expenses")

    def test_tally_generator_no_override(self):
        data = {
            'date': ['2023-10-27'],
            'amount': [100.0],
            'party_name': ['Test Party'],
            'invoice_no': ['INV002']
            # No ledger_override
        }
        df = pd.DataFrame(data)
        
        generator = TallyJsonGenerator(df)
        result = generator.generate()
        
        voucher = result['Voucher'][0]
        # Check if the first ledger (Debit) is default "Purchase"
        self.assertEqual(voucher['Ledgers'][0]['LedgerName'], "Purchase")
        self.assertIsNone(voucher['ledger_override'])

if __name__ == '__main__':
    unittest.main()
