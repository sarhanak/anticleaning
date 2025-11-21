import subprocess
import sys
import os

test_script = "/Users/sarhanak/Documents/ca/molian/backend/app/chunks/chunk8_audit/test_chunk8.py"
cwd = "/Users/sarhanak/Documents/ca/molian/backend"

print(f"Running {test_script} from {cwd}")

env = os.environ.copy()
env["PYTHONPATH"] = cwd

try:
    result = subprocess.run(
        [sys.executable, test_script],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True
    )
    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)
    print("Return Code:", result.returncode)
except Exception as e:
    print(f"Wrapper failed: {e}")
