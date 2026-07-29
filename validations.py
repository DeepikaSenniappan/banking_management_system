import re
from datetime import date, datetime


# ==========================================
# AMOUNT VALIDATION
# ==========================================

def validate_amount(amount):
    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError
        return amount
    except:
        raise ValueError("Amount must be greater than zero.")


# ==========================================
# BALANCE VALIDATION
# ==========================================

def validate_balance(balance, amount):
    if float(balance) < float(amount):
        raise ValueError("Insufficient balance.")
    return True


# ==========================================
# ACCOUNT STATUS VALIDATION
# ==========================================

def check_account_status(status, is_frozen=False):
    if status.lower() != "active":
        raise ValueError(f"Account is {status}. Transactions are not allowed.")
    if is_frozen:
        raise ValueError("Account is frozen. Transactions are not allowed.")
    return True


# ==========================================
# MOBILE NUMBER
# ==========================================

def validate_mobile(mobile):
    if not re.fullmatch(r"[6-9]\d{9}", str(mobile)):
        raise ValueError("Invalid mobile number.")
    return mobile


# ==========================================
# EMAIL
# ==========================================

def validate_email(email):
    if not re.fullmatch(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email):
        raise ValueError("Invalid email address.")
    return email


# ==========================================
# PAN
# ==========================================

def validate_pan(pan):
    pan = pan.upper()
    if not re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]", pan):
        raise ValueError("Invalid PAN number.")
    return pan


# ==========================================
# AADHAAR
# ==========================================

def validate_aadhaar(aadhaar):
    if not re.fullmatch(r"\d{12}", str(aadhaar)):
        raise ValueError("Invalid Aadhaar number.")
    return aadhaar


# ==========================================
# IFSC
# ==========================================

def validate_ifsc(ifsc):
    ifsc = ifsc.upper()
    if not re.fullmatch(r"[A-Z]{4}0[A-Z0-9]{6}", ifsc):
        raise ValueError("Invalid IFSC code.")
    return ifsc


# ==========================================
# INTEREST RATE
# ==========================================

def validate_interest_rate(rate):
    try:
        rate = float(rate)
        if rate <= 0 or rate > 100:
            raise ValueError
        return rate
    except:
        raise ValueError("Interest rate must be between 0 and 100.")


# ==========================================
# LOAN AMOUNT
# ==========================================

def validate_loan_amount(amount):
    return validate_amount(amount)


# ==========================================
# FIXED DEPOSIT AMOUNT
# ==========================================

def validate_fd_amount(amount):
    return validate_amount(amount)


def validate_name(name):
    if len(name.strip()) < 2 or not re.fullmatch(r"[A-Za-z .'-]+", name.strip()):
        raise ValueError("Enter a valid customer name.")
    return name.strip()


def validate_required(value, field_name):
    value = str(value).strip()
    if not value:
        raise ValueError(f"{field_name} is required.")
    return value


def validate_account_number(account_number):
    if not re.fullmatch(r"[A-Za-z0-9]{8,30}", account_number):
        raise ValueError("Account number must contain 8 to 30 letters or digits.")
    return account_number


def validate_phone(phone):
    return validate_mobile(phone)


def validate_account_type(account_type):
    if account_type.title() not in {"Savings", "Current"}:
        raise ValueError("Account type must be Savings or Current.")
    return account_type.title()


def validate_opening_balance(balance):
    try:
        value = float(balance)
    except ValueError as error:
        raise ValueError("Opening balance must be numeric.") from error
    if value < 0:
        raise ValueError("Opening balance cannot be negative.")
    return value


def validate_annual_income(income):
    return validate_opening_balance(income)


def validate_date_of_birth(value):
    """Accept an ISO date and ensure it represents a past date."""
    try:
        dob = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as error:
        raise ValueError("Date of birth must use YYYY-MM-DD format.") from error
    if dob >= date.today():
        raise ValueError("Date of birth must be in the past.")
    return dob


def validate_pin_code(value):
    if not re.fullmatch(r"\d{6}", value.strip()):
        raise ValueError("PIN code must contain exactly 6 digits.")
    return value.strip()


def validate_kyc_status(status):
    status = status.title()
    if status not in {"Pending", "Verified", "Rejected"}:
        raise ValueError("KYC status must be Pending, Verified, or Rejected.")
    return status


def validate_transaction_channel(channel):
    channel = channel.title()
    if channel not in {"Branch", "Atm", "Online", "Upi"}:
        raise ValueError("Channel must be Branch, ATM, Online, or UPI.")
    return {"Atm": "ATM", "Upi": "UPI"}.get(channel, channel)


def validate_loan_tenure(tenure):
    try:
        months = int(tenure)
    except ValueError as error:
        raise ValueError("Loan tenure must be a whole number of months.") from error
    if months <= 0 or months > 600:
        raise ValueError("Loan tenure must be between 1 and 600 months.")
    return months


def _duplicate(column, value):
    from database import get_connection
    conn = get_connection()
    if conn is None:
        return False
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT 1 FROM Customer WHERE {column}=%s LIMIT 1", (value,))
        return cursor.fetchone() is not None
    finally:
        cursor.close(); conn.close()


def check_duplicate_account(value): return _duplicate("Account_Number", value)
def check_duplicate_mobile(value): return _duplicate("Mobile_Number", value)
def check_duplicate_pan(value): return _duplicate("PAN_Number", value)
def check_duplicate_aadhaar(value): return _duplicate("Aadhaar_Number", value)

# ==========================================
# TRANSACTION REVERSAL VALIDATIONS
# ==========================================

def validate_reversal_reason(reason):

    reason = reason.strip()

    if len(reason) < 5:
        raise ValueError("Reversal reason must contain at least 5 characters.")

    return reason
