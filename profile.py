"""Customer profile enriched with current banking activity metrics."""
from database import get_connection
from utils import print_menu, print_header, print_fields


def customer_profile():
    conn = get_connection()
    if not conn: return
    cursor = conn.cursor(dictionary=True)
    try:
        customer_id = input("Customer ID: ").strip()
        cursor.execute("""SELECT Customer_ID, Customer_Name, Account_Number, Account_Type, Mobile_Number,
            Email, Address, City, State, PIN_Code, Date_Of_Birth, Occupation, Annual_Income,
            COALESCE(Available_Balance, Balance) AS Available_Balance, Account_Status,
            Account_Opening_Date, Last_Updated_At, Last_Login_Date, Last_Transaction_Date
            FROM Customer WHERE Customer_ID=%s""", (customer_id,))
        customer = cursor.fetchone()
        if not customer: print("Customer not found."); return
        account = customer['Account_Number']
        cursor.execute("""SELECT COUNT(*) transaction_count,
            COALESCE(SUM(CASE WHEN Transaction_Type='Deposit' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN Amount ELSE 0 END),0) deposited,
            COALESCE(SUM(CASE WHEN Transaction_Type='Withdrawal' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 THEN Amount ELSE 0 END),0) withdrawn
            FROM Transactions WHERE Account_Number=%s""", (account,))
        totals = cursor.fetchone()
        cursor.execute("SELECT MAX(Transaction_DateTime) AS latest_transaction FROM Transactions WHERE Account_Number=%s", (account,))
        latest_transaction = cursor.fetchone()['latest_transaction'] or customer['Last_Transaction_Date']
        cursor.execute("SELECT COUNT(*) FROM Loan WHERE Customer_ID=%s AND Loan_Status='Approved'", (customer_id,))
        active_loans = cursor.fetchone()['COUNT(*)']
        cursor.execute("SELECT COUNT(*) FROM Fixed_Deposit WHERE Customer_ID=%s AND FD_Status='Active'", (customer_id,))
        active_fds = cursor.fetchone()['COUNT(*)']
        print_header("CUSTOMER PROFILE")
        print_fields([
            ("Customer ID", customer['Customer_ID']), ("Customer Name", customer['Customer_Name']),
            ("Account Number", account), ("Account Type", customer['Account_Type']),
            ("Mobile / Email", f"{customer['Mobile_Number']} / {customer['Email']}"),
            ("Address", customer['Address'] or 'Not provided'),
            ("City / State / PIN", f"{customer['City'] or '-'} / {customer['State'] or '-'} / {customer['PIN_Code'] or '-'}"),
            ("Date of Birth", customer['Date_Of_Birth'] or 'Not provided'),
            ("Occupation", customer['Occupation'] or 'Not provided'),
            ("Annual Income", f"Rs. {float(customer['Annual_Income'] or 0):.2f}"),
            ("Account Status", customer['Account_Status']),
            ("Current Balance", f"Rs. {float(customer['Available_Balance'] or 0):.2f}"),
            ("Account Created", customer['Account_Opening_Date']),
            ("Last Updated", customer['Last_Updated_At']),
            ("Last Login Date", customer['Last_Login_Date'] or 'Not recorded'),
            ("Last Transaction Date", latest_transaction or 'No transactions'),
            ("Total Number Transactions", totals['transaction_count']),
            ("Total Deposited Amount", f"Rs. {float(totals['deposited']):.2f}"),
            ("Total Withdrawn Amount", f"Rs. {float(totals['withdrawn']):.2f}"),
            ("Active Loan Count", active_loans), ("Active Fixed Deposit Count", active_fds),
        ])
    except Exception as error: print("Profile error:", error)
    finally: cursor.close(); conn.close()


def profile_menu():
    while True:
        print_menu("CUSTOMER PROFILE", [(1, "View customer profile")])
        choice = input("Choice: ").strip()
        if choice == '1': customer_profile()
        elif choice == '2': return
        else: print("Invalid choice.")
