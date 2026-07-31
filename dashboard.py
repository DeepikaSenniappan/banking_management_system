from database import get_connection


def banking_dashboard():
    conn = get_connection()
    if conn is None: return
    cursor = conn.cursor()
    try:
        metrics = {
            "Total Customers": "SELECT COUNT(*) FROM Customer",
            "Active Accounts": "SELECT COUNT(*) FROM Customer WHERE Account_Status='Active' AND COALESCE(Is_Frozen,0)=0",
            "Inactive Accounts": "SELECT COUNT(*) FROM Customer WHERE Account_Status='Inactive'",
            "Blocked Accounts": "SELECT COUNT(*) FROM Customer WHERE Account_Status='Blocked' OR COALESCE(Is_Frozen,0)=1",
            "Today's Deposits": "SELECT COALESCE(SUM(Amount),0) FROM Transactions WHERE Transaction_Type='Deposit' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 AND DATE(Transaction_DateTime)=CURDATE()",
            "Today's Withdrawals": "SELECT COALESCE(SUM(Amount),0) FROM Transactions WHERE Transaction_Type='Withdrawal' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0 AND DATE(Transaction_DateTime)=CURDATE()",
            "Today's Fund Transfers": "SELECT COALESCE(SUM(Transfer_Amount),0) FROM Transfer_History WHERE DATE(Transfer_DateTime)=CURDATE()",
            "Total Transactions": "SELECT COUNT(*) FROM Transactions",
            "Total Available Bank Balance": "SELECT COALESCE(SUM(Available_Balance),0) FROM Customer",
            "Total Scheduled Transactions": "SELECT COUNT(*) FROM Scheduled_Transaction",
            "Pending Scheduled Transactions": "SELECT COUNT(*) FROM Scheduled_Transaction WHERE Status='Pending'",
            "Executed Scheduled Transactions": "SELECT COUNT(*) FROM Scheduled_Transaction WHERE Status='Executed'",
            "Cancelled Scheduled Transactions": "SELECT COUNT(*) FROM Scheduled_Transaction WHERE Status='Cancelled'",
            "Today's Scheduled Transactions": "SELECT COUNT(*) FROM Scheduled_Transaction WHERE Scheduled_Date=CURDATE()",
        }
        print("\n========== BANKING DASHBOARD ==========")
        for title, query in metrics.items(): cursor.execute(query); print(f"{title:<28}: {cursor.fetchone()[0]}")
        print("\nRecent Transactions")
        cursor.execute("""SELECT Transaction_Reference_Number, Account_Number, Transaction_Type,
            Amount, CASE WHEN COALESCE(Reversed, 0)=1 THEN 'Reversed' ELSE Transaction_Status END AS Transaction_Status,
            Transaction_DateTime FROM Transactions
            ORDER BY Transaction_DateTime DESC, Transaction_ID DESC LIMIT 10""")
        print(*(cursor.fetchall() or ["No transactions found."]), sep="\n")
    except Exception as error: print("Dashboard Error:", error)
    finally: cursor.close(); conn.close()
