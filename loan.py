from database import get_connection
from validations import (
    validate_loan_amount,
    validate_interest_rate,
    validate_loan_tenure,
    check_account_status
)
from audit import (
    log_audit_action,
    generate_reference
)


# ==========================================
# EMI CALCULATION
# ==========================================

def calculate_emi(principal, annual_rate, months):

    monthly_rate = annual_rate / (12 * 100)

    if monthly_rate == 0:
        return round(principal / months, 2)

    emi = (
        principal
        * monthly_rate
        * ((1 + monthly_rate) ** months)
        / (((1 + monthly_rate) ** months) - 1)
    )

    return round(emi, 2)


# ==========================================
# APPLY LOAN
# ==========================================

def apply_loan():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            print("Database connection failed.")
            return

        cursor = conn.cursor()

        customer_id = input("Enter Customer ID : ").strip()

        cursor.execute("""
            SELECT
                Customer_Name,
                Account_Status
            FROM Customer
            WHERE Customer_ID=%s
        """, (customer_id,))

        customer = cursor.fetchone()

        if customer is None:
            print("Customer not found.")
            return

        account_status = customer[1]

        if not check_account_status(account_status):
            return

        loan_type = input("Enter Loan Type : ").strip()
        loan_category = input("Enter Loan Category : ").strip() or loan_type

        loan_amount = validate_loan_amount(
            input("Enter Loan Amount : ")
        )

        interest_rate = validate_interest_rate(
            input("Enter Interest Rate (%) : ")
        )

        tenure = validate_loan_tenure(
            input("Enter Loan Tenure (Months) : ")
        )

        processing_fee = float(input("Processing Fee (0 if none): ").strip() or "0")
        if processing_fee < 0:
            raise ValueError("Processing fee cannot be negative.")

        remarks = input(
            "Enter Loan Remarks (Optional) : "
        ).strip()

        loan_reference = generate_reference("LN")

        emi = calculate_emi(
            loan_amount,
            interest_rate,
            tenure
        )

        confirm = input(
            "\nConfirm Loan Application? (Y/N) : "
        ).strip().upper()

        if confirm != "Y":
            print("Loan Application Cancelled.")
            return

        cursor.execute("""
            INSERT INTO Loan
            (
                Customer_ID,
                Loan_Reference_Number,
                Loan_Type,
                Loan_Amount,
                Interest_Rate,
                Loan_Tenure,
                EMI_Amount,
                Loan_Status,
                Loan_Remarks,
                Application_Date
            )
            VALUES
            (
                %s,%s,%s,%s,%s,%s,%s,
                'Pending',
                %s,
                NOW()
            )
        """, (
            customer_id,
            loan_reference,
            loan_type,
            loan_amount,
            interest_rate,
            tenure,
            emi,
            remarks
        ))

        applied_loan_id = cursor.lastrowid

        cursor.execute("""UPDATE Loan SET Loan_Category=%s, Processing_Fee=%s, Outstanding_Amount=%s,
                          EMI_Start_Date=DATE_ADD(CURDATE(), INTERVAL 1 MONTH),
                          EMI_Due_Date=DATE_ADD(CURDATE(), INTERVAL 1 MONTH)
                          WHERE Loan_Reference_Number=%s""",
                       (loan_category, processing_fee, loan_amount, loan_reference))

        cursor.execute(
            "INSERT INTO Loan_History (Loan_ID, Action, Amount, Remarks) "
            "VALUES (%s, 'Application Submitted', %s, %s)",
            (applied_loan_id, loan_amount, remarks or "Loan application submitted")
        )

        conn.commit()

        log_audit_action(
            "Loan Applied",
            f"Loan Ref : {loan_reference}"
        )

        print("\nLoan Applied Successfully")
        print(f"Loan Reference : {loan_reference}")
        print(f"Monthly EMI    : ₹ {emi}")

    except Exception as e:

        print("Error :", e)

        if conn:
            conn.rollback()

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()
# ==========================================
# VIEW ALL LOANS
# ==========================================

