import pandas as pd
import random
import datetime

FILENAME = "Mega_Messy_V2_With_Narration.xlsx"
ROW_COUNT = 50

def random_date():
    return (datetime.date(2025, 4, 1) + datetime.timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")

# Narrations that trigger TDS (194C, 194J, 194I)
narrations = [
    "Legal Retainer Fee for April",      # 194J
    "Office Renovation Labour Charges",  # 194C
    "Monthly Office Rent - Mumbai",      # 194I
    "Purchase of Dell Laptops",          # No TDS (Goods)
    "Audit Fees FY 24-25",               # 194J
    "Security Guard Services",           # 194C
    "Stationery Purchase",               # No TDS
]

data = []
for i in range(ROW_COUNT):
    narr = random.choice(narrations)
    amount = round(random.uniform(5000, 50000), 2)
    
    # Force high amount for TDS checks
    if "Rent" in narr or "Fees" in narr:
        amount = 40000.00 

    row = {
        "Inv No": f"INV-{1000+i}",
        "Date": random_date(),
        "Party Name": f"Vendor {i}",
        "Party GSTIN": f"27ABCDE{1000+i}F1Z5",
        "Description of Goods": narr,  # This will now map to 'narration'
        "Total Value": amount
    }
    data.append(row)

df = pd.DataFrame(data)
df.to_excel(FILENAME, index=False)
print(f"✅ Generated {FILENAME} with Narrations.")
