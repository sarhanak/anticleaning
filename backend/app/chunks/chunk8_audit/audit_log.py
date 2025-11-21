import json
import hashlib
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class AuditEntry(BaseModel):
    timestamp: str
    event_type: str  # "AUTO_CLASSIFY", "USER_EDIT", "EXPORT"
    row_id: Optional[str] = None
    original_value: Optional[str] = None
    new_value: Optional[str] = None
    user_hash: str = "User_1"  # Mocked for now

class AuditLogger:
    def __init__(self):
        self.log_file = "session_audit_log.json"
        # In a real app, this would be a DB connection

    def log_event(self, entry: AuditEntry):
        """
        Appends the audit entry to the session log file.
        """
        try:
            # Read existing logs
            try:
                with open(self.log_file, 'r') as f:
                    logs = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                logs = []

            # Append new entry
            logs.append(entry.model_dump())

            # Write back
            with open(self.log_file, 'w') as f:
                json.dump(logs, f, indent=2)
                
        except Exception as e:
            print(f"Failed to log audit event: {e}")

    def get_logs(self) -> List[Dict[str, Any]]:
        """
        Retrieves all audit logs from the session file.
        """
        try:
            with open(self.log_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def calculate_hash(self, data: List[Dict[str, Any]]) -> str:
        """
        Calculates SHA-256 hash of the dataset to ensure integrity.
        """
        # Sort keys to ensure consistent JSON representation
        json_str = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(json_str.encode('utf-8')).hexdigest()
