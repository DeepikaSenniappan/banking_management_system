from database import get_connection
from datetime import date
from validations import validate_card_number
# ==========================================
# ISSUE DEBIT CARD
# ==========================================

def issue_debit_card():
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
            SELECT Customer_ID, Customer_Name
            FROM Customer
            WHERE Customer_ID=%s
            """,
            (customer_id,)
        )

        customer = cursor.fetchone()

        if customer is None:
            print("\n❌ Customer Not Found.")
            return

        print(f"\nCustomer Name : {customer['Customer_Name']}")

        # -------------------------------
        # Card Number
        # -------------------------------
        card_number = input("Enter 16 Digit Card Number : ").strip()

        if not card_number.isdigit() or len(card_number) != 16:
            print("\n❌ Invalid Card Number.")
            return

        # -------------------------------
        # Duplicate Card Number
        # -------------------------------
        cursor.execute(
            """
            SELECT Card_ID
            FROM Debit_Card
            WHERE Card_Number=%s
            """,
            (card_number,)
        )

        duplicate = cursor.fetchone()

        if duplicate:
            print("\n❌ Card Number Already Exists.")
            return

        # -------------------------------
        # Card Type
        # -------------------------------
        print("\nAvailable Card Types")
        print("1. Visa")
        print("2. MasterCard")
        print("3. RuPay")

        choice = input("Choose Card Type : ").strip()

        card_types = {
            "1": "Visa",
            "2": "MasterCard",
            "3": "RuPay"
        }

        if choice not in card_types:
            print("\n❌ Invalid Choice.")
            return

        card_type = card_types[choice]

        # -------------------------------
        # Prevent Multiple Active Cards
        # -------------------------------
        cursor.execute(
            """
            SELECT Card_ID
            FROM Debit_Card
            WHERE Customer_ID=%s
            AND Card_Type=%s
            AND Card_Status='Active'
            """,
            (customer_id, card_type)
        )

        active_card = cursor.fetchone()

        if active_card:
            print(f"\n❌ Customer Already Has An Active {card_type} Card.")
            return

        # -------------------------------
        # Issue & Expiry Date
        # -------------------------------
        issue_date = date.today()

        expiry_date = date(
            issue_date.year + 5,
            issue_date.month,
            issue_date.day
        )

        # -------------------------------
        # Insert Card
        # -------------------------------
        cursor.execute(
            """
            INSERT INTO Debit_Card
            (
                Customer_ID,
                Card_Number,
                Card_Type,
                Issue_Date,
                Expiry_Date,
                Card_Status
            )
            VALUES
            (%s,%s,%s,%s,%s,%s)
            """,
            (
                customer_id,
                card_number,
                card_type,
                issue_date,
                expiry_date,
                "Active"
            )
        )

        conn.commit()

        print("\n===================================")
        print(" Debit Card Issued Successfully ")
        print("===================================")
        print("Customer ID :", customer_id)
        print("Card Type   :", card_type)
        print("Status      : Active")
        print("Issue Date  :", issue_date)
        print("Expiry Date :", expiry_date)

    except Exception as e:
        print("\nError :", e)

        if conn:
            conn.rollback()

    finally:
        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()

from database import get_connection


# ==========================================
# BLOCK DEBIT CARD
# ==========================================

def block_card():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        card_number = input("Enter Card Number : ").strip()

        cursor.execute(
            """
            SELECT Card_ID,
                   Card_Number,
                   Card_Status
            FROM Debit_Card
            WHERE Card_Number=%s
            """,
            (card_number,)
        )

        card = cursor.fetchone()

        if card is None:
            print("\n❌ Debit Card Not Found.")
            return

        if card["Card_Status"] == "Blocked":
            print("\n❌ Card is Already Blocked.")
            return

        if card["Card_Status"] == "Expired":
            print("\n❌ Expired Card Cannot Be Blocked.")
            return

        cursor.execute(
            """
            UPDATE Debit_Card
            SET Card_Status='Blocked'
            WHERE Card_Number=%s
            """,
            (card_number,)
        )

        conn.commit()

        print("\n================================")
        print(" Debit Card Blocked Successfully ")
        print("================================")
        print("Card Number :", card_number)
        print("Status      : Blocked")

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
# UNBLOCK DEBIT CARD
# ==========================================

def unblock_card():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        card_number = input("Enter Card Number : ").strip()

        cursor.execute(
            """
            SELECT Card_ID,
                   Card_Number,
                   Card_Status
            FROM Debit_Card
            WHERE Card_Number=%s
            """,
            (card_number,)
        )

        card = cursor.fetchone()

        if card is None:
            print("\n❌ Debit Card Not Found.")
            return

        if card["Card_Status"] == "Active":
            print("\n❌ Card is Already Active.")
            return

        if card["Card_Status"] == "Expired":
            print("\n❌ Expired Card Cannot Be Unblocked.")
            return

        cursor.execute(
            """
            UPDATE Debit_Card
            SET Card_Status='Active'
            WHERE Card_Number=%s
            """,
            (card_number,)
        )

        conn.commit()

        print("\n==================================")
        print(" Debit Card Unblocked Successfully ")
        print("==================================")
        print("Card Number :", card_number)
        print("Status      : Active")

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
# VIEW DEBIT CARD DETAILS
# ==========================================

def view_card_details():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        card_number = input("Enter Card Number : ").strip()

        # ----------------------------------
        # Fetch Card Details
        # ----------------------------------
        cursor.execute(
            """
            SELECT
                dc.Card_ID,
                dc.Card_Number,
                dc.Card_Type,
                dc.Issue_Date,
                dc.Expiry_Date,
                dc.Card_Status,
                c.Customer_ID,
                c.Customer_Name,
                c.Account_Number
            FROM Debit_Card dc
            JOIN Customer c
                ON dc.Customer_ID = c.Customer_ID
            WHERE dc.Card_Number = %s
            """,
            (card_number,)
        )

        card = cursor.fetchone()

        if card is None:
            print("\n❌ Debit Card Not Found.")
            return

        print("\n==========================================")
        print("        DEBIT CARD DETAILS")
        print("==========================================")

        print(f"Card ID         : {card['Card_ID']}")
        print(f"Customer ID     : {card['Customer_ID']}")
        print(f"Customer Name   : {card['Customer_Name']}")
        print(f"Account Number  : {card['Account_Number']}")
        print(f"Card Number     : {card['Card_Number']}")
        print(f"Card Type       : {card['Card_Type']}")
        print(f"Issue Date      : {card['Issue_Date']}")
        print(f"Expiry Date     : {card['Expiry_Date']}")
        print(f"Card Status     : {card['Card_Status']}")

        print("==========================================")

    except Exception as e:
        print("\nError :", e)

    finally:
        if 'cursor' in locals():
            cursor.close()

        if 'conn' in locals() and conn.is_connected():
            conn.close()
from datetime import date

# ==========================================
# REPLACE EXPIRED DEBIT CARD
# ==========================================

def replace_expired_card():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        old_card_number = input("Enter Existing Card Number : ").strip()

        cursor.execute(
            """
            SELECT *
            FROM Debit_Card
            WHERE Card_Number=%s
            """,
            (old_card_number,)
        )

        card = cursor.fetchone()

        if card is None:
            print("\n❌ Debit Card Not Found.")
            return

        today = date.today()

        # Check whether card is eligible for replacement
        if card["Expiry_Date"] > today and card["Card_Status"] != "Expired":
            print("\n❌ Card has not expired yet.")
            return

        new_card_number = input("Enter New 16 Digit Card Number : ").strip()

        if not new_card_number.isdigit() or len(new_card_number) != 16:
            print("\n❌ Invalid Card Number.")
            return

        # Duplicate validation
        cursor.execute(
            """
            SELECT Card_ID
            FROM Debit_Card
            WHERE Card_Number=%s
            """,
            (new_card_number,)
        )

        duplicate = cursor.fetchone()

        if duplicate:
            print("\n❌ Card Number Already Exists.")
            return

        issue_date = today
        expiry_date = date(
            issue_date.year + 5,
            issue_date.month,
            issue_date.day
        )

        # Mark old card as expired
        cursor.execute(
            """
            UPDATE Debit_Card
            SET Card_Status='Expired'
            WHERE Card_ID=%s
            """,
            (card["Card_ID"],)
        )

        # Insert new card
        cursor.execute(
            """
            INSERT INTO Debit_Card
            (
                Customer_ID,
                Card_Number,
                Card_Type,
                Issue_Date,
                Expiry_Date,
                Card_Status
            )
            VALUES
            (%s,%s,%s,%s,%s,%s)
            """,
            (
                card["Customer_ID"],
                new_card_number,
                card["Card_Type"],
                issue_date,
                expiry_date,
                "Active"
            )
        )

        conn.commit()

        print("\n====================================")
        print(" Debit Card Replaced Successfully")
        print("====================================")
        print("Old Card :", old_card_number)
        print("New Card :", new_card_number)
        print("Status   : Active")
        print("Issue Date :", issue_date)
        print("Expiry Date:", expiry_date)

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
# DEBIT CARD MENU
# ==========================================

def debit_card_menu():

    while True:

        print("\n======================================")
        print("      DEBIT CARD MANAGEMENT")
        print("======================================")
        print("1. Issue Debit Card")
        print("2. Block Debit Card")
        print("3. Unblock Debit Card")
        print("4. View Card Details")
        print("5. Replace Expired Card")
        print("6. Back")
        print("======================================")

        choice = input("Enter Your Choice : ").strip()

        if choice == "1":
            issue_debit_card()

        elif choice == "2":
            block_card()

        elif choice == "3":
            unblock_card()

        elif choice == "4":
            view_card_details()

        elif choice == "5":
            replace_expired_card()

        elif choice == "6":
            print("\nReturning to Main Menu...")
            break

        else:
            print("\n❌ Invalid Choice. Please Try Again.")