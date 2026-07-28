from database import get_connection
from datetime import date
from validations import validate_cheque_leaves
# ==========================================
# APPLY FOR CHEQUE BOOK
# ==========================================

def apply_cheque_book():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        customer_id = input("Enter Customer ID : ").strip()

        # -------------------------------
        # Check Customer Exists
        # -------------------------------
        cursor.execute(
            """
            SELECT Customer_ID,
                   Customer_Name,
                   Account_Status
            FROM Customer
            WHERE Customer_ID=%s
            """,
            (customer_id,)
        )

        customer = cursor.fetchone()

        if customer is None:
            print("\n❌ Customer Not Found.")
            return

        # -------------------------------
        # Check Active Account
        # -------------------------------
        if customer["Account_Status"] != "Active":
            print("\n❌ Cheque Book Can Be Issued Only For Active Accounts.")
            return

        print(f"\nCustomer Name : {customer['Customer_Name']}")

        # -------------------------------
        # Check Existing Pending Request
        # -------------------------------
        cursor.execute(
            """
            SELECT ChequeBook_ID
            FROM Cheque_Book
            WHERE Customer_ID=%s
            AND Request_Status='Pending'
            """,
            (customer_id,)
        )

        request = cursor.fetchone()

        if request:
            print("\n❌ Pending Cheque Book Request Already Exists.")
            return

        # -------------------------------
        # Number Of Leaves
        # -------------------------------
        print("\nAvailable Options")
        print("1. 25 Leaves")
        print("2. 50 Leaves")
        print("3. 100 Leaves")

        choice = input("Choose Option : ").strip()

        leaves = {
            "1": 25,
            "2": 50,
            "3": 100
        }

        if choice not in leaves:
            print("\n❌ Invalid Choice.")
            return

        number_of_leaves = leaves[choice]

        # -------------------------------
        # Insert Request
        # -------------------------------
        cursor.execute(
            """
            INSERT INTO Cheque_Book
            (
                Customer_ID,
                Request_Date,
                Number_of_Leaves,
                Request_Status
            )
            VALUES
            (%s,%s,%s,%s)
            """,
            (
                customer_id,
                date.today(),
                number_of_leaves,
                "Pending"
            )
        )

        conn.commit()

        print("\n====================================")
        print(" Cheque Book Request Submitted")
        print("====================================")
        print("Customer ID :", customer_id)
        print("Leaves      :", number_of_leaves)
        print("Status      : Pending")

    except Exception as e:
        print("\nError :", e)

        if conn:
            conn.rollback()

    finally:
        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()
# ==========================================
# APPROVE CHEQUE BOOK REQUEST
# ==========================================

def approve_request():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        request_id = input("Enter Cheque Book Request ID : ").strip()

        cursor.execute(
            """
            SELECT *
            FROM Cheque_Book
            WHERE ChequeBook_ID=%s
            """,
            (request_id,)
        )

        request = cursor.fetchone()

        if request is None:
            print("\n❌ Request Not Found.")
            return

        if request["Request_Status"] == "Approved":
            print("\n❌ Request Already Approved.")
            return

        if request["Request_Status"] == "Rejected":
            print("\n❌ Rejected Request Cannot Be Approved.")
            return

        cursor.execute(
            """
            UPDATE Cheque_Book
            SET Request_Status='Approved'
            WHERE ChequeBook_ID=%s
            """,
            (request_id,)
        )

        conn.commit()

        print("\n===================================")
        print(" Request Approved Successfully")
        print("===================================")

    except Exception as e:
        print("\nError :", e)

        if conn:
            conn.rollback()

    finally:
        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()


# ==========================================
# UPDATE REQUEST STATUS
# ==========================================

def update_request_status():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        request_id = input("Enter Request ID : ").strip()

        cursor.execute(
            """
            SELECT *
            FROM Cheque_Book
            WHERE ChequeBook_ID=%s
            """,
            (request_id,)
        )

        request = cursor.fetchone()

        if request is None:
            print("\n❌ Request Not Found.")
            return

        print("\nSelect New Status")
        print("1. Pending")
        print("2. Approved")
        print("3. Rejected")
        print("4. Delivered")

        choice = input("Enter Choice : ").strip()

        status = {
            "1": "Pending",
            "2": "Approved",
            "3": "Rejected",
            "4": "Delivered"
        }

        if choice not in status:
            print("\n❌ Invalid Choice.")
            return

        cursor.execute(
            """
            UPDATE Cheque_Book
            SET Request_Status=%s
            WHERE ChequeBook_ID=%s
            """,
            (
                status[choice],
                request_id
            )
        )

        conn.commit()

        print("\n===================================")
        print(" Request Status Updated Successfully")
        print("===================================")
        print("New Status :", status[choice])

    except Exception as e:
        print("\nError :", e)

        if conn:
            conn.rollback()

    finally:
        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()

# ==========================================
# VIEW CHEQUE BOOK REQUEST HISTORY
# ==========================================

def view_request_history():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        customer_id = input("Enter Customer ID : ").strip()

        # -------------------------------
        # Check Customer Exists
        # -------------------------------
        cursor.execute(
            """
            SELECT Customer_ID,
                   Customer_Name
            FROM Customer
            WHERE Customer_ID=%s
            """,
            (customer_id,)
        )

        customer = cursor.fetchone()

        if customer is None:
            print("\n❌ Customer Not Found.")
            return

        # -------------------------------
        # Fetch Request History
        # -------------------------------
        cursor.execute(
            """
            SELECT
                ChequeBook_ID,
                Request_Date,
                Number_of_Leaves,
                Request_Status
            FROM Cheque_Book
            WHERE Customer_ID=%s
            ORDER BY Request_Date DESC
            """,
            (customer_id,)
        )

        requests = cursor.fetchall()

        if not requests:
            print("\n❌ No Cheque Book Requests Found.")
            return

        print("\n==============================================================")
        print("              CHEQUE BOOK REQUEST HISTORY")
        print("==============================================================")
        print(f"Customer ID   : {customer['Customer_ID']}")
        print(f"Customer Name : {customer['Customer_Name']}")
        print("==============================================================")
        print("{:<12} {:<15} {:<12} {:<15}".format(
            "Request ID",
            "Request Date",
            "Leaves",
            "Status"
        ))
        print("--------------------------------------------------------------")

        for request in requests:
            print("{:<12} {:<15} {:<12} {:<15}".format(
                request["ChequeBook_ID"],
                str(request["Request_Date"]),
                request["Number_of_Leaves"],
                request["Request_Status"]
            ))

        print("==============================================================")

    except Exception as e:
        print("\nError :", e)

    finally:
        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()
# ==========================================
# CHEQUE BOOK MANAGEMENT MENU
# ==========================================

def cheque_book_menu():

    while True:

        print("\n======================================")
        print("     CHEQUE BOOK MANAGEMENT")
        print("======================================")
        print("1. Apply for Cheque Book")
        print("2. Approve Request")
        print("3. View Request History")
        print("4. Update Request Status")
        print("5. Back")
        print("======================================")

        choice = input("Enter Your Choice : ").strip()

        if choice == "1":
            apply_cheque_book()

        elif choice == "2":
            approve_request()

        elif choice == "3":
            view_request_history()

        elif choice == "4":
            update_request_status()

        elif choice == "5":
            print("\nReturning to Main Menu...")
            break

        else:
            print("\n❌ Invalid Choice. Please Try Again.")