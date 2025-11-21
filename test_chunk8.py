import sys
import os
import unittest
import json
import hashlib
from unittest.mock import MagicMock, patch
import pandas as pd

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

from app.chunks.chunk8_audit.audit_log import AuditLogger, AuditEntry
from app.chunks.chunk3_export.generator import TallyGenerator

class TestChunk8(unittest.TestCase):
    def setUp(self):
        self.logger = AuditLogger()
        self.logger.log_file = "test_audit_log.json"
        if os.path.exists(self.logger.log_file):
            os.remove(self.logger.log_file)

    def tearDown(self):
        if os.path.exists(self.logger.log_file):
            os.remove(self.logger.log_file)

    def test_audit_logging(self):
        entry = AuditEntry(
            timestamp="2023-10-27T10:00:00Z",
            event_type="TEST_EVENT",
            new_value="Test Value"
        )
        self.logger.log_event(entry)
        
        with open(self.logger.log_file, 'r') as f:
            logs = json.load(f)
            
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]['event_type'], "TEST_EVENT")

    def test_hash_calculation(self):
        data = [{"id": 1, "value": "A"}, {"id": 2, "value": "B"}]
        hash1 = self.logger.calculate_hash(data)
        
        # Same data should produce same hash
        hash2 = self.logger.calculate_hash(data)
        self.assertEqual(hash1, hash2)
        
        # Different data should produce different hash
        data2 = [{"id": 1, "value": "A"}, {"id": 2, "value": "C"}]
        hash3 = self.logger.calculate_hash(data2)
        self.assertNotEqual(hash1, hash3)

    def test_hash_injection(self):
        # Simulate the logic in api.py
        data = [{'date': '2023-10-27', 'amount': 100.0, 'party_name': 'Test', 'invoice_no': '1'}]
        df = pd.DataFrame(data)
        generator = TallyGenerator()
        tally_json = generator.generate_json(df)
        
        data_hash = self.logger.calculate_hash(data)
        
        # Inject hash
        last_voucher = tally_json['Voucher'][-1]
        original_narration = last_voucher.get('Narration', '')
        last_voucher['Narration'] = f"{original_narration} | Data Integrity Hash: {data_hash[:10]}... Verified by Molian."
        
        self.assertIn("Data Integrity Hash", last_voucher['Narration'])
        self.assertIn(data_hash[:10], last_voucher['Narration'])

if __name__ == '__main__':
    unittest.main()
