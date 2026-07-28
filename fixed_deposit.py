from database import get_connection
from validations import (
    validate_amount,
    validate_interest_rate,
    check_account_status
)
from audit import (
    generate_reference,
    log_audit_action
)


# ==========================================
# MATURITY AMOUNT CALCULATION
# ==========================================

def calculate_maturity_amount(
        deposit_amount,
        interest_rate,
        tenure):

    maturity_amount = (
        deposit_amount +
        (
            deposit_amount *
            interest_rate *
            tenure
        ) / (12 * 100)
    )

    return round(maturity_amount, 2)


# ==========================================
# CREATE FIXED DEPOSIT
# ==========================================

def create_fixed_deposit():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            print("Database connection failed.")
            return

        cursor = conn.cursor()

        customer_id = input(
            "Enter Customer ID : "
        ).strip()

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

        if not check_account_status(customer[1]):
            return

        deposit_amount = validate_amount(
            input("Enter Deposit Amount : ")
        )

        interest_rate = validate_interest_rate(
            input("Enter Interest Rate : ")
        )

        tenure = int(
            input("Enter FD Tenure (Months) : ")
        )

        nominee_name = input(
            "Enter Nominee Name : "
        ).strip()

        payout_type = input(
            "Interest Payout Type "
            "(Monthly / Quarterly / Maturity) : "
        ).strip()

        auto_renewal = input(
            "Auto Renewal (Yes/No) : "
        ).strip().title()

        remarks = input(
            "Enter FD Remarks (Optional) : "
        ).strip()

        fd_reference = generate_reference("FD")

        maturity_amount = calculate_maturity_amount(
            deposit_amount,
            interest_rate,
            tenure
        )

        confirm = input(
            "\nConfirm Fixed Deposit ? (Y/N) : "
        ).strip().upper()

        if confirm != "Y":

            print("Operation Cancelled.")
            return

        cursor.execute("""
            INSERT INTO Fixed_Deposit
            (
                Customer_ID,
                FD_Reference_Number,
                Deposit_Amount,
                Interest_Rate,
                Deposit_Date,
                Maturity_Date,
                Maturity_Amount,
                FD_Status,
                Nominee_Name,
                Interest_Payout_Type,
                Auto_Renewal,
                FD_Remarks
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                NOW(),
                DATE_ADD(
                    NOW(),
                    INTERVAL %s MONTH
                ),
                %s,
                'Active',
                %s,
                %s,
                %s,
                %s
            )
        """, (
            customer_id,
            fd_reference,
            deposit_amount,
            interest_rate,
            tenure,
            maturity_amount,
            nominee_name,
            payout_type,
            auto_renewal,
            remarks
        ))

        conn.commit()

        log_audit_action(
            "FD Created",
            f"FD Ref : {fd_reference}"
        )

        print("\nFixed Deposit Created Successfully")
        print(f"FD Reference Number : {fd_reference}")
        print(f"Maturity Amount     : ₹ {maturity_amount}")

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
# VIEW ALL FIXED DEPOSITS
# ==========================================

