"""Scheduled transaction service and SQL repository.

The repository contains only SQL access.  The public functions provide the
console workflow, validation, auditing, and atomic execution of due work.
"""

from datetime import date, datetime

import mysql.connector

from audit import generate_reference, log_audit_action
from database import get_connection
from exceptions import (AccountNotFoundError, CustomerNotFoundError,
                        DatabaseConnectionError, InvalidAmountError)
from transaction_rules import require_active_account, require_complete_customer
from utils import print_menu, print_table
from validations import validate_account_number, validate_amount


VALID_TYPES = {"Deposit", "Withdrawal", "Fund Transfer"}
VALID_STATUSES = {"Pending", "Executed", "Cancelled"}


class ScheduledTransactionRepository:
    """SQL operations for Scheduled_Transaction; no business rules live here."""

    @staticmethod
    def customer(cursor, customer_id, lock=False):
        cursor.execute("""SELECT Customer_ID, Customer_Name, Account_Number, Balance, Available_Balance,
            Minimum_Balance, Account_Status, Is_Frozen, Mobile_Number, Email, Address, KYC_Status
            FROM Customer WHERE Customer_ID=%s""" + (" FOR UPDATE" if lock else ""), (customer_id,))
        return cursor.fetchone()

    @staticmethod
    def account(cursor, account_number, lock=False):
        cursor.execute("""SELECT Customer_ID, Customer_Name, Account_Number, Balance, Available_Balance,
            Minimum_Balance, Account_Status, Is_Frozen, Mobile_Number, Email, Address, KYC_Status
            FROM Customer WHERE Account_Number=%s""" + (" FOR UPDATE" if lock else ""), (account_number,))
        return cursor.fetchone()

    @staticmethod
    def create(cursor, values):
        cursor.execute("""INSERT INTO Scheduled_Transaction
            (Customer_ID, Account_Number, Transaction_Type, Beneficiary_Account, Amount, Scheduled_Date, Remarks)
            VALUES (%s,%s,%s,%s,%s,%s,%s)""", values)
        return cursor.lastrowid

    @staticmethod
    def get(cursor, schedule_id, lock=False):
        cursor.execute("SELECT * FROM Scheduled_Transaction WHERE Schedule_ID=%s" + (" FOR UPDATE" if lock else ""),
                       (schedule_id,))
        return cursor.fetchone()

    @staticmethod
    def list(cursor, where="", params=()):
        cursor.execute("""SELECT Schedule_ID, Customer_ID, Account_Number, Transaction_Type, Beneficiary_Account,
            Amount, Scheduled_Date, Remarks, Status, Cancellation_Date, Executed_Date
            FROM Scheduled_Transaction """ + where + " ORDER BY Scheduled_Date DESC, Schedule_ID DESC", params)
        return cursor.fetchall()

    @staticmethod
    def update_pending(cursor, schedule_id, amount, scheduled_date, remarks):
        cursor.execute("""UPDATE Scheduled_Transaction SET Amount=%s, Scheduled_Date=%s, Remarks=%s
            WHERE Schedule_ID=%s AND Status='Pending'""", (amount, scheduled_date, remarks, schedule_id))
        return cursor.rowcount

    @staticmethod
    def cancel(cursor, schedule_id):
        cursor.execute("""UPDATE Scheduled_Transaction SET Status='Cancelled', Cancellation_Date=NOW()
            WHERE Schedule_ID=%s AND Status='Pending'""", (schedule_id,))
        return cursor.rowcount

    @staticmethod
    def due(cursor, run_date):
        cursor.execute("""SELECT * FROM Scheduled_Transaction WHERE Status='Pending' AND Scheduled_Date=%s
            ORDER BY Schedule_ID FOR UPDATE""", (run_date,))
        return cursor.fetchall()

    @staticmethod
    def mark_executed(cursor, schedule_id):
        cursor.execute("""UPDATE Scheduled_Transaction SET Status='Executed', Executed_Date=NOW()
            WHERE Schedule_ID=%s AND Status='Pending'""", (schedule_id,))


def _parse_scheduled_date(value):
    try:
        scheduled = datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except (TypeError, ValueError) as error:
        raise ValueError("Invalid scheduled date. Use YYYY-MM-DD.") from error
    if scheduled < date.today():
        raise ValueError("Scheduled date cannot be a past date.")
    return scheduled