def view_all_loans():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                l.Loan_ID,
                l.Loan_Reference_Number,
                c.Customer_Name,
                l.Loan_Type,
                l.Loan_Amount,
                l.Interest_Rate,
                l.Loan_Tenure,
                l.EMI_Amount,
                l.Loan_Status,
                l.Loan_Remarks,
                l.Application_Date,
                l.Approval_Date
            FROM Loan l
            JOIN Customer c
            ON l.Customer_ID = c.Customer_ID
            ORDER BY l.Loan_ID DESC
        """)

        loans = cursor.fetchall()

        if not loans:
            print("\nNo Loan Records Found.")
            return

        print("\n")
        print("=" * 100)

        for loan in loans:

            print(f"Loan ID           : {loan[0]}")
            print(f"Reference Number  : {loan[1]}")
            print(f"Customer Name     : {loan[2]}")
            print(f"Loan Type         : {loan[3]}")
            print(f"Loan Amount       : ₹ {loan[4]}")
            print(f"Interest Rate     : {loan[5]} %")
            print(f"Loan Tenure       : {loan[6]} Months")
            print(f"Monthly EMI       : ₹ {loan[7]}")
            print(f"Loan Status       : {loan[8]}")
            print(f"Loan Remarks      : {loan[9]}")
            print(f"Applied Date      : {loan[10]}")
            print(f"Approval Date     : {loan[11]}")

            print("-" * 100)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# SEARCH LOAN
# ==========================================

def search_loan():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        customer_id = input("Enter Customer ID : ").strip()

        cursor.execute("""
            SELECT
                l.Loan_ID,
                l.Loan_Reference_Number,
                c.Customer_Name,
                l.Loan_Type,
                l.Loan_Amount,
                l.Interest_Rate,
                l.Loan_Tenure,
                l.EMI_Amount,
                l.Loan_Status,
                l.Loan_Remarks,
                l.Application_Date,
                l.Approval_Date
            FROM Loan l
            JOIN Customer c
            ON l.Customer_ID = c.Customer_ID
            WHERE l.Customer_ID=%s
            ORDER BY l.Loan_ID DESC
        """, (customer_id,))

        loans = cursor.fetchall()

        if not loans:

            print("No Loan Found.")
            return

        print("\n")
        print("=" * 100)

        for loan in loans:

            print(f"Loan ID           : {loan[0]}")
            print(f"Reference Number  : {loan[1]}")
            print(f"Customer Name     : {loan[2]}")
            print(f"Loan Type         : {loan[3]}")
            print(f"Loan Amount       : ₹ {loan[4]}")
            print(f"Interest Rate     : {loan[5]} %")
            print(f"Loan Tenure       : {loan[6]} Months")
            print(f"Monthly EMI       : ₹ {loan[7]}")
            print(f"Loan Status       : {loan[8]}")
            print(f"Loan Remarks      : {loan[9]}")
            print(f"Applied Date      : {loan[10]}")
            print(f"Approval Date     : {loan[11]}")

            print("-" * 100)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()

# ==========================================
# VIEW ALL LOANS
# ==========================================

def view_all_loans():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                l.Loan_ID,
                l.Loan_Reference_Number,
                c.Customer_Name,
                l.Loan_Type,
                l.Loan_Amount,
                l.Interest_Rate,
                l.Loan_Tenure,
                l.EMI_Amount,
                l.Loan_Status,
                l.Loan_Remarks,
                l.Application_Date,
                l.Approval_Date
            FROM Loan l
            JOIN Customer c
            ON l.Customer_ID = c.Customer_ID
            ORDER BY l.Loan_ID DESC
        """)

        loans = cursor.fetchall()

        if not loans:
            print("\nNo Loan Records Found.")
            return

        print("\n")
        print("=" * 100)

        for loan in loans:

            print(f"Loan ID           : {loan[0]}")
            print(f"Reference Number  : {loan[1]}")
            print(f"Customer Name     : {loan[2]}")
            print(f"Loan Type         : {loan[3]}")
            print(f"Loan Amount       : ₹ {loan[4]}")
            print(f"Interest Rate     : {loan[5]} %")
            print(f"Loan Tenure       : {loan[6]} Months")
            print(f"Monthly EMI       : ₹ {loan[7]}")
            print(f"Loan Status       : {loan[8]}")
            print(f"Loan Remarks      : {loan[9]}")
            print(f"Applied Date      : {loan[10]}")
            print(f"Approval Date     : {loan[11]}")

            print("-" * 100)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# SEARCH LOAN
# ==========================================

def search_loan():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        customer_id = input("Enter Customer ID : ").strip()

        cursor.execute("""
            SELECT
                l.Loan_ID,
                l.Loan_Reference_Number,
                c.Customer_Name,
                l.Loan_Type,
                l.Loan_Amount,
                l.Interest_Rate,
                l.Loan_Tenure,
                l.EMI_Amount,
                l.Loan_Status,
                l.Loan_Remarks,
                l.Application_Date,
                l.Approval_Date
            FROM Loan l
            JOIN Customer c
            ON l.Customer_ID = c.Customer_ID
            WHERE l.Customer_ID=%s
            ORDER BY l.Loan_ID DESC
        """, (customer_id,))

        loans = cursor.fetchall()

        if not loans:

            print("No Loan Found.")
            return

        print("\n")
        print("=" * 100)

        for loan in loans:

            print(f"Loan ID           : {loan[0]}")
            print(f"Reference Number  : {loan[1]}")
            print(f"Customer Name     : {loan[2]}")
            print(f"Loan Type         : {loan[3]}")
            print(f"Loan Amount       : ₹ {loan[4]}")
            print(f"Interest Rate     : {loan[5]} %")
            print(f"Loan Tenure       : {loan[6]} Months")
            print(f"Monthly EMI       : ₹ {loan[7]}")
            print(f"Loan Status       : {loan[8]}")
            print(f"Loan Remarks      : {loan[9]}")
            print(f"Applied Date      : {loan[10]}")
            print(f"Approval Date     : {loan[11]}")

            print("-" * 100)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()
