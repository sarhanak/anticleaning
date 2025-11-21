import sys
import os
import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
import json

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from app.chunks.chunk7_tds.tds_engine import TDSEngine
from app.chunks.chunk3_export.generator import TallyGenerator

class TestChunk7(unittest.TestCase):
    def test_tds_engine_mock(self):
        with patch('google.generativeai.GenerativeModel') as MockModel:
            mock_instance = MockModel.return_value
            mock_instance.generate_content.return_value.text = json.dumps([
                {"section": "194C", "confidence": 0.95},
                {"section": "194J", "confidence": 0.95}
            ])
            
            engine = TDSEngine()
            engine.model = mock_instance
            
            narrations = ["Labour Charges", "Legal Fees"]
            results = engine.predict_tds_batch(narrations)
            
            self.assertEqual(len(results), 2)
            self.assertEqual(results[0]['section'], "194C")
            self.assertEqual(results[1]['section'], "194J")

    def test_calculate_tds_194C(self):
        engine = TDSEngine()
        # Case 1: > 30k -> 2%
        row = {'tds_section': '194C', 'amount': 50000}
        result = engine.calculate_tds(row)
        self.assertEqual(result['tds_rate'], 2.0)
        self.assertEqual(result['tds_amount'], 1000.0)
        
        # Case 2: <= 30k -> 0%
        row = {'tds_section': '194C', 'amount': 20000}
        result = engine.calculate_tds(row)
        self.assertEqual(result['tds_rate'], 0.0)
        self.assertEqual(result['tds_amount'], 0.0)

    def test_calculate_tds_194J(self):
        engine = TDSEngine()
        # Case 1: > 30k -> 10%
        row = {'tds_section': '194J', 'amount': 50000}
        result = engine.calculate_tds(row)
        self.assertEqual(result['tds_rate'], 10.0)
        self.assertEqual(result['tds_amount'], 5000.0)

    def test_generator_3_leg_entry(self):
        data = {
            'date': ['2023-10-27'],
            'amount': [50000.0],
            'party_name': ['Test Contractor'],
            'invoice_no': ['INV001'],
            'tds_section': ['194C'],
            'tds_amount': [1000.0]
        }
        df = pd.DataFrame(data)
        
        generator = TallyGenerator()
        result = generator.generate_json(df)
        
        voucher = result['Voucher'][0]
        ledgers = voucher['Ledgers']
        
        self.assertEqual(len(ledgers), 3)
        
        # 1. Debit Expense (Full)
        self.assertEqual(ledgers[0]['LedgerName'], "Purchase")
        self.assertEqual(ledgers[0]['Amount'], 50000.0)
        
        # 2. Credit Party (Net)
        self.assertEqual(ledgers[1]['LedgerName'], "Test Contractor")
        self.assertEqual(ledgers[1]['Amount'], -49000.0) # 50k - 1k
        
        # 3. Credit TDS (Tax)
        self.assertEqual(ledgers[2]['LedgerName'], "TDS Payable - 194C")
        self.assertEqual(ledgers[2]['Amount'], -1000.0)

if __name__ == '__main__':
    unittest.main()
