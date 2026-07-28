"""Date-range account statements with complete transaction detail."""
from datetime import date, timedelta
from database import get_connection
from utils import print_menu


def _range(choice):
    if choice == "1": return date.today() - timedelta(days=6), date.today()
    if choice == "2": return date.today() - timedelta(days=29), date.today()
    if choice == "3": return input("From date (YYYY-MM-DD): ").strip(), input("To date (YYYY-MM-DD): ").strip()
    raise ValueError("Invalid statement range.")


def account_statement():
    conn = get_connection()
    if not conn: return
    cursor = conn.cursor(dictionary=True)
    try:
        account = input("Account number: ").strip()
        print("1. Last 7 days\n2. Last 30 days\n3. Custom date range")
        start, end = _range(input("Statement range: ").strip())
        cursor.execute("SELECT Customer_Name, Account_Number, Account_Type, Mobile_Number, Email, Balance FROM Customer WHERE Account_Number=%s", (account,))
        customer = cursor.fetchone()
        if not customer: print("Customer not found."); return
        cursor.execute("""SELECT Transaction_Reference_Number, Transaction_Type, Amount, Transaction_Status,
            COALESCE(Reversed,0) Reversed, Transaction_Channel, Transaction_Remarks, Transaction_DateTime
            FROM Transactions WHERE Account_Number=%s AND Transaction_DateTime >= %s AND Transaction_DateTime < DATE_ADD(%s, INTERVAL 1 DAY)
            ORDER BY Transaction_DateTime, Transaction_ID""", (account, start, end))
        rows = cursor.fetchall()
        cursor.execute("""SELECT COALESCE(SUM(CASE WHEN Transaction_Type='Deposit' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN Amount ELSE 0 END),0) deposits,
            COALESCE(SUM(CASE WHEN Transaction_Type='Withdrawal' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN Amount ELSE 0 END),0) withdrawals,
            COALESCE(SUM(CASE WHEN Transaction_Type='Transfer' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN Amount ELSE 0 END),0) transfers
            FROM Transactions WHERE Account_Number=%s AND Transaction_DateTime >= %s AND Transaction_DateTime < DATE_ADD(%s, INTERVAL 1 DAY)""", (account, start, end))
        totals = cursor.fetchone()
        interval_net = float(totals['deposits']) - float(totals['withdrawals']) - float(totals['transfers'])
        cursor.execute("""SELECT COALESCE(SUM(CASE WHEN Transaction_Type IN ('Deposit','Transfer Credit') AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN Amount
            WHEN Transaction_Type IN ('Withdrawal','Transfer') AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN -Amount ELSE 0 END),0) AS net_after_end
            FROM Transactions WHERE Account_Number=%s AND Transaction_DateTime >= DATE_ADD(%s, INTERVAL 1 DAY)""", (account, end))
        closing = float(customer['Balance']) - float(cursor.fetchone()['net_after_end'])
        opening = closing - interval_net
        print("\n========== ACCOUNT STATEMENT ==========")
        print(f"Customer Details  : {customer['Customer_Name']} | {customer['Mobile_Number']} | {customer['Email']}")
        print(f"Account Number    : {customer['Account_Number']} ({customer['Account_Type']})")
        print(f"Period            : {start} to {end}\nOpening Balance   : Rs. {opening:.2f}")
        print(f"Total Deposits    : Rs. {float(totals['deposits']):.2f}\nTotal Withdrawals : Rs. {float(totals['withdrawals']):.2f}")
        print(f"Total Transfers   : Rs. {float(totals['transfers']):.2f}\nClosing Balance   : Rs. {closing:.2f}")
        print("\nDate & Time | Reference | Type | Amount | Status | Remarks")
        for row in rows:
            status = 'Reversed' if row['Reversed'] else row['Transaction_Status']
            print(f"{row['Transaction_DateTime']} | {row['Transaction_Reference_Number']} | {row['Transaction_Type']} | Rs. {float(row['Amount']):.2f} | {status} | {row['Transaction_Remarks'] or ''}")
        if not rows: print("No transactions in this period.")
    except Exception as error: print("Statement error:", error)
    finally: cursor.close(); conn.close()


def statement_menu():
    while True:
        print_menu("ACCOUNT STATEMENT", [(1, "Generate statement")])
        choice = input("Choice: ").strip()
        if choice == '1': account_statement()
        elif choice == '2': return
        else: print("Invalid choice.")
