from datetime import date, timedelta

from openpyxl import Workbook

book = Workbook()
sheet = book.active
sheet.append(["name", "phone", "appliance", "start_date", "expiry_date", "amount"])

appliances = ["AC", "Washing machine", "Water purifier"]
for i in range(1, 31):
    expiry = date.today() + timedelta(days=i * 3 - 15)
    sheet.append([
        f"Test Customer {i}", f"90000000{i:02d}", appliances[i % 3],
        expiry - timedelta(days=364), expiry, 1500 + i * 50,
    ])

sheet.append(["No Phone", "", "AC", date(2026, 1, 1), date(2026, 12, 31), 2000])
sheet.append(["Bad Date", "9000000091", "AC", "hello", date(2026, 12, 31), 2000])
sheet.append(["Bad Item", "9000000092", "Fridge", date(2026, 1, 1), date(2026, 12, 31), 2000])
book.save("sample_contracts.xlsx")