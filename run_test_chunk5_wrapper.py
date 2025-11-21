
import subprocess
import sys

test_script = "/Users/sarhanak/Documents/ca/backend/app/chunks/chunk2_compliance/test_chunk2.py"
cwd = "/Users/sarhanak/Documents/ca"

print(f"Running {test_script} from {cwd}")

try:
    result = subprocess.run(
        [sys.executable, test_script],
        cwd=cwd,
        capture_output=True,
        text=True
    )
    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)
    print("Return Code:", result.returncode)
except Exception as e:
    print(f"Wrapper failed: {e}")
