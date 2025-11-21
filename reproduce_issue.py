import requests
import pandas as pd
import io

# 1. Create Dummy Excel
df = pd.DataFrame({
    'Date': ['2023-01-01', '2023-01-02'],
    'Bill #': ['INV-001', 'INV-002'],
    'Party': ['Vendor A', 'Vendor B'],
    'Grand Total': [1000, 2000],
    'Narration': ['Service Charge', 'Consulting Fee']
})
excel_buffer = io.BytesIO()
df.to_excel(excel_buffer, index=False)
excel_buffer.seek(0)

# 2. Test Excel Upload
print("--- Testing Excel Upload ---")
files = {'file': ('test.xlsx', excel_buffer, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
try:
    response = requests.post('http://localhost:8000/api/v1/scan-file', files=files)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Preview Data Length: {len(data.get('preview_data', []))}")
        print(f"First Row: {data.get('preview_data', [])[0] if data.get('preview_data') else 'None'}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Connection Error: {e}")

# 3. Test Image Upload (Mocking content for now, just to check routing)
print("\n--- Testing Image Upload (Mock) ---")
# Create a small dummy image
from PIL import Image
img = Image.new('RGB', (100, 30), color = (73, 109, 137))
img_byte_arr = io.BytesIO()
img.save(img_byte_arr, format='PNG')
img_byte_arr.seek(0)

files_img = {'file': ('test.png', img_byte_arr, 'image/png')}
try:
    response = requests.post('http://localhost:8000/api/v1/scan-file', files=files_img)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Preview Data Length: {len(data.get('preview_data', []))}")
        print(f"First Row: {data.get('preview_data', [])[0] if data.get('preview_data') else 'None'}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Connection Error: {e}")
