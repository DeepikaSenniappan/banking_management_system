"""Fund-transfer workflow with shared validation and daily account-type limits."""

from audit import generate_reference, log_audit_action
from database import get_connection
from transaction_rules import enforce_daily_transfer_limit, require_active_account, require_complete_customer
from validations import validate_amount, validate_transaction_channel, validate_account_number
from exceptions import AccountNotFoundError, TransactionProcessingError
from utils import print_menu


def _get_account(cursor, account_number):
    cursor.execute("""SELECT Customer_ID, Customer_Name, Account_Number, Account_Type, Balance,
        Available_Balance, Minimum_Balance, Account_Status, Is_Frozen, Mobile_Number, Email, Address, KYC_Status
        FROM Customer WHERE Account_Number=%s FOR UPDATE""", (account_number,))
    return cursor.fetchone()


def _record_transaction(cursor, reference, account, amount, channel, remarks, transfer_reference, transaction_type, balance_after):
    cursor.execute("""INSERT INTO Transactions
        (Transaction_Reference_Number, Account_Number, Customer_ID, Transaction_Type, Amount,
         Transaction_Status, Transaction_Channel, Transaction_Remarks, Transfer_Reference_Number, Balance_After_Transaction)
        VALUES (%s,%s,%s,%s,%s,'Success',%s,%s,%s,%s)""",
        (reference, account["Account_Number"], account["Customer_ID"], transaction_type, amount, channel, remarks, transfer_reference, balance_after))


def _print_receipt(reference, sender, receiver, amount, remarks, sender_balance, receiver_balance):
    """Print a portable transfer receipt after the transaction has committed."""
    print("\n========== FUND TRANSFER RECEIPT ==========")
    print(f"Transfer reference : {reference}")
    print(f"Sender             : {sender['Customer_Name']} ({sender['Account_Number']})")
    print(f"Receiver           : {receiver['Customer_Name']} ({receiver['Account_Number']})")
    print(f"Amount             : Rs. {amount:.2f}")
    print(f"Remarks            : {remarks}")
    print(f"Sender balance     : Rs. {sender_balance:.2f}")
    print(f"Receiver balance   : Rs. {receiver_balance:.2f}")


def transfer_amount():
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor(dictionary=True)
    try:
        sender_number = validate_account_number(input("Enter Sender Account Number: ").strip())
        receiver_number = validate_account_number(input("Enter Receiver Account Number: ").strip())
        if sender_number == receiver_number:
            raise ValueError("Sender and receiver accounts cannot be the same.")
        sender = _get_account(cursor, sender_number)
        receiver = _get_account(cursor, receiver_number)
        if not sender or not receiver:
            raise AccountNotFoundError("Invalid sender or receiver account number.")
        require_active_account(sender); require_active_account(receiver)
        require_complete_customer(sender); require_complete_customer(receiver)
        amount = validate_amount(input("Enter Transfer Amount: ").strip())
        available = float(sender["Available_Balance"] if sender["Available_Balance"] is not None else sender["Balance"])
        minimum = float(sender["Minimum_Balance"] or 0)
        if available - amount < minimum:
            raise ValueError("Insufficient balance: transfer would breach the minimum balance.")
        enforce_daily_transfer_limit(cursor, sender, amount)
        channel = validate_transaction_channel(input("Channel (Branch/ATM/Online/UPI): ").strip())
        remarks = input("Remarks (optional): ").strip() or "Fund Transfer"
        receiver_available = float(receiver["Available_Balance"] if receiver["Available_Balance"] is not None else receiver["Balance"])
        sender_new_balance = available - amount
        receiver_new_balance = receiver_available + amount
        print("\n========== TRANSFER CONFIRMATION ==========")
        print(f"Sender   : {sender['Customer_Name']} | {sender['Account_Number']} | Available balance: Rs. {available:.2f}")
        print(f"Receiver : {receiver['Customer_Name']} | {receiver['Account_Number']} | Available balance: Rs. {receiver_available:.2f}")
        print(f"Amount   : Rs. {amount:.2f}\nRemarks  : {remarks}")
        if input(f"Transfer Rs. {amount:.2f}? (Y/N): ").strip().lower() not in {"y", "yes"}:
            print("Transfer cancelled."); return
        transfer_ref, debit_ref, credit_ref = generate_reference("TRF"), generate_reference("TRF-DR"), generate_reference("TRF-CR")
        cursor.execute("""UPDATE Customer SET Balance=Balance-%s, Available_Balance=COALESCE(Available_Balance, Balance)-%s,
            Last_Transaction_Date=NOW() WHERE Account_Number=%s""", (amount, amount, sender_number))
        cursor.execute("""UPDATE Customer SET Balance=Balance+%s, Available_Balance=COALESCE(Available_Balance, Balance)+%s,
            Last_Transaction_Date=NOW() WHERE Account_Number=%s""", (amount, amount, receiver_number))
        _record_transaction(cursor, debit_ref, sender, amount, channel, remarks, transfer_ref, "Transfer", sender_new_balance)
        _record_transaction(cursor, credit_ref, receiver, amount, channel, remarks, transfer_ref, "Transfer Credit", receiver_new_balance)
        cursor.execute("""INSERT INTO Transfer_History (Transfer_Reference_Number, Sender_Account_Number,
            Receiver_Account_Number, Transfer_Amount, Transfer_Remarks) VALUES (%s,%s,%s,%s,%s)""",
            (transfer_ref, sender_number, receiver_number, amount, remarks))
        conn.commit()
        log_audit_action("Transfer", "Fund transfer", transfer_ref, remarks,
                         previous_value=f"{sender_number} balance={available:.2f}",
                         updated_value=f"{sender_number} debited; {receiver_number} credited")
        print(f"Fund transfer successful. Reference: {transfer_ref}")
        print(f"Updated sender balance: Rs. {sender_new_balance:.2f}; updated receiver balance: Rs. {receiver_new_balance:.2f}")
        _print_receipt(transfer_ref, sender, receiver, amount, remarks, sender_new_balance, receiver_new_balance)
    except (ValueError, AccountNotFoundError) as error:
        conn.rollback(); print("Transfer error:", error)
    except Exception as error:
        conn.rollback(); print("Transfer processing error:", TransactionProcessingError(str(error)))
    finally:
        cursor.close(); conn.close()


def transfer_menu():
    while True:
        print_menu("FUND TRANSFER", [(1, "Transfer amount")])
        choice = input("Choice: ").strip()
        if choice == "1": transfer_amount()
        elif choice == "2": return
        else: print("Invalid choice.")
