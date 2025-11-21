import shutil
import os

src = "/Users/sarhanak/.gemini/matcher_fix.py"
dst = "/Users/sarhanak/Documents/ca/molian/backend/app/chunks/chunk1_smart_map/matcher.py"

try:
    print(f"Copying {src} to {dst}")
    shutil.copy2(src, dst)
    print("Done")
except Exception as e:
    print(f"Error: {e}")
