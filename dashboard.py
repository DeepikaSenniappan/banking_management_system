from database import get_connection


def banking_dashboard():
    conn = get_connection()
    if conn is None: return
    cursor = conn.cursor()
    try:
        metrics = {
            "Total Customers": "SELECT COUNT(*) FROM Customer",
            "Active Customers": "SELECT COUNT(*) FROM Customer WHERE Account_Status='Active'",
            "Frozen Accounts": "SELECT COUNT(*) FROM Customer WHERE Is_Frozen=1",
            "Today's Transactions": "SELECT COUNT(*) FROM Transactions WHERE DATE(Transaction_DateTime)=CURDATE()",
            "Total Deposits": "SELECT COALESCE(SUM(Amount),0) FROM Transactions WHERE Transaction_Type='Deposit' AND Transaction_Status='Success'",
            "Total Withdrawals": "SELECT COALESCE(SUM(Amount),0) FROM Transactions WHERE Transaction_Type='Withdrawal' AND Transaction_Status='Success'",
            "Active Loans": "SELECT COUNT(*) FROM Loan WHERE Loan_Status='Approved'",
            "Active Fixed Deposits": "SELECT COUNT(*) FROM Fixed_Deposit WHERE FD_Status='Active'",
            "Pending Loan Requests": "SELECT COUNT(*) FROM Loan WHERE Loan_Status='Pending'",
        }
        print("\n========== BANKING DASHBOARD ==========")
        for title, query in metrics.items(): cursor.execute(query); print(f"{title:<28}: {cursor.fetchone()[0]}")
        print("\nBranch-wise customer count")
        cursor.execute("SELECT b.Branch_Name, COUNT(c.Customer_ID) FROM Branch b LEFT JOIN Customer c ON c.Branch_ID=b.Branch_ID GROUP BY b.Branch_ID, b.Branch_Name")
        print(*(cursor.fetchall() or ["No branch records."]), sep="\n")
        print("\nBranch-wise revenue (transaction volume)")
        cursor.execute("SELECT b.Branch_Name, COALESCE(SUM(t.Amount),0) FROM Branch b LEFT JOIN Customer c ON c.Branch_ID=b.Branch_ID LEFT JOIN Transactions t ON t.Account_Number=c.Account_Number AND t.Transaction_Status='Success' GROUP BY b.Branch_ID,b.Branch_Name")
        print(*(cursor.fetchall() or ["No branch records."]), sep="\n")
    except Exception as error: print("Dashboard Error:", error)
    finally: cursor.close(); conn.close()
