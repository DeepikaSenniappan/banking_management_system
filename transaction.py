"""Transaction history and safe reversal of an account's latest successful transaction."""

from audit import generate_reference, log_audit_action
from database import get_connection
from validations import validate_reversal_reason
from utils import print_menu


def _show(query, params=()):
    conn = get_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        cursor.execute(query, params); rows = cursor.fetchall()
        print(*rows, sep="\n") if rows else print("No transactions found.")
    finally: cursor.close(); conn.close()


STATUS_SQL = "CASE WHEN COALESCE(Reversed, 0)=1 THEN 'Reversed' ELSE Transaction_Status END"


def view_all_transactions():
    _show(f"SELECT Transaction_Reference_Number, Account_Number, Transaction_Type, Amount, {STATUS_SQL} AS Status, Transaction_Remarks, Transaction_DateTime FROM Transactions ORDER BY Transaction_DateTime DESC, Transaction_ID DESC LIMIT 50")


def search_by_account():
    _show(f"SELECT Transaction_Reference_Number, Transaction_Type, Amount, {STATUS_SQL} AS Status, Transaction_Remarks, Transaction_DateTime FROM Transactions WHERE Account_Number=%s ORDER BY Transaction_DateTime DESC, Transaction_ID DESC", (input("Account number: ").strip(),))
def search_by_reference_number():
    _show(f"SELECT Transaction_Reference_Number, Account_Number, Transaction_Type, Amount, {STATUS_SQL} AS Status, Transaction_Remarks, Transaction_DateTime, Balance_After_Transaction FROM Transactions WHERE Transaction_Reference_Number=%s", (input("Reference number: ").strip(),))
def transactions_between_dates():
    _show(f"SELECT Transaction_Reference_Number, Account_Number, Transaction_Type, Amount, {STATUS_SQL} AS Status, Transaction_Remarks, Transaction_DateTime FROM Transactions WHERE Transaction_DateTime >= %s AND Transaction_DateTime < DATE_ADD(%s, INTERVAL 1 DAY) ORDER BY Transaction_DateTime DESC, Transaction_ID DESC", (input("From YYYY-MM-DD: ").strip(), input("To YYYY-MM-DD: ").strip()))


def failed_transaction_history():
    _show("SELECT Transaction_Reference_Number, Account_Number, Transaction_Type, Amount, Transaction_Status, Transaction_Remarks, Transaction_DateTime FROM Transactions WHERE Transaction_Status='Failed' ORDER BY Transaction_DateTime DESC, Transaction_ID DESC")


def mini_statement():
    """Show the newest 20 postings, including the saved balance after each posting."""
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor(dictionary=True)
    try:
        account = input("Account number: ").strip()
        cursor.execute("SELECT Account_Number, Available_Balance, Balance FROM Customer WHERE Account_Number=%s", (account,))
        customer = cursor.fetchone()
        if not customer:
            print("Invalid account number.")
            return
        cursor.execute("""SELECT Transaction_ID, Transaction_Reference_Number, Transaction_DateTime,
            Transaction_Type, Amount, Transaction_Status, COALESCE(Reversed, 0) AS Reversed,
            Balance_After_Transaction FROM Transactions WHERE Account_Number=%s
            ORDER BY Transaction_DateTime DESC, Transaction_ID DESC LIMIT 20""", (account,))
        rows = cursor.fetchall()
        if not rows:
            print("No transactions are available for this account.")
            return
        fallback = float(customer["Available_Balance"] if customer["Available_Balance"] is not None else customer["Balance"])
        print("\n========== MINI STATEMENT (LAST 20) ==========")
        print("Transaction ID | Date & Time | Type (Status) | Amount | Available Balance")
        for row in rows:
            balance = fallback if row["Balance_After_Transaction"] is None else float(row["Balance_After_Transaction"])
            # Older databases store Reversed as the strings "Yes" / "No".
            # bool("No") is True in Python, so normalize the legacy value.
            reversed_value = str(row["Reversed"] or "").strip().lower()
            is_reversed = reversed_value in {"1", "true", "yes"}
            status = "Reversed" if is_reversed else row["Transaction_Status"]
            print(f"{row['Transaction_ID']} | {row['Transaction_DateTime']} | {row['Transaction_Type']} ({status}) | Rs. {float(row['Amount']):.2f} | Rs. {balance:.2f}")
    except Exception as error:
        print("Mini statement error:", error)
    finally:
        cursor.close(); conn.close()