def _validate_schedule(cursor, customer_id, account_number, transaction_type, beneficiary, amount):
    if transaction_type not in VALID_TYPES:
        raise ValueError("Transaction type must be Deposit, Withdrawal, or Fund Transfer.")
    try:
        customer_id = int(customer_id)
    except (TypeError, ValueError) as error:
        raise CustomerNotFoundError("Invalid Customer ID.") from error
    customer = ScheduledTransactionRepository.customer(cursor, customer_id)
    if not customer:
        raise CustomerNotFoundError("Invalid Customer ID.")
    account_number = validate_account_number(account_number)
    if customer["Account_Number"] != account_number:
        raise AccountNotFoundError("Account number does not belong to the supplied customer.")
    amount = validate_amount(amount)
    beneficiary = beneficiary.strip() if beneficiary else None
    if transaction_type == "Fund Transfer":
        if not beneficiary:
            raise AccountNotFoundError("Beneficiary account is required for Fund Transfer.")
        beneficiary = validate_account_number(beneficiary)
        if beneficiary == account_number:
            raise ValueError("Beneficiary account must be different from the source account.")
        if not ScheduledTransactionRepository.account(cursor, beneficiary):
            raise AccountNotFoundError("Beneficiary account does not exist.")
    elif beneficiary:
        raise ValueError("Beneficiary account is applicable only to Fund Transfer.")
    return customer_id, account_number, transaction_type, beneficiary, amount


def schedule_transaction(customer_id, account_number, transaction_type, amount, scheduled_date,
                         remarks="", beneficiary_account=None):
    """Create a future or today scheduled transaction and return its Schedule_ID."""
    conn = get_connection()
    if not conn:
        raise DatabaseConnectionError("Unable to connect to the database.")
    cursor = conn.cursor(dictionary=True)
    try:
        values = _validate_schedule(cursor, customer_id, account_number, transaction_type,
                                    beneficiary_account, amount)
        scheduled = _parse_scheduled_date(scheduled_date)
        schedule_id = ScheduledTransactionRepository.create(cursor, (*values, scheduled, remarks.strip() or None))
        conn.commit()
        log_audit_action("Scheduled Transaction", "Created", schedule_id,
                         f"{transaction_type} scheduled for {scheduled}")
        return schedule_id
    except mysql.connector.IntegrityError as error:
        conn.rollback()
        raise ValueError("Duplicate Schedule ID or invalid scheduled transaction data.") from error
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close(); conn.close()


def schedule_transaction_prompt():
    try:
        customer_id = input("Customer ID: ").strip()
        account = input("Account number: ").strip()
        transaction_type = input("Type (Deposit/Withdrawal/Fund Transfer): ").strip().title()
        if transaction_type.lower() == "fund transfer": transaction_type = "Fund Transfer"
        beneficiary = input("Beneficiary account (Fund Transfer only): ").strip() if transaction_type == "Fund Transfer" else None
        amount = input("Amount: ").strip()
        scheduled_date = input("Scheduled date (YYYY-MM-DD): ").strip()
        remarks = input("Remarks (optional): ").strip()
        schedule_id = schedule_transaction(customer_id, account, transaction_type, amount, scheduled_date, remarks, beneficiary)
        print(f"Scheduled transaction created. Schedule ID: {schedule_id}")
    except Exception as error:
        print("Schedule transaction error:", error)


def _show(where="", params=()):
    conn = get_connection()
    if not conn: print("Database connection error."); return
    cursor = conn.cursor()
    try:
        rows = ScheduledTransactionRepository.list(cursor, where, params)
        print_table(rows, ["ID", "Customer", "Account", "Type", "Beneficiary", "Amount", "Date", "Remarks", "Status", "Cancelled", "Executed"])
    except Exception as error:
        print("Scheduled transaction search error:", error)
    finally:
        cursor.close(); conn.close()


def view_scheduled_transactions(): _show()
def search_schedule_id(): _show("WHERE Schedule_ID=%s", (input("Schedule ID: ").strip(),))

def filter_schedule_status():
    status = input("Status (Pending/Executed/Cancelled): ").strip().title()
    if status not in VALID_STATUSES: print("Invalid status."); return
    _show("WHERE Status=%s", (status,))


def filter_scheduled_date():
    try:
        value = datetime.strptime(input("Scheduled date (YYYY-MM-DD): ").strip(), "%Y-%m-%d").date()
        _show("WHERE Scheduled_Date=%s", (value,))
    except ValueError:
        print("Invalid scheduled date. Use YYYY-MM-DD.")