# ==========================================
# UPDATE LOAN STATUS
# ==========================================

def update_loan_status(status):

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        loan_id = input("Enter Loan ID : ").strip()

        cursor.execute("""
            SELECT
                Loan_Reference_Number,
                Loan_Status
            FROM Loan
            WHERE Loan_ID=%s
        """, (loan_id,))

        loan = cursor.fetchone()

        if loan is None:

            print("Loan ID Not Found.")
            return

        if loan[1] == status:

            print(f"Loan is already {status}.")
            return

        if status == "Approved":
            cursor.execute("""SELECT c.KYC_Status FROM Loan l JOIN Customer c ON c.Customer_ID=l.Customer_ID
                              WHERE l.Loan_ID=%s""", (loan_id,))
            if cursor.fetchone()[0] != "Verified":
                print("Loan approval requires verified customer KYC.")
                return

        remarks = input(
            f"Enter {status} Remarks (Optional) : "
        ).strip()

        confirm = input(
            f"\nConfirm {status} Loan? (Y/N) : "
        ).strip().upper()

        if confirm != "Y":

            print("Operation Cancelled.")
            return

        cursor.execute("""
            UPDATE Loan
            SET
                Loan_Status=%s,
                Loan_Remarks=%s,
                Approval_Date=NOW()
            WHERE Loan_ID=%s
        """, (
            status,
            remarks,
            loan_id
        ))

        cursor.execute(
            "INSERT INTO Loan_History (Loan_ID, Action, Remarks) VALUES (%s, %s, %s)",
            (loan_id, status, remarks or f"Loan {status.lower()}")
        )

        conn.commit()

        log_audit_action(
            f"Loan {status}",
            f"Loan Ref : {loan[0]}"
        )

        print(f"\nLoan {status} Successfully.")

    except Exception as e:

        print("Error :", e)

        if conn:
            conn.rollback()

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# APPROVE LOAN
# ==========================================

def approve_loan():

    update_loan_status("Approved")


# ==========================================
# REJECT LOAN
# ==========================================

def reject_loan():

    update_loan_status("Rejected")
# ==========================================
# DELETE LOAN
# ==========================================

def delete_loan():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        loan_id = input("Enter Loan ID to Delete : ").strip()

        cursor.execute("""
            SELECT
                Loan_Reference_Number
            FROM Loan
            WHERE Loan_ID=%s
        """, (loan_id,))

        loan = cursor.fetchone()

        if loan is None:

            print("Loan ID Not Found.")
            return

        confirm = input(
            "Are you sure you want to delete this loan? (Y/N) : "
        ).strip().upper()

        if confirm != "Y":

            print("Delete Cancelled.")
            return

        cursor.execute("""
            DELETE FROM Loan
            WHERE Loan_ID=%s
        """, (loan_id,))

        conn.commit()

        log_audit_action(
            "Loan Deleted",
            f"Loan Ref : {loan[0]}"
        )

        print("Loan Deleted Successfully.")

    except Exception as e:

        print("Error :", e)

        if conn:
            conn.rollback()

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# LOAN STATISTICS
# ==========================================

def loan_statistics():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM Loan")
        total_loans = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM Loan
            WHERE Loan_Status='Approved'
        """)
        approved = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM Loan
            WHERE Loan_Status='Rejected'
        """)
        rejected = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM Loan
            WHERE Loan_Status='Pending'
        """)
        pending = cursor.fetchone()[0]

        cursor.execute("""
            SELECT IFNULL(SUM(Loan_Amount),0)
            FROM Loan
        """)
        total_amount = cursor.fetchone()[0]

        print("\n")
        print("=" * 60)
        print("              LOAN STATISTICS")
        print("=" * 60)
        print(f"Total Loans          : {total_loans}")
        print(f"Approved Loans       : {approved}")
        print(f"Rejected Loans       : {rejected}")
        print(f"Pending Loans        : {pending}")
        print(f"Total Loan Amount    : ₹ {total_amount}")
        print("=" * 60)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# LOAN REPORT
# ==========================================

def loan_report():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                l.Loan_ID,
                l.Loan_Reference_Number,
                c.Customer_Name,
                l.Loan_Type,
                l.Loan_Amount,
                l.Interest_Rate,
                l.EMI_Amount,
                l.Loan_Status,
                l.Application_Date
            FROM Loan l
            JOIN Customer c
            ON l.Customer_ID = c.Customer_ID
            ORDER BY l.Loan_Amount DESC
        """)

        reports = cursor.fetchall()

        if not reports:

            print("No Loan Records Found.")
            return

        print("\n")
        print("=" * 100)

        for report in reports:

            print(f"Loan ID          : {report[0]}")
            print(f"Reference No     : {report[1]}")
            print(f"Customer Name    : {report[2]}")
            print(f"Loan Type        : {report[3]}")
            print(f"Loan Amount      : ₹ {report[4]}")
            print(f"Interest Rate    : {report[5]} %")
            print(f"Monthly EMI      : ₹ {report[6]}")
            print(f"Loan Status      : {report[7]}")
            print(f"Applied Date     : {report[8]}")
            print("-" * 100)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# LOAN MANAGEMENT MENU