def customer_transaction_summary():
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor(dictionary=True)
    try:
        account = input("Account number: ").strip()
        cursor.execute("SELECT Customer_Name, Account_Number, Available_Balance, Balance FROM Customer WHERE Account_Number=%s", (account,))
        customer = cursor.fetchone()
        if not customer:
            print("Invalid account number.")
            return
        cursor.execute("""SELECT
            COALESCE(SUM(CASE WHEN Transaction_Type='Deposit' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN Amount ELSE 0 END),0) AS deposits,
            COALESCE(SUM(CASE WHEN Transaction_Type='Withdrawal' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN Amount ELSE 0 END),0) AS withdrawals,
            COALESCE(SUM(CASE WHEN Transaction_Type='Transfer' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN Amount ELSE 0 END),0) AS transfers,
            MAX(Transaction_DateTime) AS last_transaction_date, COUNT(*) AS transaction_count
            FROM Transactions WHERE Account_Number=%s""", (account,))
        values = cursor.fetchone()
        balance = customer['Available_Balance'] if customer['Available_Balance'] is not None else customer['Balance']
        print("\n========== CUSTOMER TRANSACTION SUMMARY ==========")
        print(f"Customer              : {customer['Customer_Name']} ({customer['Account_Number']})")
        print(f"Total Deposits        : Rs. {float(values['deposits']):.2f}")
        print(f"Total Withdrawals     : Rs. {float(values['withdrawals']):.2f}")
        print(f"Total Fund Transfers  : Rs. {float(values['transfers']):.2f}")
        print(f"Current Balance       : Rs. {float(balance):.2f}")
        print(f"Last Transaction Date : {values['last_transaction_date'] or 'No transactions'}")
        print(f"Number of Transactions: {values['transaction_count']}")
    except Exception as error:
        print("Transaction summary error:", error)
    finally:
        cursor.close(); conn.close()


def _insert_reversal(cursor, original, reference, reason):
    cursor.execute("""INSERT INTO Transactions (Transaction_Reference_Number, Account_Number, Customer_ID,
        Transaction_Type, Amount, Transaction_Status, Transaction_Channel, Transaction_Remarks,
        Reversed_Reference_Number, Transfer_Reference_Number)
        VALUES (%s,%s,%s,'Reversal',%s,'Success','System',%s,%s,%s)""",
        (reference, original["Account_Number"], original["Customer_ID"], original["Amount"],
         f"Reversal of {original['Transaction_Reference_Number']}: {reason}",
         original["Transaction_Reference_Number"], original.get("Transfer_Reference_Number")))


