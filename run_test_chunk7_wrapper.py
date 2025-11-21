import subprocess
import sys
import os

test_script = "/Users/sarhanak/Documents/ca/molian/backend/app/chunks/chunk7_tds/test_chunk7.py"
# Set CWD to backend so 'app' module is found
cwd = "/Users/sarhanak/Documents/ca/molian/backend"

print(f"Running {test_script} from {cwd}")

# Add cwd to PYTHONPATH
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
