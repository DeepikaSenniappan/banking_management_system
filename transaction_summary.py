from database import get_connection


# ==========================================
# DAILY TRANSACTION SUMMARY
# ==========================================

def daily_transaction_summary():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT

            DATE(Transaction_Date),

            COUNT(*),

            IFNULL(SUM(Amount),0)

            FROM Transactions

            GROUP BY DATE(Transaction_Date)

            ORDER BY DATE(Transaction_Date) DESC
            """
        )

        records = cursor.fetchall()

        if not records:

            print("No Transaction Records Found.")

            return

        print("\n")
        print("=" * 70)
        print("        DAILY TRANSACTION SUMMARY")
        print("=" * 70)

        for row in records:

            print(f"Date               : {row[0]}")
            print(f"Transactions       : {row[1]}")
            print(f"Total Amount       : ₹ {row[2]}")
            print("-" * 70)

    except Exception as e:

        print("Error :", e)

    finally:

        try:
            cursor.close()
            conn.close()
        except:
            pass


# ==========================================
# MONTHLY TRANSACTION SUMMARY
# ==========================================

def monthly_transaction_summary():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT

            DATE_FORMAT(Transaction_Date,'%Y-%m'),

            COUNT(*),

            IFNULL(SUM(Amount),0)

            FROM Transactions

            GROUP BY DATE_FORMAT(Transaction_Date,'%Y-%m')

            ORDER BY DATE_FORMAT(Transaction_Date,'%Y-%m') DESC
            """
        )

        records = cursor.fetchall()

        if not records:

            print("No Monthly Records Found.")

            return

        print("\n")
        print("=" * 70)
        print("       MONTHLY TRANSACTION SUMMARY")
        print("=" * 70)

        for row in records:

            print(f"Month              : {row[0]}")
            print(f"Transactions       : {row[1]}")
            print(f"Total Amount       : ₹ {row[2]}")
            print("-" * 70)

    except Exception as e:

        print("Error :", e)

    finally:

        try:
            cursor.close()
            conn.close()
        except:
            pass


# ==========================================
# DEPOSIT SUMMARY
# ==========================================

def deposit_summary():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT

            COUNT(*),

            IFNULL(SUM(Amount),0)

            FROM Transactions

            WHERE Transaction_Type='Deposit'
            """
        )

        result = cursor.fetchone()

        print("\n")
        print("=" * 50)
        print("        DEPOSIT SUMMARY")
        print("=" * 50)
        print(f"Total Deposits     : {result[0]}")
        print(f"Deposit Amount     : ₹ {result[1]}")
        print("=" * 50)

    except Exception as e:

        print("Error :", e)

    finally:

        try:
            cursor.close()
            conn.close()
        except:
            pass

# ==========================================
# WITHDRAWAL SUMMARY
# ==========================================

def withdrawal_summary():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT

            COUNT(*),

            IFNULL(SUM(Amount),0)

            FROM Transactions

            WHERE Transaction_Type='Withdrawal'
            """
        )

        result = cursor.fetchone()

        print("\n")
        print("=" * 50)
        print("      WITHDRAWAL SUMMARY")
        print("=" * 50)
        print(f"Total Withdrawals : {result[0]}")
        print(f"Withdrawal Amount : ₹ {result[1]}")
        print("=" * 50)

    except Exception as e:

        print("Error :", e)

    finally:

        try:
            cursor.close()
            conn.close()
        except:
            pass


# ==========================================
# TRANSFER SUMMARY
# ==========================================

def transfer_summary():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT

            COUNT(*),

            IFNULL(SUM(Amount),0)

            FROM Transactions

            WHERE Transaction_Type='Transfer'
            """
        )

        result = cursor.fetchone()

        print("\n")
        print("=" * 50)
        print("        TRANSFER SUMMARY")
        print("=" * 50)
        print(f"Total Transfers   : {result[0]}")
        print(f"Transfer Amount   : ₹ {result[1]}")
        print("=" * 50)

    except Exception as e:

        print("Error :", e)

    finally:

        try:
            cursor.close()
            conn.close()
        except:
            pass


# ==========================================
# CUSTOMER TRANSACTION HISTORY
# ==========================================

def customer_transaction_history():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        account_number = input("Enter Account Number : ").strip()

        cursor.execute(
            """
            SELECT

            Transaction_ID,
            Transaction_Type,
            Amount,
            Transaction_Date

            FROM Transactions

            WHERE Account_Number=%s

            ORDER BY Transaction_Date DESC
            """,
            (account_number,)
        )

        rows = cursor.fetchall()

        if not rows:

            print("No Transactions Found.")

            return

        print("\n")
        print("=" * 80)
        print("      CUSTOMER TRANSACTION HISTORY")
        print("=" * 80)

        for row in rows:

            print(f"Transaction ID : {row[0]}")
            print(f"Type           : {row[1]}")
            print(f"Amount         : ₹ {row[2]}")
            print(f"Date           : {row[3]}")
            print("-" * 80)

    except Exception as e:

        print("Error :", e)

    finally:

        try:
            cursor.close()
            conn.close()
        except:
            pass


# ==========================================
# TRANSACTION STATISTICS
# ==========================================

def transaction_statistics():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        cursor.execute("""
        SELECT COUNT(*)
        FROM Transactions
        """)

        total_transactions = cursor.fetchone()[0]

        cursor.execute("""
        SELECT IFNULL(SUM(Amount),0)
        FROM Transactions
        """)

        total_amount = cursor.fetchone()[0]

        print("\n")
        print("=" * 50)
        print("      TRANSACTION STATISTICS")
        print("=" * 50)
        print(f"Total Transactions : {total_transactions}")
        print(f"Total Amount       : ₹ {total_amount}")
        print("=" * 50)

    except Exception as e:

        print("Error :", e)

    finally:

        try:
            cursor.close()
            conn.close()
        except:
            pass


# ==========================================
# TRANSACTION SUMMARY MENU
# ==========================================

def transaction_summary_menu():

    while True:

        print("\n")
        print("=" * 50)
        print("     TRANSACTION SUMMARY")
        print("=" * 50)

        print("1. Daily Transaction Summary")
        print("2. Monthly Transaction Summary")
        print("3. Deposit Summary")
        print("4. Withdrawal Summary")
        print("5. Transfer Summary")
        print("6. Customer Transaction History")
        print("7. Transaction Statistics")
        print("8. Back")

        choice = input("\nEnter Your Choice : ").strip()

        if choice == "1":

            daily_transaction_summary()

        elif choice == "2":

            monthly_transaction_summary()

        elif choice == "3":

            deposit_summary()

        elif choice == "4":

            withdrawal_summary()

        elif choice == "5":

            transfer_summary()

        elif choice == "6":

            customer_transaction_history()

        elif choice == "7":

            transaction_statistics()

        elif choice == "8":

            print("Returning to Main Menu...")
            break

        else:

            print("Invalid Choice. Please Try Again.")