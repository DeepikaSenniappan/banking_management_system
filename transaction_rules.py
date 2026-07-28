"""Shared account checks and transaction-limit rules."""

from decimal import Decimal


DAILY_TRANSFER_LIMITS = {
    "Savings": Decimal("50000.00"),
    "Current": Decimal("250000.00"),
}


def require_complete_customer(account):
    """Require the contact/KYC fields needed before money can move."""
    required = ("Customer_Name", "Mobile_Number", "Email", "Address", "KYC_Status")
    missing = [field.replace("_", " ") for field in required if not account.get(field)]
    if account.get("KYC_Status", "").title() == "Rejected":
        missing.append("approved KYC")
    if missing:
        raise ValueError("Customer details are incomplete: " + ", ".join(missing) + ".")


def require_active_account(account):
    status = str(account.get("Account_Status") or "").lower()
    if status != "active" or bool(account.get("Is_Frozen")):
        raise ValueError("This account is inactive, blocked, or frozen. Transactions are not allowed.")


def enforce_daily_transfer_limit(cursor, account, amount):
    """Reject a transfer that would exceed its account type's daily outgoing cap."""
    account_type = str(account.get("Account_Type") or "Savings").title()
    limit = DAILY_TRANSFER_LIMITS.get(account_type, DAILY_TRANSFER_LIMITS["Savings"])
    cursor.execute("""SELECT COALESCE(SUM(Amount), 0) FROM Transactions
        WHERE Account_Number=%s AND Transaction_Type='Transfer'
          AND Transaction_Status='Success' AND COALESCE(Reversed, 0)=0
          AND DATE(Transaction_DateTime)=CURDATE()""", (account["Account_Number"],))
    daily_total = cursor.fetchone()
    # Callers use a dictionary cursor; keep compatibility with either cursor type.
    used_value = next(iter(daily_total.values())) if isinstance(daily_total, dict) else daily_total[0]
    used = Decimal(str(used_value))
    if used + Decimal(str(amount)) > limit:
        raise ValueError(
            f"Daily transfer limit exceeded for {account_type} account "
            f"(limit: Rs. {limit:.2f}; used: Rs. {used:.2f})."
        )
