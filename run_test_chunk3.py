import pytest
import sys
import os

# Add project root to path
sys.path.append("/Users/sarhanak/Documents/ca")

# Run pytest
print("Running tests for Chunk 3...")
retcode = pytest.main(["/Users/sarhanak/Documents/ca/backend/app/chunks/chunk3_export/test_chunk3.py", "-v"])
sys.exit(retcode)