def update_scheduled_transaction(schedule_id, amount, scheduled_date, remarks):
    conn = get_connection()
    if not conn: raise DatabaseConnectionError("Unable to connect to the database.")
    cursor = conn.cursor(dictionary=True)
    try:
        current = ScheduledTransactionRepository.get(cursor, schedule_id, lock=True)
        if not current: raise ValueError("Scheduled transaction not found.")
        if current["Status"] == "Executed": raise ValueError("Executed transactions cannot be edited or deleted.")
        if current["Status"] != "Pending": raise ValueError("Only Pending transactions can be updated.")
        amount = validate_amount(amount)
        scheduled = _parse_scheduled_date(scheduled_date)
        if not ScheduledTransactionRepository.update_pending(cursor, schedule_id, amount, scheduled, remarks.strip() or None):
            raise ValueError("Scheduled transaction is no longer pending.")
        conn.commit()
        log_audit_action("Scheduled Transaction", "Updated", schedule_id, "Pending scheduled transaction updated")
    except Exception:
        conn.rollback(); raise
    finally: cursor.close(); conn.close()


def update_scheduled_transaction_prompt():
    try:
        schedule_id = input("Schedule ID: ").strip()
        conn = get_connection()
        if not conn: raise DatabaseConnectionError("Unable to connect to the database.")
        cursor = conn.cursor(dictionary=True)
        try:
            current = ScheduledTransactionRepository.get(cursor, schedule_id)
        finally: cursor.close(); conn.close()
        if not current: print("Scheduled transaction not found."); return
        print("Leave a value blank to retain it.")
        amount = input(f"Amount ({current['Amount']}): ").strip() or str(current["Amount"])
        scheduled = input(f"Scheduled date ({current['Scheduled_Date']}): ").strip() or str(current["Scheduled_Date"])
        remarks = input(f"Remarks ({current['Remarks'] or ''}): ").strip() or (current["Remarks"] or "")
        update_scheduled_transaction(schedule_id, amount, scheduled, remarks)
        print("Scheduled transaction updated.")
    except Exception as error: print("Update error:", error)


def cancel_scheduled_transaction(schedule_id):
    conn = get_connection()
    if not conn: raise DatabaseConnectionError("Unable to connect to the database.")
    cursor = conn.cursor()
    try:
        if not ScheduledTransactionRepository.cancel(cursor, schedule_id):
            raise ValueError("Only Pending scheduled transactions can be cancelled.")
        conn.commit(); log_audit_action("Scheduled Transaction", "Cancelled", schedule_id, "Cancellation date stored")
    except Exception:
        conn.rollback(); raise
    finally: cursor.close(); conn.close()


def cancel_scheduled_transaction_prompt():
    try:
        schedule_id = input("Schedule ID: ").strip()
        cancel_scheduled_transaction(schedule_id); print("Scheduled transaction cancelled.")
    except Exception as error: print("Cancellation error:", error)


def _post_due_transaction(cursor, item):
    """Apply one due item and record matching transaction history rows atomically."""
    source = ScheduledTransactionRepository.account(cursor, item["Account_Number"], lock=True)
    if not source: raise AccountNotFoundError("Source account no longer exists.")
    require_active_account(source); require_complete_customer(source)
    amount = float(item["Amount"])
    source_balance = float(source["Available_Balance"] if source["Available_Balance"] is not None else source["Balance"])
    minimum = float(source["Minimum_Balance"] or 0)
    remarks = item["Remarks"] or f"Scheduled transaction #{item['Schedule_ID']}"
    transaction_type = item["Transaction_Type"]

    if transaction_type == "Deposit":
        new_balance = source_balance + amount
        cursor.execute("UPDATE Customer SET Balance=%s, Available_Balance=%s, Last_Transaction_Date=NOW() WHERE Account_Number=%s", (new_balance, new_balance, source["Account_Number"]))
        _insert_history(cursor, "SCH-DEP", source, "Deposit", amount, remarks, new_balance)
    elif transaction_type == "Withdrawal":
        if source_balance - amount < minimum: raise ValueError("Insufficient balance for scheduled withdrawal.")
        new_balance = source_balance - amount
        cursor.execute("UPDATE Customer SET Balance=%s, Available_Balance=%s, Last_Transaction_Date=NOW() WHERE Account_Number=%s", (new_balance, new_balance, source["Account_Number"]))
        _insert_history(cursor, "SCH-WDR", source, "Withdrawal", amount, remarks, new_balance)
    else:
        recipient = ScheduledTransactionRepository.account(cursor, item["Beneficiary_Account"], lock=True)
        if not recipient: raise AccountNotFoundError("Beneficiary account no longer exists.")
        require_active_account(recipient); require_complete_customer(recipient)
        if source_balance - amount < minimum: raise ValueError("Insufficient balance for scheduled fund transfer.")
        recipient_balance = float(recipient["Available_Balance"] if recipient["Available_Balance"] is not None else recipient["Balance"])
        source_new, recipient_new = source_balance - amount, recipient_balance + amount
        cursor.execute("UPDATE Customer SET Balance=%s, Available_Balance=%s, Last_Transaction_Date=NOW() WHERE Account_Number=%s", (source_new, source_new, source["Account_Number"]))
        cursor.execute("UPDATE Customer SET Balance=%s, Available_Balance=%s, Last_Transaction_Date=NOW() WHERE Account_Number=%s", (recipient_new, recipient_new, recipient["Account_Number"]))
        transfer_ref = generate_reference("SCH-TRF")
        _insert_history(cursor, "SCH-TRF-DR", source, "Transfer", amount, remarks, source_new, transfer_ref)
        _insert_history(cursor, "SCH-TRF-CR", recipient, "Transfer Credit", amount, remarks, recipient_new, transfer_ref)
        cursor.execute("""INSERT INTO Transfer_History (Transfer_Reference_Number, Sender_Account_Number,
            Receiver_Account_Number, Transfer_Amount, Transfer_Remarks) VALUES (%s,%s,%s,%s,%s)""",
                       (transfer_ref, source["Account_Number"], recipient["Account_Number"], amount, remarks))


