from database import get_connection
from utils import print_header, print_table


# ==========================================
# COMMON REPORT FUNCTION
# ==========================================

def run_report(title, query, params=None):

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        records = cursor.fetchall()
        headers = [column[0].replace("_", " ") for column in cursor.description]

        print_header(title)
        print_table(records, headers)

    except Exception as e:

        print("Report Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# CUSTOMER REPORT
# ==========================================

def customer_report():

    run_report(

        "CUSTOMER REPORT",

        """
        SELECT

            Customer_ID,
            Customer_Name,
            Account_Number,
            Mobile_Number,
            Email,
            Balance,
            Account_Status

        FROM Customer

        ORDER BY Customer_Name
        """

    )


# ==========================================
# BRANCH REPORT
# ==========================================

def branch_report():

    run_report(

        "BRANCH REPORT",

        """
        SELECT

            Branch_ID,
            Branch_Name,
            Branch_Address,
            IFSC_Code

        FROM Branch

        ORDER BY Branch_Name
        """

    )


# ==========================================
# TRANSACTION REPORT
# ==========================================

def transaction_report():

    run_report(

        "TRANSACTION REPORT",

        """
        SELECT

            t.Transaction_ID,
            t.Transaction_Reference_Number,
            c.Customer_Name,
            t.Account_Number,
            t.Transaction_Type,
            t.Amount,
            t.Transaction_Channel,
            t.Transaction_DateTime

        FROM Transactions t

        JOIN Customer c

        ON t.Account_Number = c.Account_Number

        ORDER BY t.Transaction_DateTime DESC
        """

    )
# ==========================================
# LOAN REPORT
# ==========================================

def loan_report():

    run_report(

        "LOAN REPORT",

        """
        SELECT

            l.Loan_ID,
            l.Loan_Reference_Number,
            c.Customer_Name,
            l.Loan_Type,
            l.Loan_Amount,
            l.Interest_Rate,
            l.EMI_Amount,
            l.Loan_Status,
            l.Approval_Date

        FROM Loan l

        JOIN Customer c

        ON l.Customer_ID = c.Customer_ID

        ORDER BY l.Loan_Amount DESC
        """

    )


# ==========================================
# FIXED DEPOSIT REPORT
# ==========================================

def fixed_deposit_report():

    run_report(

        "FIXED DEPOSIT REPORT",

        """
        SELECT

            fd.FD_ID,
            fd.FD_Reference_Number,
            c.Customer_Name,
            fd.Deposit_Amount,
            fd.Interest_Rate,
            fd.Maturity_Amount,
            fd.FD_Status,
            fd.Maturity_Date

        FROM Fixed_Deposit fd

        JOIN Customer c

        ON fd.Customer_ID = c.Customer_ID

        ORDER BY fd.Deposit_Amount DESC
        """

    )


# ==========================================
# TOP 10 CUSTOMERS BY BALANCE
# ==========================================

def top_customers_report():

    run_report(

        "TOP 10 CUSTOMERS BY BALANCE",

        """
        SELECT

            Customer_Name,
            Account_Number,
            Balance,
            Account_Status

        FROM Customer

        ORDER BY Balance DESC

        LIMIT 10
        """

    )


# ==========================================
# ACTIVE LOANS REPORT
# ==========================================

def active_loans_report():

    run_report(

        "CUSTOMERS WITH ACTIVE LOANS",

        """
        SELECT

            c.Customer_Name,
            c.Account_Number,
            l.Loan_Reference_Number,
            l.Loan_Type,
            l.Loan_Amount,
            l.EMI_Amount,
            l.Loan_Status

        FROM Loan l

        JOIN Customer c

        ON l.Customer_ID = c.Customer_ID

        WHERE l.Loan_Status='Approved'

        ORDER BY l.Loan_Amount DESC
        """

    )
# ==========================================
# TOP 10 CUSTOMERS BY TRANSACTION COUNT
# ==========================================

def top_transaction_customers_report():

    run_report(

        "TOP 10 CUSTOMERS BY TRANSACTION COUNT",

        """
        SELECT

            c.Customer_Name,
            c.Account_Number,
            COUNT(t.Transaction_ID) AS Transaction_Count

        FROM Customer c

        LEFT JOIN Transactions t

        ON c.Account_Number = t.Account_Number

        GROUP BY

            c.Customer_ID,
            c.Customer_Name,
            c.Account_Number

        ORDER BY Transaction_Count DESC

        LIMIT 10
        """

    )


# ==========================================
# CUSTOMERS WITHOUT TRANSACTIONS
# ==========================================

def customers_without_transactions_report():

    run_report(

        "CUSTOMERS WITHOUT TRANSACTIONS",

        """
        SELECT

            c.Customer_Name,
            c.Account_Number,
            c.Account_Status

        FROM Customer c

        LEFT JOIN Transactions t

        ON c.Account_Number = t.Account_Number

        WHERE t.Transaction_ID IS NULL

        ORDER BY c.Customer_Name
        """

    )


# ==========================================
# TODAY'S TRANSACTION REPORT
# ==========================================

def transactions_today_report():

    run_report(

        "TODAY'S TRANSACTION REPORT",

        """
        SELECT

            Transaction_Reference_Number,
            Account_Number,
            Transaction_Type,
            Amount,
            Transaction_Channel,
            Transaction_DateTime

        FROM Transactions

        WHERE DATE(Transaction_DateTime)=CURDATE()

        ORDER BY Transaction_DateTime DESC
        """

    )


# ==========================================
# HIGH VALUE TRANSACTION REPORT
# ==========================================

def high_value_transaction_report():

    run_report(

        "HIGH VALUE TRANSACTION REPORT",

        """
        SELECT

            t.Transaction_Reference_Number,
            c.Customer_Name,
            t.Account_Number,
            t.Transaction_Type,
            t.Amount,
            t.Transaction_Channel,
            t.Transaction_DateTime

        FROM Transactions t

        JOIN Customer c

        ON t.Account_Number = c.Account_Number

        WHERE t.Amount >= 50000

        ORDER BY t.Amount DESC
        """

    )
# ==========================================
# LOW BALANCE ACCOUNTS REPORT
# ==========================================

def low_balance_accounts_report():

    run_report(

        "LOW BALANCE ACCOUNTS REPORT",

        """
        SELECT

            Customer_Name,
            Account_Number,
            Balance,
            Minimum_Balance

        FROM Customer

        WHERE Balance < Minimum_Balance

        ORDER BY Balance ASC
        """

    )


# ==========================================
# MONTHLY ACCOUNT OPENING REPORT
# ==========================================

def monthly_account_opening_report():

    run_report(

        "MONTHLY ACCOUNT OPENING REPORT",

        """
        SELECT

            DATE_FORMAT(
                Account_Opening_Date,
                '%Y-%m'
            ) AS Month,

            COUNT(Customer_ID)

        FROM Customer

        GROUP BY

            DATE_FORMAT(
                Account_Opening_Date,
                '%Y-%m'
            )

        ORDER BY Month DESC
        """

    )


# ==========================================
# DEBIT CARD REPORT
# ==========================================

def debit_card_report():

    run_report(

        "DEBIT CARD REPORT",

        """
        SELECT

            dc.Card_ID,
            c.Customer_Name,
            dc.Card_Number,
            dc.Card_Type,
            dc.Issue_Date,
            dc.Expiry_Date,
            dc.Card_Status

        FROM Debit_Card dc

        JOIN Customer c

        ON dc.Customer_ID = c.Customer_ID

        ORDER BY dc.Issue_Date DESC
        """

    )


# ==========================================
# CHEQUE BOOK REPORT
# ==========================================

def cheque_book_report():

    run_report(

        "CHEQUE BOOK REPORT",

        """
        SELECT

            cb.ChequeBook_ID,
            c.Customer_Name,
            cb.Request_Date,
            cb.Number_of_Leaves,
            cb.Request_Status

        FROM Cheque_Book cb

        JOIN Customer c

        ON cb.Customer_ID = c.Customer_ID

        ORDER BY cb.Request_Date DESC
        """
    )
# ==========================================
# NOMINEE REPORT
# ==========================================

def nominee_report():

    run_report(

        "NOMINEE REPORT",

        """
        SELECT

            n.Nominee_ID,
            c.Customer_Name,
            n.Nominee_Name,
            n.Relationship,
            n.Contact_Number

        FROM Nominee n

        JOIN Customer c

        ON n.Customer_ID = c.Customer_ID

        ORDER BY n.Nominee_ID DESC
        """

    )


# ==========================================
# ACCOUNT STATUS REPORT
# ==========================================

def account_status_report():

    run_report(

        "ACCOUNT STATUS REPORT",

        """
        SELECT

            Customer_ID,
            Customer_Name,
            Account_Number,
            Account_Status,
            Balance,
            Last_Transaction_Date

        FROM Customer

        ORDER BY Account_Status,
                 Customer_Name
        """

    )


# ==========================================
# AUDIT LOG REPORT
# ==========================================

def audit_log_report():

    run_report(

        "AUDIT LOG REPORT",

        """
        SELECT

            Audit_ID,
            User_Name,
            Module_Name,
            Action_Performed,
            Reference_Number,
            Remarks,
            Action_DateTime,
            User_Action,
            Record_ID

        FROM Audit_Log

        ORDER BY Action_DateTime DESC
        """

    )


# ==========================================
# LOAN STATISTICS REPORT
# ==========================================

def loan_statistics_report():

    run_report(

        "LOAN STATISTICS REPORT",

        """
        SELECT

            Loan_Status,
            COUNT(*) AS Total_Loans,
            SUM(Loan_Amount) AS Total_Amount

        FROM Loan

        GROUP BY Loan_Status

        ORDER BY Loan_Status
        """

    )
# ==========================================
# FIXED DEPOSIT STATISTICS REPORT
# ==========================================

def fixed_deposit_statistics_report():

    run_report(

        "FIXED DEPOSIT STATISTICS REPORT",

        """
        SELECT

            FD_Status,
            COUNT(*) AS Total_FD,
            SUM(Deposit_Amount) AS Total_Deposit,
            SUM(Maturity_Amount) AS Total_Maturity

        FROM Fixed_Deposit

        GROUP BY FD_Status

        ORDER BY FD_Status
        """

    )


# ==========================================
# BRANCH CUSTOMER SUMMARY REPORT
# ==========================================

def branch_customer_summary_report():

    run_report(

        "BRANCH CUSTOMER SUMMARY REPORT",

        """
        SELECT

            b.Branch_Name,
            COUNT(c.Customer_ID) AS Total_Customers

        FROM Branch b

        LEFT JOIN Customer c

        ON b.Branch_ID = c.Branch_ID

        GROUP BY

            b.Branch_ID,
            b.Branch_Name

        ORDER BY b.Branch_Name
        """

    )


# ==========================================
# MONTHLY TRANSACTION SUMMARY REPORT
# ==========================================

def monthly_transaction_summary_report():

    run_report(

        "MONTHLY TRANSACTION SUMMARY REPORT",

        """
        SELECT

            DATE_FORMAT(
                Transaction_DateTime,
                '%Y-%m'
            ) AS Month,

            Transaction_Type,

            COUNT(*) AS Total_Transactions,

            SUM(Amount) AS Total_Amount

        FROM Transactions

        GROUP BY

            DATE_FORMAT(
                Transaction_DateTime,
                '%Y-%m'
            ),
            Transaction_Type

        ORDER BY Month DESC
        """

    )


# ==========================================
# SQL OPERATIONAL REPORTS (CHANGE REQUEST)
# ==========================================

def top_5_transaction_customers_report():
    run_report("TOP 5 CUSTOMERS BY TRANSACTION COUNT", """
        SELECT c.Customer_ID, c.Customer_Name, c.Account_Number, COUNT(t.Transaction_ID) AS Transaction_Count
        FROM Customer c JOIN Transactions t ON t.Account_Number=c.Account_Number
        WHERE t.Transaction_Status='Success' AND COALESCE(t.Reversed,0)=0
        GROUP BY c.Customer_ID, c.Customer_Name, c.Account_Number
        ORDER BY Transaction_Count DESC, c.Customer_ID LIMIT 5""")


def top_5_balance_customers_report():
    run_report("TOP 5 CUSTOMERS BY ACCOUNT BALANCE", """
        SELECT Customer_ID, Customer_Name, Account_Number, Balance FROM Customer
        ORDER BY Balance DESC, Customer_ID LIMIT 5""")


def daily_deposit_report():
    run_report("DAILY DEPOSIT REPORT", """
        SELECT DATE(Transaction_DateTime) AS Date, COUNT(*) AS Deposit_Count, SUM(Amount) AS Total_Deposits
        FROM Transactions WHERE Transaction_Type='Deposit' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0
        GROUP BY DATE(Transaction_DateTime) ORDER BY Date DESC""")


def daily_withdrawal_report():
    run_report("DAILY WITHDRAWAL REPORT", """
        SELECT DATE(Transaction_DateTime) AS Date, COUNT(*) AS Withdrawal_Count, SUM(Amount) AS Total_Withdrawals
        FROM Transactions WHERE Transaction_Type='Withdrawal' AND Transaction_Status='Success' AND COALESCE(Reversed,0)=0
        GROUP BY DATE(Transaction_DateTime) ORDER BY Date DESC""")


def daily_transaction_summary_report():
    run_report("DAILY TRANSACTION SUMMARY", """
        SELECT DATE(Transaction_DateTime) AS Date, COUNT(*) AS Transaction_Count,
               COALESCE(SUM(Amount), 0) AS Total_Amount
        FROM Transactions
        WHERE Transaction_Status='Success' AND COALESCE(Reversed,0)=0
        GROUP BY DATE(Transaction_DateTime) ORDER BY Date DESC""")


def monthly_operational_transaction_summary_report():
    run_report("MONTHLY TRANSACTION SUMMARY", """
        SELECT DATE_FORMAT(Transaction_DateTime, '%Y-%m') AS Month,
               COUNT(*) AS Transaction_Count, COALESCE(SUM(Amount), 0) AS Total_Amount
        FROM Transactions
        WHERE Transaction_Status='Success' AND COALESCE(Reversed,0)=0
        GROUP BY DATE_FORMAT(Transaction_DateTime, '%Y-%m') ORDER BY Month DESC""")


def deposit_summary_report():
    run_report("DEPOSIT SUMMARY", """
        SELECT COUNT(*) AS Deposit_Count, COALESCE(SUM(Amount),0) AS Total_Deposits
        FROM Transactions WHERE Transaction_Type='Deposit' AND Transaction_Status='Success'
          AND COALESCE(Reversed,0)=0""")


def withdrawal_summary_report():
    run_report("WITHDRAWAL SUMMARY", """
        SELECT COUNT(*) AS Withdrawal_Count, COALESCE(SUM(Amount),0) AS Total_Withdrawals
        FROM Transactions WHERE Transaction_Type='Withdrawal' AND Transaction_Status='Success'
          AND COALESCE(Reversed,0)=0""")


def recently_opened_accounts_report():
    run_report("RECENTLY OPENED ACCOUNTS", """
        SELECT Customer_ID, Customer_Name, Account_Number, Account_Type, Account_Status,
               Account_Opening_Date FROM Customer
        ORDER BY Account_Opening_Date DESC LIMIT 20""")


def fund_transfer_summary_report():
    run_report("FUND TRANSFER SUMMARY", """
        SELECT DATE(Transfer_DateTime) AS Date, COUNT(*) AS Transfer_Count, SUM(Transfer_Amount) AS Total_Transferred
        FROM Transfer_History GROUP BY DATE(Transfer_DateTime) ORDER BY Date DESC""")


def account_wise_transaction_summary_report():
    run_report("ACCOUNT-WISE TRANSACTION SUMMARY", """
        SELECT c.Account_Number, c.Customer_Name, COUNT(t.Transaction_ID) AS Transaction_Count,
        COALESCE(SUM(CASE WHEN t.Transaction_Type='Deposit' THEN t.Amount ELSE 0 END),0) AS Deposits,
        COALESCE(SUM(CASE WHEN t.Transaction_Type='Withdrawal' THEN t.Amount ELSE 0 END),0) AS Withdrawals,
        COALESCE(SUM(CASE WHEN t.Transaction_Type='Transfer' THEN t.Amount ELSE 0 END),0) AS Transfers
        FROM Customer c LEFT JOIN Transactions t ON t.Account_Number=c.Account_Number
        AND t.Transaction_Status='Success' AND COALESCE(t.Reversed,0)=0
        GROUP BY c.Customer_ID, c.Account_Number, c.Customer_Name ORDER BY c.Account_Number""")


def sql_reports_menu():
    actions = {
        "1": account_wise_transaction_summary_report, "2": branch_customer_summary_report,
        "3": top_5_balance_customers_report, "4": customers_without_transactions_report,
        "5": daily_transaction_summary_report, "6": monthly_operational_transaction_summary_report,
        "7": deposit_summary_report, "8": withdrawal_summary_report,
        "9": fund_transfer_summary_report, "10": recently_opened_accounts_report,
    }
    while True:
        print("\nSQL OPERATIONAL REPORTS\n1. Customer-wise transaction summary\n2. Branch-wise customer count\n3. Top customers by balance\n4. Customers with no transactions\n5. Daily transaction summary\n6. Monthly transaction summary\n7. Deposit summary\n8. Withdrawal summary\n9. Fund transfer summary\n10. Recently opened accounts\n11. Back")
        choice = input("Choice: ").strip()
        if choice == "11": return
        action = actions.get(choice)
        action() if action else print("Invalid choice.")


# ==========================================
# REPORTS MENU
# ==========================================

def reports_menu():

    while True:

        print("\n")
        print("=" * 60)
        print("         BANK REPORTS")
        print("=" * 60)

        print("1. Customer Report")
        print("2. Branch Report")
        print("3. Transaction Report")
        print("4. Loan Report")
        print("5. Fixed Deposit Report")
        print("6. Top 10 Customers")
        print("7. Active Loans Report")
        print("8. Top Transaction Customers")
        print("9. Customers Without Transactions")
        print("10. Today's Transactions")
        print("11. High Value Transactions")
        print("12. Low Balance Accounts")
        print("13. Monthly Account Opening")
        print("14. Debit Card Report")
        print("15. Cheque Book Report")
        print("16. Nominee Report")
        print("17. Account Status Report")
        print("18. Audit Log Report")
        print("19. Loan Statistics Report")
        print("20. Fixed Deposit Statistics")
        print("21. Branch Customer Summary")
        print("22. Monthly Transaction Summary")
        print("23. SQL Operational Reports")
        print("24. Back")

        choice = input("\nEnter Your Choice : ").strip()

        if choice == "1":
            customer_report()

        elif choice == "2":
            branch_report()

        elif choice == "3":
            transaction_report()

        elif choice == "4":
            loan_report()

        elif choice == "5":
            fixed_deposit_report()

        elif choice == "6":
            top_customers_report()

        elif choice == "7":
            active_loans_report()

        elif choice == "8":
            top_transaction_customers_report()

        elif choice == "9":
            customers_without_transactions_report()

        elif choice == "10":
            transactions_today_report()

        elif choice == "11":
            high_value_transaction_report()

        elif choice == "12":
            low_balance_accounts_report()

        elif choice == "13":
            monthly_account_opening_report()

        elif choice == "14":
            debit_card_report()

        elif choice == "15":
            cheque_book_report()

        elif choice == "16":
            nominee_report()

        elif choice == "17":
            account_status_report()

        elif choice == "18":
            audit_log_report()

        elif choice == "19":
            loan_statistics_report()

        elif choice == "20":
            fixed_deposit_statistics_report()

        elif choice == "21":
            branch_customer_summary_report()

        elif choice == "22":
            monthly_transaction_summary_report()

        elif choice == "23":
            sql_reports_menu()

        elif choice == "24":
            print("\nReturning to Main Menu...")
            break

        else:
            print("\nInvalid Choice. Please Try Again.")
