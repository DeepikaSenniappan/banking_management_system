from database import get_connection
from datetime import date

# ==========================================
# TODAY'S TRANSACTIONS
# ==========================================

def today_transactions():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                Transaction_ID,
                Account_Number,
                Transaction_Type,
                Amount,
                Transaction_Date
            FROM Transactions
            WHERE DATE(Transaction_Date) = CURDATE()
            ORDER BY Transaction_Date DESC
        """)

        transactions = cursor.fetchall()

        if not transactions:
            print("\n❌ No Transactions Found For Today.")
            return

        print("\n==========================================================================")
        print("                     TODAY'S TRANSACTIONS")
        print("==========================================================================")

        print("{:<15} {:<18} {:<18} {:<15} {:<20}".format(
            "Transaction ID",
            "Account Number",
            "Type",
            "Amount",
            "Date"
        ))

        print("--------------------------------------------------------------------------")

        for transaction in transactions:

            print("{:<15} {:<18} {:<18} {:<15} {:<20}".format(
                transaction["Transaction_ID"],
                transaction["Account_Number"],
                transaction["Transaction_Type"],
                transaction["Amount"],
                str(transaction["Transaction_Date"])
            ))

        print("==========================================================================")

    except Exception as e:

        print("\nError :", e)

    finally:

        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()

# ==========================================
# FAILED TRANSACTIONS
# ==========================================

def failed_transactions():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                Transaction_ID,
                Account_Number,
                Transaction_Type,
                Amount,
                Transaction_Status,
                Transaction_Date
            FROM Transactions
            WHERE Transaction_Status = 'Failed'
            ORDER BY Transaction_Date DESC
        """)

        transactions = cursor.fetchall()

        if not transactions:
            print("\n❌ No Failed Transactions Found.")
            return

        print("\n===================================================================================")
        print("                           FAILED TRANSACTIONS")
        print("===================================================================================")

        print("{:<10} {:<18} {:<15} {:<12} {:<12} {:<20}".format(
            "Txn ID",
            "Account No",
            "Type",
            "Amount",
            "Status",
            "Date"
        ))

        print("-----------------------------------------------------------------------------------")

        for transaction in transactions:

            print("{:<10} {:<18} {:<15} {:<12} {:<12} {:<20}".format(
                transaction["Transaction_ID"],
                transaction["Account_Number"],
                transaction["Transaction_Type"],
                transaction["Amount"],
                transaction["Transaction_Status"],
                str(transaction["Transaction_Date"])
            ))

        print("===================================================================================")

    except Exception as e:

        print("\nError :", e)

    finally:

        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()

# ==========================================
# HIGH VALUE TRANSACTIONS
# ==========================================

def high_value_transactions():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        amount = float(input("Enter Minimum Transaction Amount : "))

        cursor.execute("""
            SELECT
                Transaction_ID,
                Account_Number,
                Transaction_Type,
                Amount,
                Transaction_Date
            FROM Transactions
            WHERE Amount >= %s
            ORDER BY Amount DESC
            """,
            (amount,)
        )

        transactions = cursor.fetchall()

        if not transactions:
            print("\n❌ No High Value Transactions Found.")
            return

        print("\n================================================================================")
        print("                     HIGH VALUE TRANSACTIONS")
        print("================================================================================")

        print("{:<12} {:<18} {:<15} {:<15} {:<20}".format(
            "Txn ID",
            "Account No",
            "Type",
            "Amount",
            "Date"
        ))

        print("--------------------------------------------------------------------------------")

        for transaction in transactions:

            print("{:<12} {:<18} {:<15} {:<15} {:<20}".format(
                transaction["Transaction_ID"],
                transaction["Account_Number"],
                transaction["Transaction_Type"],
                transaction["Amount"],
                str(transaction["Transaction_Date"])
            ))

        print("================================================================================")

    except ValueError:
        print("\n❌ Invalid Amount.")

    except Exception as e:
        print("\nError :", e)

    finally:

        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()
# ==========================================
# ACCOUNT-WISE TRANSACTION SUMMARY
# ==========================================

def transaction_summary():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        account_number = input("Enter Account Number : ").strip()

        # ---------------------------------
        # Check Account Exists
        # ---------------------------------

        cursor.execute("""
            SELECT Customer_Name
            FROM Customer
            WHERE Account_Number=%s
        """, (account_number,))

        customer = cursor.fetchone()

        if customer is None:
            print("\n❌ Account Not Found.")
            return

        # ---------------------------------
        # Total Transactions
        # ---------------------------------

        cursor.execute("""
            SELECT
                COUNT(*) AS Total_Transactions,
                IFNULL(SUM(CASE
                    WHEN Transaction_Type='Deposit'
                    THEN Amount
                    ELSE 0
                END),0) AS Total_Deposit,

                IFNULL(SUM(CASE
                    WHEN Transaction_Type='Withdraw'
                    THEN Amount
                    ELSE 0
                END),0) AS Total_Withdraw,

                IFNULL(SUM(CASE
                    WHEN Transaction_Type='Transfer'
                    THEN Amount
                    ELSE 0
                END),0) AS Total_Transfer

            FROM Transactions
            WHERE Account_Number=%s
        """, (account_number,))

        summary = cursor.fetchone()

        print("\n===============================================")
        print("        TRANSACTION SUMMARY")
        print("===============================================")
        print("Customer Name       :", customer["Customer_Name"])
        print("Account Number      :", account_number)
        print("-----------------------------------------------")
        print("Total Transactions  :", summary["Total_Transactions"])
        print("Total Deposit       :", summary["Total_Deposit"])
        print("Total Withdraw      :", summary["Total_Withdraw"])
        print("Total Transfer      :", summary["Total_Transfer"])
        print("===============================================")

    except Exception as e:

        print("\nError :", e)

    finally:

        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()
# ==========================================
# TRANSACTION MONITORING MENU
# ==========================================

def monitoring_menu():

    while True:

        print("\n==========================================")
        print("      TRANSACTION MONITORING")
        print("==========================================")
        print("1. Today's Transactions")
        print("2. Failed Transactions")
        print("3. High Value Transactions")
        print("4. Transaction Summary")
        print("5. Back")
        print("==========================================")

        choice = input("Enter Your Choice : ").strip()

        if choice == "1":
            today_transactions()

        elif choice == "2":
            failed_transactions()

        elif choice == "3":
            high_value_transactions()

        elif choice == "4":
            transaction_summary()

        elif choice == "5":
            print("\nReturning To Main Menu...")
            break

        else:
            print("\n❌ Invalid Choice. Please Try Again.")