def _insert_history(cursor, prefix, account, transaction_type, amount, remarks, balance_after, transfer_ref=None):
    cursor.execute("""INSERT INTO Transactions (Transaction_Reference_Number, Account_Number, Customer_ID,
        Transaction_Type, Amount, Transaction_Status, Transaction_Channel, Transaction_Remarks,
        Transfer_Reference_Number, Balance_After_Transaction) VALUES (%s,%s,%s,%s,%s,'Success','Scheduled',%s,%s,%s)""",
        (generate_reference(prefix), account["Account_Number"], account["Customer_ID"], transaction_type,
         amount, remarks, transfer_ref, balance_after))


def process_scheduled_transactions(run_date=None):
    """Execute every Pending transaction due on *run_date* (today by default).

    Failed items remain Pending so they can be corrected and retried; execution
    errors for one item do not roll back successfully processed items.
    """
    run_date = run_date or date.today()
    if isinstance(run_date, str): run_date = _parse_scheduled_date(run_date)
    conn = get_connection()
    if not conn: raise DatabaseConnectionError("Unable to connect to the database.")
    cursor = conn.cursor(dictionary=True)
    executed, failed = [], []
    try:
        due = ScheduledTransactionRepository.due(cursor, run_date)
        for item in due:
            try:
                _post_due_transaction(cursor, item)
                ScheduledTransactionRepository.mark_executed(cursor, item["Schedule_ID"])
                conn.commit(); executed.append(item["Schedule_ID"])
                log_audit_action("Scheduled Transaction", "Executed", item["Schedule_ID"], f"Executed on {run_date}")
            except Exception as error:
                conn.rollback(); failed.append((item["Schedule_ID"], str(error)))
        return {"executed": executed, "failed": failed}
    finally: cursor.close(); conn.close()


def process_scheduled_transactions_prompt():
    try:
        result = process_scheduled_transactions()
        print(f"Processed {len(result['executed'])} scheduled transaction(s).")
        for schedule_id, error in result["failed"]: print(f"Schedule {schedule_id} remains Pending: {error}")
    except Exception as error: print("Scheduled processing error:", error)


def scheduled_transaction_menu():
    actions = {"1": schedule_transaction_prompt, "2": view_scheduled_transactions, "3": search_schedule_id,
               "4": filter_schedule_status, "5": filter_scheduled_date, "6": update_scheduled_transaction_prompt,
               "7": cancel_scheduled_transaction_prompt, "8": process_scheduled_transactions_prompt}
    while True:
        print_menu("SCHEDULED TRANSACTIONS", [(1, "Schedule transaction"), (2, "View all"),
                   (3, "Search by Schedule ID"), (4, "Filter by status"), (5, "Filter by scheduled date"),
                   (6, "Update pending transaction"), (7, "Cancel pending transaction"),
                   (8, "Process today's scheduled transactions")])
        choice = input("Choice: ").strip()
        if choice == "9": return
        action = actions.get(choice)
        action() if action else print("Invalid choice.")