def view_all_fixed_deposits():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                fd.FD_ID,
                fd.FD_Reference_Number,
                c.Customer_Name,
                fd.Deposit_Amount,
                fd.Interest_Rate,
                fd.Deposit_Date,
                fd.Maturity_Date,
                fd.Maturity_Amount,
                fd.FD_Status,
                fd.Nominee_Name,
                fd.Interest_Payout_Type,
                fd.Auto_Renewal,
                fd.FD_Remarks
            FROM Fixed_Deposit fd
            JOIN Customer c
            ON fd.Customer_ID = c.Customer_ID
            ORDER BY fd.FD_ID DESC
        """)

        records = cursor.fetchall()

        if not records:

            print("\nNo Fixed Deposit Records Found.")
            return

        print("\n")
        print("=" * 110)

        for fd in records:

            print(f"FD ID                : {fd[0]}")
            print(f"Reference Number     : {fd[1]}")
            print(f"Customer Name        : {fd[2]}")
            print(f"Deposit Amount       : ₹ {fd[3]}")
            print(f"Interest Rate        : {fd[4]} %")
            print(f"Deposit Date         : {fd[5]}")
            print(f"Maturity Date        : {fd[6]}")
            print(f"Maturity Amount      : ₹ {fd[7]}")
            print(f"FD Status            : {fd[8]}")
            print(f"Nominee Name         : {fd[9]}")
            print(f"Interest Payout Type : {fd[10]}")
            print(f"Auto Renewal         : {fd[11]}")
            print(f"FD Remarks           : {fd[12]}")

            print("-" * 110)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# SEARCH FIXED DEPOSIT
# ==========================================

def search_fixed_deposit():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        customer_id = input(
            "Enter Customer ID : "
        ).strip()

        cursor.execute("""
            SELECT
                fd.FD_ID,
                fd.FD_Reference_Number,
                c.Customer_Name,
                fd.Deposit_Amount,
                fd.Interest_Rate,
                fd.Deposit_Date,
                fd.Maturity_Date,
                fd.Maturity_Amount,
                fd.FD_Status,
                fd.Nominee_Name,
                fd.Interest_Payout_Type,
                fd.Auto_Renewal,
                fd.FD_Remarks
            FROM Fixed_Deposit fd
            JOIN Customer c
            ON fd.Customer_ID = c.Customer_ID
            WHERE fd.Customer_ID=%s
            ORDER BY fd.FD_ID DESC
        """, (customer_id,))

        records = cursor.fetchall()

        if not records:

            print("No Fixed Deposit Found.")
            return

        print("\n")
        print("=" * 110)

        for fd in records:

            print(f"FD ID                : {fd[0]}")
            print(f"Reference Number     : {fd[1]}")
            print(f"Customer Name        : {fd[2]}")
            print(f"Deposit Amount       : ₹ {fd[3]}")
            print(f"Interest Rate        : {fd[4]} %")
            print(f"Deposit Date         : {fd[5]}")
            print(f"Maturity Date        : {fd[6]}")
            print(f"Maturity Amount      : ₹ {fd[7]}")
            print(f"FD Status            : {fd[8]}")
            print(f"Nominee Name         : {fd[9]}")
            print(f"Interest Payout Type : {fd[10]}")
            print(f"Auto Renewal         : {fd[11]}")
            print(f"FD Remarks           : {fd[12]}")

            print("-" * 110)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()

# ==========================================
# SEARCH FIXED DEPOSIT BY REFERENCE NUMBER
# ==========================================

def search_fd_by_reference():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        reference_number = input(
            "Enter FD Reference Number : "
        ).strip()

        cursor.execute("""
            SELECT
                fd.FD_ID,
                fd.FD_Reference_Number,
                c.Customer_Name,
                fd.Deposit_Amount,
                fd.Interest_Rate,
                fd.Deposit_Date,
                fd.Maturity_Date,
                fd.Maturity_Amount,
                fd.FD_Status,
                fd.Nominee_Name,
                fd.Interest_Payout_Type,
                fd.Auto_Renewal,
                fd.FD_Remarks
            FROM Fixed_Deposit fd
            JOIN Customer c
            ON fd.Customer_ID = c.Customer_ID
            WHERE fd.FD_Reference_Number=%s
        """, (reference_number,))

        record = cursor.fetchone()

        if record is None:

            print("FD Reference Number Not Found.")
            return

        print("\n")
        print("=" * 110)

        print(f"FD ID                : {record[0]}")
        print(f"Reference Number     : {record[1]}")
        print(f"Customer Name        : {record[2]}")
        print(f"Deposit Amount       : ₹ {record[3]}")
        print(f"Interest Rate        : {record[4]} %")
        print(f"Deposit Date         : {record[5]}")
        print(f"Maturity Date        : {record[6]}")
        print(f"Maturity Amount      : ₹ {record[7]}")
        print(f"FD Status            : {record[8]}")
        print(f"Nominee Name         : {record[9]}")
        print(f"Interest Payout Type : {record[10]}")
        print(f"Auto Renewal         : {record[11]}")
        print(f"FD Remarks           : {record[12]}")

        print("=" * 110)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# CLOSE FIXED DEPOSIT
# ==========================================

def close_fixed_deposit():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        fd_id = input(
            "Enter FD ID : "
        ).strip()

        cursor.execute("""
            SELECT
                FD_Reference_Number,
                FD_Status
            FROM Fixed_Deposit
            WHERE FD_ID=%s
        """, (fd_id,))

        fd = cursor.fetchone()

        if fd is None:

            print("FD ID Not Found.")
            return

        if fd[1] == "Closed":

            print("Fixed Deposit is already Closed.")
            return

        confirm = input(
            "\nConfirm Close Fixed Deposit? (Y/N) : "
        ).strip().upper()

        if confirm != "Y":

            print("Operation Cancelled.")
            return

        cursor.execute("""
            UPDATE Fixed_Deposit
            SET FD_Status='Closed'
            WHERE FD_ID=%s
        """, (fd_id,))

        conn.commit()

        log_audit_action(
            "Fixed Deposit Closed",
            f"FD Ref : {fd[0]}"
        )

        print("\nFixed Deposit Closed Successfully.")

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
# FIXED DEPOSIT STATISTICS
# ==========================================

def fd_statistics():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM Fixed_Deposit
        """)
        total_fd = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM Fixed_Deposit
            WHERE FD_Status='Active'
        """)
        active_fd = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM Fixed_Deposit
            WHERE FD_Status='Closed'
        """)
        closed_fd = cursor.fetchone()[0]

        cursor.execute("""
            SELECT IFNULL(SUM(Deposit_Amount),0)
            FROM Fixed_Deposit
        """)
        total_deposit = cursor.fetchone()[0]

        cursor.execute("""
            SELECT IFNULL(SUM(Maturity_Amount),0)
            FROM Fixed_Deposit
        """)
        total_maturity = cursor.fetchone()[0]

        print("\n")
        print("=" * 60)
        print("         FIXED DEPOSIT STATISTICS")
        print("=" * 60)

        print(f"Total Fixed Deposits : {total_fd}")
        print(f"Active Deposits      : {active_fd}")
        print(f"Closed Deposits      : {closed_fd}")
        print(f"Total Deposit Amount : ₹ {total_deposit}")
        print(f"Total Maturity Amount: ₹ {total_maturity}")

        print("=" * 60)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# FIXED DEPOSIT REPORT