# ==========================================

def loan_menu():

    while True:

        print("\n")
        print("=" * 60)
        print("            LOAN MANAGEMENT")
        print("=" * 60)

        print("1. Apply Loan")
        print("2. View All Loans")
        print("3. Search Loan")
        print("4. Approve Loan")
        print("5. Reject Loan")
        print("6. Delete Loan")
        print("7. Loan Statistics")
        print("8. Loan Report")
        print("9. Pay EMI")
        print("10. Close Loan")
        print("11. Loan History")
        print("12. Back")

        choice = input("\nEnter Your Choice : ").strip()

        if choice == "1":

            apply_loan()

        elif choice == "2":

            view_all_loans()

        elif choice == "3":

            search_loan()

        elif choice == "4":

            approve_loan()

        elif choice == "5":

            reject_loan()

        elif choice == "6":

            delete_loan()

        elif choice == "7":

            loan_statistics()

        elif choice == "8":

            loan_report()

        elif choice == "9":
            pay_emi()

        elif choice == "10":
            close_loan()

        elif choice == "11":
            loan_history()

        elif choice == "12":

            print("\nReturning to Main Menu...")
            break

        else:

            print("\nInvalid Choice. Please Try Again.")


def pay_emi():
    conn = get_connection()
    if not conn: return
    cursor = conn.cursor()
    try:
        loan_id = input("Loan ID: ").strip(); amount = validate_loan_amount(input("EMI payment amount: ").strip())
        cursor.execute("SELECT Loan_Reference_Number, COALESCE(Outstanding_Amount, Loan_Amount), Loan_Status FROM Loan WHERE Loan_ID=%s", (loan_id,))
        loan = cursor.fetchone()
        if not loan or loan[2] != "Approved": print("Approved loan not found."); return
        if amount > float(loan[1]): print(f"EMI payment cannot exceed the outstanding amount: {float(loan[1]):.2f}"); return
        outstanding = max(0, float(loan[1]) - amount)
        cursor.execute("UPDATE Loan SET Outstanding_Amount=%s, EMI_Due_Date=DATE_ADD(COALESCE(EMI_Due_Date, CURDATE()), INTERVAL 1 MONTH) WHERE Loan_ID=%s", (outstanding, loan_id))
        cursor.execute("INSERT INTO Loan_History (Loan_ID, Action, Amount, Remarks) VALUES (%s,'EMI Payment',%s,'EMI received')", (loan_id, amount))
        conn.commit(); log_audit_action("Loan", "EMI Payment", loan[0]); print(f"Outstanding amount: {outstanding:.2f}")
    except Exception as error: conn.rollback(); print("Error:", error)
    finally: cursor.close(); conn.close()


def close_loan():
    conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:
        loan_id=input("Loan ID: ").strip();cursor.execute("SELECT Loan_Reference_Number,COALESCE(Outstanding_Amount, Loan_Amount) FROM Loan WHERE Loan_ID=%s",(loan_id,));loan=cursor.fetchone()
        if not loan:print("Loan not found.");return
        if float(loan[1]) > 0:print(f"Pay outstanding amount {loan[1]} before closure.");return
        cursor.execute("UPDATE Loan SET Loan_Status='Closed',Closure_Date=NOW() WHERE Loan_ID=%s",(loan_id,));cursor.execute("INSERT INTO Loan_History (Loan_ID,Action,Remarks) VALUES (%s,'Closed','Loan closed')",(loan_id,));conn.commit();log_audit_action("Loan","Closed",loan[0]);print("Loan closed.")
    finally:cursor.close();conn.close()


def loan_history():
    loan_id=input("Loan ID: ").strip();conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:cursor.execute("SELECT Action,Amount,Remarks,Action_DateTime FROM Loan_History WHERE Loan_ID=%s ORDER BY Action_DateTime DESC",(loan_id,));print(*(cursor.fetchall() or ["No history found."]),sep="\n")
    finally:cursor.close();conn.close()
