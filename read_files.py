
import os

files_to_read = [
    "/Users/sarhanak/Documents/ca/backend/app/chunks/chunk5_intelligence/ai_engine.py"
]

for file_path in files_to_read:
    print(f"--- START OF {file_path} ---")
    try:
        with open(file_path, "r") as f:
            print(f.read())
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
    print(f"--- END OF {file_path} ---")