def reverse_last_successful_transaction():
    """Reverse exactly the latest non-reversed success, with balance and history updated atomically."""
    conn = get_connection()
    if conn is None: return
    cursor = conn.cursor(dictionary=True)
    try:
        account_number = input("Account number: ").strip()
        cursor.execute("""SELECT * FROM Transactions WHERE Account_Number=%s AND Transaction_Status='Success'
            AND Transaction_Type <> 'Reversal' AND COALESCE(Reversed, 0)=0
            ORDER BY Transaction_DateTime DESC, Transaction_ID DESC LIMIT 1 FOR UPDATE""", (account_number,))
        transaction = cursor.fetchone()
        if not transaction:
            print("No successful transaction is available to reverse."); return
        print(f"Latest transaction: {transaction['Transaction_Reference_Number']} | {transaction['Transaction_Type']} | Rs. {transaction['Amount']}")
        reason = validate_reversal_reason(input("Reversal reason: "))
        txn_type, amount = transaction["Transaction_Type"], float(transaction["Amount"])
        reversal_ref = generate_reference("REV")
        if txn_type == "Deposit":
            cursor.execute("UPDATE Customer SET Balance=Balance-%s, Available_Balance=COALESCE(Available_Balance, Balance)-%s WHERE Account_Number=%s AND Balance >= %s", (amount, amount, account_number, amount))
            if cursor.rowcount != 1: raise ValueError("Deposit cannot be reversed because it would create a negative balance.")
            _insert_reversal(cursor, transaction, reversal_ref, reason)
        elif txn_type == "Withdrawal":
            cursor.execute("UPDATE Customer SET Balance=Balance+%s, Available_Balance=COALESCE(Available_Balance, Balance)+%s WHERE Account_Number=%s", (amount, amount, account_number))
            _insert_reversal(cursor, transaction, reversal_ref, reason)
        elif txn_type == "Transfer":
            transfer_ref = transaction.get("Transfer_Reference_Number")
            transfer = None
            if transfer_ref:
                cursor.execute("SELECT * FROM Transfer_History WHERE Transfer_Reference_Number=%s FOR UPDATE", (transfer_ref,))
                transfer = cursor.fetchone()
            if not transfer:
                # Older records predate Transfer_Reference_Number.  Ask for the
                # counterparty so both balances can still be reversed safely.
                receiver_account = input("Legacy transfer: enter receiver account number: ").strip()
                if not receiver_account or receiver_account == account_number:
                    raise ValueError("A valid receiver account different from the sender is required.")
                cursor.execute("SELECT Account_Number FROM Customer WHERE Account_Number=%s FOR UPDATE", (receiver_account,))
                if not cursor.fetchone():
                    raise ValueError("Receiver account was not found.")
                transfer = {"Sender_Account_Number": account_number, "Receiver_Account_Number": receiver_account}
                transfer_ref = f"LEGACY-{transaction['Transaction_Reference_Number']}"
            cursor.execute("UPDATE Customer SET Balance=Balance-%s, Available_Balance=COALESCE(Available_Balance, Balance)-%s WHERE Account_Number=%s AND Balance >= %s", (amount, amount, transfer["Receiver_Account_Number"], amount))
            if cursor.rowcount != 1: raise ValueError("Transfer cannot be reversed because the receiving account lacks sufficient funds.")
            cursor.execute("UPDATE Customer SET Balance=Balance+%s, Available_Balance=COALESCE(Available_Balance, Balance)+%s WHERE Account_Number=%s", (amount, amount, transfer["Sender_Account_Number"]))
            paired = None
            if transaction.get("Transfer_Reference_Number"):
                cursor.execute("""SELECT * FROM Transactions WHERE Transfer_Reference_Number=%s
                    AND Account_Number<>%s AND Transaction_Type IN ('Transfer', 'Transfer Credit') FOR UPDATE""",
                    (transaction["Transfer_Reference_Number"], transaction["Account_Number"]))
                paired = cursor.fetchone()
            _insert_reversal(cursor, transaction, reversal_ref, reason)
            if paired: _insert_reversal(cursor, paired, generate_reference("REV"), reason)
            if transaction.get("Transfer_Reference_Number"):
                cursor.execute("UPDATE Transactions SET Reversed=1, Reversal_Reason=%s, Reversal_Date=NOW(), Reversed_Reference_Number=%s WHERE Transfer_Reference_Number=%s AND Transaction_Type IN ('Transfer', 'Transfer Credit')", (reason, reversal_ref, transaction["Transfer_Reference_Number"]))
            else:
                cursor.execute("UPDATE Transactions SET Reversed=1, Reversal_Reason=%s, Reversal_Date=NOW(), Reversed_Reference_Number=%s WHERE Transaction_ID=%s", (reason, reversal_ref, transaction["Transaction_ID"]))
            conn.commit()
            log_audit_action("Transaction", "Transfer reversed", transaction["Transaction_Reference_Number"], reason,
                             previous_value=f"Transfer {transfer_ref} successful", updated_value=f"Reversal {reversal_ref}")
            print(f"Transaction reversed successfully. Reversal reference: {reversal_ref}"); return
        else:
            raise ValueError("This transaction type cannot be reversed.")
        cursor.execute("UPDATE Transactions SET Reversed=1, Reversal_Reason=%s, Reversal_Date=NOW(), Reversed_Reference_Number=%s WHERE Transaction_ID=%s", (reason, reversal_ref, transaction["Transaction_ID"]))
        conn.commit()
        log_audit_action("Transaction", "Transaction reversed", transaction["Transaction_Reference_Number"], reason,
                         previous_value=f"{txn_type} Rs. {amount:.2f}", updated_value=f"Reversal {reversal_ref}")
        print(f"Transaction reversed successfully. Reversal reference: {reversal_ref}")
    except Exception as error:
        conn.rollback(); print("Reversal failed:", error)
    finally: cursor.close(); conn.close()


def transaction_menu():
    actions = {"1": view_all_transactions, "2": search_by_account, "3": search_by_reference_number,
               "4": transactions_between_dates, "5": failed_transaction_history, "6": reverse_last_successful_transaction,
               "7": mini_statement, "8": customer_transaction_summary}
    while True:
        print_menu("TRANSACTION HISTORY", [
            (1, "Recent transactions"), (2, "By account"), (3, "By reference"),
            (4, "Date range"), (5, "Failed history"), (6, "Reverse latest successful transaction"),
            (7, "Mini statement (last 20)"), (8, "Customer transaction summary"),
        ])
        choice = input("Choice: ").strip()
        if choice == "9": return
        action = actions.get(choice); action() if action else print("Invalid choice.")