# ==========================================

def fd_report():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                fd.FD_ID,
                fd.FD_Reference_Number,
                c.Customer_Name,
                fd.Deposit_Amount,
                fd.Interest_Rate,
                fd.Deposit_Date,
                fd.Maturity_Date,
                fd.Maturity_Amount,
                fd.FD_Status
            FROM Fixed_Deposit fd
            JOIN Customer c
            ON fd.Customer_ID = c.Customer_ID
            ORDER BY fd.Deposit_Amount DESC
        """)

        records = cursor.fetchall()

        if not records:

            print("No Fixed Deposit Records Found.")
            return

        print("\n")
        print("=" * 110)

        for fd in records:

            print(f"FD ID             : {fd[0]}")
            print(f"Reference Number  : {fd[1]}")
            print(f"Customer Name     : {fd[2]}")
            print(f"Deposit Amount    : ₹ {fd[3]}")
            print(f"Interest Rate     : {fd[4]} %")
            print(f"Deposit Date      : {fd[5]}")
            print(f"Maturity Date     : {fd[6]}")
            print(f"Maturity Amount   : ₹ {fd[7]}")
            print(f"FD Status         : {fd[8]}")

            print("-" * 110)

    except Exception as e:

        print("Error :", e)

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()
# ==========================================
# FIXED DEPOSIT MENU
# ==========================================

def fixed_deposit_menu():

    while True:

        print("\n")
        print("=" * 60)
        print("         FIXED DEPOSIT MANAGEMENT")
        print("=" * 60)

        print("1. Create Fixed Deposit")
        print("2. View All Fixed Deposits")
        print("3. Search Fixed Deposit")
        print("4. Search by FD Reference Number")
        print("5. Close Fixed Deposit")
        print("6. FD Statistics")
        print("7. FD Report")
        print("8. Back")

        choice = input("\nEnter Your Choice : ").strip()

        if choice == "1":

            create_fixed_deposit()

        elif choice == "2":

            view_all_fixed_deposits()

        elif choice == "3":

            search_fixed_deposit()

        elif choice == "4":

            search_fd_by_reference()

        elif choice == "5":

            close_fixed_deposit()

        elif choice == "6":

            fd_statistics()

        elif choice == "7":

            fd_report()

        elif choice == "8":

            print("\nReturning to Main Menu...")
            break

        else:

            print("\nInvalid Choice. Please Try Again.")