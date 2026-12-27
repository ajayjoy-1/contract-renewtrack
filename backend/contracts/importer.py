from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from django.db import transaction
from openpyxl import load_workbook
from .models import Appliance, Contract, Customer

COLUMNS = ["name", "phone", "appliance", "start_date", "expiry_date", "amount"]

def clean_text(value):
    return "" if value is None else str(value).strip()


def clean_phone(value):
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    phone = clean_text(value).replace(" ", "").replace("-", "")
    digits = phone.removeprefix("+")
    if not (digits.isdigit() and 10 <= len(digits) <= 15):
        raise ValueError("Phone number is missing or not valid")
    return phone


def clean_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    for pattern in ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(clean_text(value), pattern).date()
        except ValueError:
            pass
    raise ValueError("Date is missing or not valid")


def clean_amount(value):
    try:
        amount = Decimal(clean_text(value))
    except InvalidOperation:
        raise ValueError("Amount is not a number")
    if not amount.is_finite() or not 1 <= amount <= 999999:
        raise ValueError("Amount must be between 1 and 999999")
    return round(amount, 2)


@transaction.atomic
def save_row(row):
    name = clean_text(row["name"])
    if not name or len(name) > 100:
        raise ValueError("Name is missing or too long")
    phone = clean_phone(row["phone"])
    appliance = Appliance.objects.filter(name__iexact=clean_text(row["appliance"])).first()
    if appliance is None:
        raise ValueError("Unknown appliance")
    start = clean_date(row["start_date"])
    expiry = clean_date(row["expiry_date"])
    if expiry <= start:
        raise ValueError("Expiry date must be after start date")
    amount = clean_amount(row["amount"])

    customer, _ = Customer.objects.get_or_create(phone=phone, defaults={"name": name})
    if customer.contracts.filter(appliance=appliance, start_date=start).exists():
        raise ValueError("Duplicate contract")

    Contract.objects.create(
        customer=customer, appliance=appliance,
        start_date=start, expiry_date=expiry, amount=amount,
    )


def import_contracts(file):
    sheet = load_workbook(file, read_only=True, data_only=True).active
    rows = sheet.iter_rows(values_only=True)

    header = [clean_text(cell).lower() for cell in next(rows, [])]
    missing = [column for column in COLUMNS if column not in header]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))

    imported, errors = 0, []
    for number, values in enumerate(rows, start=2):
        if not any(values):
            continue
        try:
            save_row(dict(zip(header, values + (None,) * len(header))))
            imported += 1
        except ValueError as error:
            errors.append({"row": number, "problem": str(error)})

    return {"imported": imported, "errors": errors}
