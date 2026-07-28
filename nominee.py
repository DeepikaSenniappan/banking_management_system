from database import get_connection
from validations import validate_phone_number
# ==========================================
# ADD NOMINEE
# ==========================================

def add_nominee():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        customer_id = input("Enter Customer ID : ").strip()

        # ---------------------------------
        # Check Customer Exists
        # ---------------------------------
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

        print(f"\nCustomer Name : {customer['Customer_Name']}")

        nominee_name = input("Enter Nominee Name : ").strip()

        relationship = input("Enter Relationship : ").strip()

        contact_number = input("Enter Contact Number : ").strip()

        # ---------------------------------
        # Contact Number Validation
        # ---------------------------------
        if not contact_number.isdigit():
            print("\n❌ Contact Number Should Contain Only Digits.")
            return

        if len(contact_number) != 10:
            print("\n❌ Contact Number Must Be 10 Digits.")
            return

        # ---------------------------------
        # Duplicate Nominee Check
        # ---------------------------------
        cursor.execute(
            """
            SELECT Nominee_ID
            FROM Nominee
            WHERE Customer_ID=%s
            AND Nominee_Name=%s
            """,
            (
                customer_id,
                nominee_name
            )
        )

        nominee = cursor.fetchone()

        if nominee:
            print("\n❌ Nominee Already Exists.")
            return

        # ---------------------------------
        # Insert Nominee
        # ---------------------------------
        cursor.execute(
            """
            INSERT INTO Nominee
            (
                Customer_ID,
                Nominee_Name,
                Relationship,
                Contact_Number
            )
            VALUES
            (%s,%s,%s,%s)
            """,
            (
                customer_id,
                nominee_name,
                relationship,
                contact_number
            )
        )

        conn.commit()

        print("\n===================================")
        print(" Nominee Added Successfully ")
        print("===================================")
        print("Customer ID :", customer_id)
        print("Nominee     :", nominee_name)
        print("Relationship:", relationship)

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
# UPDATE NOMINEE DETAILS
# ==========================================

def update_nominee():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        nominee_id = input("Enter Nominee ID : ").strip()

        cursor.execute(
            """
            SELECT *
            FROM Nominee
            WHERE Nominee_ID=%s
            """,
            (nominee_id,)
        )

        nominee = cursor.fetchone()

        if nominee is None:
            print("\n❌ Nominee Not Found.")
            return

        print("\nCurrent Nominee Details")
        print("-------------------------")
        print("Nominee Name :", nominee["Nominee_Name"])
        print("Relationship :", nominee["Relationship"])
        print("Contact No   :", nominee["Contact_Number"])

        nominee_name = input(
            "\nEnter New Nominee Name (Press Enter to Keep Same) : "
        ).strip()

        relationship = input(
            "Enter New Relationship (Press Enter to Keep Same) : "
        ).strip()

        contact_number = input(
            "Enter New Contact Number (Press Enter to Keep Same) : "
        ).strip()

        if nominee_name == "":
            nominee_name = nominee["Nominee_Name"]

        if relationship == "":
            relationship = nominee["Relationship"]

        if contact_number == "":
            contact_number = nominee["Contact_Number"]

        # Contact Number Validation
        if not contact_number.isdigit() or len(contact_number) != 10:
            print("\n❌ Contact Number Must Be 10 Digits.")
            return

        cursor.execute(
            """
            UPDATE Nominee
            SET
                Nominee_Name=%s,
                Relationship=%s,
                Contact_Number=%s
            WHERE Nominee_ID=%s
            """,
            (
                nominee_name,
                relationship,
                contact_number,
                nominee_id
            )
        )

        conn.commit()

        print("\n===================================")
        print(" Nominee Updated Successfully")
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
# DELETE NOMINEE
# ==========================================

def delete_nominee():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        nominee_id = input("Enter Nominee ID : ").strip()

        cursor.execute(
            """
            SELECT *
            FROM Nominee
            WHERE Nominee_ID=%s
            """,
            (nominee_id,)
        )

        nominee = cursor.fetchone()

        if nominee is None:
            print("\n❌ Nominee Not Found.")
            return

        confirm = input(
            "Are You Sure You Want To Delete This Nominee? (Y/N) : "
        ).strip().upper()

        if confirm != "Y":
            print("\nDeletion Cancelled.")
            return

        cursor.execute(
            """
            DELETE FROM Nominee
            WHERE Nominee_ID=%s
            """,
            (nominee_id,)
        )

        conn.commit()

        print("\n===================================")
        print(" Nominee Deleted Successfully")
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
# VIEW NOMINEE INFORMATION
# ==========================================

def view_nominee():
    try:
        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor(dictionary=True)

        customer_id = input("Enter Customer ID : ").strip()

        # ---------------------------------
        # Check Customer Exists
        # ---------------------------------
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

        # ---------------------------------
        # Fetch Nominee Details
        # ---------------------------------
        cursor.execute(
            """
            SELECT
                Nominee_ID,
                Nominee_Name,
                Relationship,
                Contact_Number
            FROM Nominee
            WHERE Customer_ID=%s
            ORDER BY Nominee_Name
            """,
            (customer_id,)
        )

        nominees = cursor.fetchall()

        if not nominees:
            print("\n❌ No Nominee Found For This Customer.")
            return

        print("\n==============================================================")
        print("                 NOMINEE DETAILS")
        print("==============================================================")
        print("Customer ID   :", customer["Customer_ID"])
        print("Customer Name :", customer["Customer_Name"])
        print("==============================================================")

        print("{:<12} {:<20} {:<20} {:<15}".format(
            "Nominee ID",
            "Nominee Name",
            "Relationship",
            "Contact No"
        ))

        print("--------------------------------------------------------------")

        for nominee in nominees:
            print("{:<12} {:<20} {:<20} {:<15}".format(
                nominee["Nominee_ID"],
                nominee["Nominee_Name"],
                nominee["Relationship"],
                nominee["Contact_Number"]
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
# NOMINEE MANAGEMENT MENU
# ==========================================

def nominee_menu():

    while True:

        print("\n======================================")
        print("       NOMINEE MANAGEMENT")
        print("======================================")
        print("1. Add Nominee")
        print("2. Update Nominee")
        print("3. Delete Nominee")
        print("4. View Nominee Information")
        print("5. Back")
        print("======================================")

        choice = input("Enter Your Choice : ").strip()

        if choice == "1":
            add_nominee()

        elif choice == "2":
            update_nominee()

        elif choice == "3":
            delete_nominee()

        elif choice == "4":
            view_nominee()

        elif choice == "5":
            print("\nReturning To Main Menu...")
            break

        else:
            print("\n❌ Invalid Choice. Please Try Again.")