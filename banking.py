"""Account operations. Customer is the account holder in the legacy data model."""
from audit import generate_reference, log_audit_action
from database import get_connection
from validations import validate_amount, validate_transaction_channel, validate_account_number
from exceptions import AccountNotFoundError, TransactionProcessingError
from transaction_rules import require_active_account, require_complete_customer
from utils import print_menu


def _account(cursor, account_number):
    cursor.execute("""SELECT Customer_ID, Customer_Name, Balance, Available_Balance, Minimum_Balance,
        Account_Status, Is_Frozen, Mobile_Number, Email, Address, KYC_Status
        FROM Customer WHERE Account_Number=%s""", (account_number,))
    return cursor.fetchone()


def _record_failed_attempt(cursor, kind, account_number, account, amount, reason):
    """Persist a rejected deposit/withdrawal when the account is known.

    This makes the Failed status visible in transaction history without
    changing an account balance.
    """
    if not account:
        return None
    reference = generate_reference("FAIL-DEP" if kind == "Deposit" else "FAIL-WDR")
    cursor.execute("""INSERT INTO Transactions
        (Transaction_Reference_Number, Account_Number, Customer_ID, Transaction_Type, Amount,
         Transaction_Status, Transaction_Channel, Transaction_Remarks, Balance_After_Transaction)
        VALUES (%s,%s,%s,%s,%s,'Failed','System',%s,%s)""",
        (reference, account_number, account[0], kind, amount or 0,
         str(reason)[:255], account[3] if account[3] is not None else account[2]))
    return reference


def _post_transaction(kind):
    conn = get_connection()
    if conn is None: return
    cursor = conn.cursor()
    account_number = ""
    account = None
    amount = None
    try:
        account_number = validate_account_number(input("Enter Account Number: ").strip())
        account = _account(cursor, account_number)
        if not account:
            raise AccountNotFoundError("Invalid account number.")
        account_details = dict(zip(("Customer_ID", "Customer_Name", "Balance", "Available_Balance",
                                    "Minimum_Balance", "Account_Status", "Is_Frozen", "Mobile_Number",
                                    "Email", "Address", "KYC_Status"), account))
        require_active_account(account_details)
        require_complete_customer(account_details)
        amount = validate_amount(input(f"Enter {kind} amount: ").strip())
        available = float(account[3] if account[3] is not None else account[2])
        minimum = float(account[4] or 0)
        new_balance = available + amount if kind == "Deposit" else available - amount
        if new_balance < minimum: print("Withdrawal would breach the minimum balance."); return
        channel = validate_transaction_channel(input("Channel (Branch/ATM/Online/UPI): ").strip())
        remarks = input("Remarks (optional): ").strip() or kind
        reference = generate_reference("DEP" if kind == "Deposit" else "WDR")
        cursor.execute("UPDATE Customer SET Balance=%s, Available_Balance=%s, Last_Transaction_Date=NOW() WHERE Account_Number=%s", (new_balance, new_balance, account_number))
        cursor.execute("""INSERT INTO Transactions (Transaction_Reference_Number, Account_Number, Customer_ID, Transaction_Type, Amount, Transaction_Status, Transaction_Channel, Transaction_Remarks)
                          VALUES (%s,%s,%s,%s,%s,'Success',%s,%s)""", (reference, account_number, account[0], kind, amount, channel, remarks))
        cursor.execute("UPDATE Transactions SET Balance_After_Transaction=%s WHERE Transaction_Reference_Number=%s", (new_balance, reference))
        conn.commit(); log_audit_action("Transaction", kind, reference, remarks)
        print(f"{kind} successful. Reference: {reference}; available balance: {new_balance:.2f}")
    except (ValueError, AccountNotFoundError) as error:
        conn.rollback()
        failed_reference = _record_failed_attempt(cursor, kind, account_number, account, amount, error)
        if failed_reference:
            conn.commit()
            log_audit_action("Transaction", f"{kind} Failed", failed_reference, str(error))
        print("Transaction error:", error)
    except Exception as error:
        conn.rollback()
        failed_reference = _record_failed_attempt(cursor, kind, account_number, account, amount, error)
        if failed_reference:
            conn.commit()
            log_audit_action("Transaction", f"{kind} Failed", failed_reference, str(error))
        print("Transaction processing error:", TransactionProcessingError(str(error)))
    finally: cursor.close(); conn.close()


def deposit_amount(): _post_transaction("Deposit")
def withdraw_amount(): _post_transaction("Withdrawal")


def set_account_freeze(frozen):
    conn = get_connection()
    if conn is None: return
    cursor = conn.cursor()
    try:
        account = input("Enter Account Number: ").strip()
        row = _account(cursor, account)
        if not row: print("Account not found."); return
        if bool(row[6]) == frozen: print("Account is already in the requested state."); return
        old_status = "Frozen" if row[6] else row[5]
        new_status = "Frozen" if frozen else "Active"
        cursor.execute("UPDATE Customer SET Is_Frozen=%s WHERE Account_Number=%s", (frozen, account))
        cursor.execute("INSERT INTO Account_Status_History (Account_Number, Previous_Status, New_Status, Remarks) VALUES (%s,%s,%s,%s)", (account, old_status, new_status, "Account freeze setting changed"))
        conn.commit(); log_audit_action("Account", "Freeze" if frozen else "Unfreeze", account,
                                       previous_value=old_status, updated_value=new_status)
        print(f"Account {new_status.lower()} successfully.")
    except Exception as error: conn.rollback(); print("Error:", error)
    finally: cursor.close(); conn.close()


def freeze_account(): set_account_freeze(True)
def unfreeze_account(): set_account_freeze(False)


def display_inactive_accounts():
    _print_query("SELECT Account_Number, Customer_Name, Account_Status, Last_Transaction_Date FROM Customer WHERE Account_Status='Inactive' OR (Last_Transaction_Date IS NOT NULL AND Last_Transaction_Date < DATE_SUB(NOW(), INTERVAL 90 DAY)) ORDER BY Last_Transaction_Date")


def account_lifecycle_history():
    account = input("Enter Account Number: ").strip()
    _print_query("SELECT Previous_Status, New_Status, Remarks, Changed_At FROM Account_Status_History WHERE Account_Number=%s ORDER BY Changed_At DESC", (account,))


def account_summary():
    account = input("Enter Account Number: ").strip()
    _print_query("SELECT Account_Number, Customer_Name, Account_Opening_Date, Last_Transaction_Date, Minimum_Balance, Available_Balance, Is_Frozen, Account_Status FROM Customer WHERE Account_Number=%s", (account,))


def _print_query(query, params=()):
    conn = get_connection()
    if conn is None: return
    cursor = conn.cursor()
    try:
        cursor.execute(query, params); rows = cursor.fetchall()
        print(*rows, sep="\n") if rows else print("No records found.")
    finally: cursor.close(); conn.close()


def banking_menu():
    actions = {"1": deposit_amount, "2": withdraw_amount, "3": account_summary, "4": freeze_account, "5": unfreeze_account, "6": display_inactive_accounts, "7": account_lifecycle_history}
    while True:
        print_menu("ACCOUNT MANAGEMENT", [
            (1, "Deposit"), (2, "Withdraw"), (3, "Account summary"),
            (4, "Freeze account"), (5, "Unfreeze account"), (6, "Inactive accounts"),
            (7, "Lifecycle history"),
        ])
        choice = input("Choice: ").strip()
        if choice == "8": return
        if choice in actions: actions[choice]()
        else: print("Invalid choice.")
