from audit import log_audit_action
from database import get_connection
from validations import (
    validate_name,
    validate_required,
    validate_account_number,
    check_duplicate_account,
    check_duplicate_mobile,
    validate_phone,
    validate_email,
    validate_account_type,
    validate_opening_balance,
    validate_pan,
    validate_aadhaar,
    validate_annual_income,
    validate_date_of_birth,
    validate_pin_code,
    validate_kyc_status,
    check_duplicate_pan,
    check_duplicate_aadhaar
)
from utils import format_currency, confirm_action
from utils import print_menu
from exceptions import DuplicateCustomerError


def _print_customer_record(customer):
    print("-" * 70)
    print(f"Customer ID      : {customer[0]}")
    print(f"Customer Name    : {customer[1]}")
    print(f"Account Number   : {customer[2]}")
    print(f"Account Type     : {customer[3]}")
    print(f"Mobile Number    : {customer[4]}")
    print(f"Email            : {customer[5]}")
    print(f"Address          : {customer[6]}")
    print(f"Balance          : {format_currency(customer[7])}")
    print(f"Account Status   : {customer[8]}")
    print(f"Aadhaar Number   : {customer[9]}")
    print(f"PAN Number       : {customer[10]}")
    print(f"Date of Birth    : {customer[11]}")
    print(f"Occupation       : {customer[12]}")
    print(f"Annual Income    : {format_currency(customer[13])}")
    print(f"City / State     : {customer[14]} / {customer[15]}")
    print(f"PIN Code         : {customer[16]}")
    print(f"Nominee          : {customer[17]}")
    print(f"KYC Status       : {customer[18]}")
    print(f"Account Created  : {customer[19]}")
    print(f"Last Updated     : {customer[20]}")


def add_customer():
    try:
        conn = get_connection()
        if conn is None:
            return
        cursor = conn.cursor()

        print("\n========== Add Customer ==========")

        name = input("Enter Customer Name : ").strip()
        validate_name(name)

        account_number = input("Enter Account Number (10 digits) : ").strip()
        validate_account_number(account_number)
        if check_duplicate_account(account_number):
            raise DuplicateCustomerError("An account with this account number already exists.")

        account_type = input("Enter Account Type (Savings/Current) : ").strip()
        validate_account_type(account_type)

        phone = input("Enter Mobile Number : ").strip()
        validate_phone(phone)
        if check_duplicate_mobile(phone):
            return

        email = input("Enter Email : ").strip()
        validate_email(email)

        address = validate_required(input("Enter Address : "), "Address")

        aadhaar = input("Enter Aadhaar Number : ").strip()
        validate_aadhaar(aadhaar)

        if check_duplicate_aadhaar(aadhaar):
            print("Aadhaar Number already exists.")
            return

        pan = input("Enter PAN Number : ").strip().upper()
        validate_pan(pan)

        if check_duplicate_pan(pan):
            print("PAN Number already exists.")
            return

        occupation = validate_required(input("Enter Occupation : "), "Occupation")
        date_of_birth = validate_date_of_birth(input("Enter Date of Birth (YYYY-MM-DD) : ").strip())

        annual_income = input("Enter Annual Income : ").strip()
        annual_income = validate_annual_income(annual_income)

        city = validate_required(input("Enter City : "), "City")
        state = validate_required(input("Enter State : "), "State")
        pin_code = validate_pin_code(input("Enter PIN Code : ").strip())

        nominee = input("Nominee Available (Yes/No) : ").strip().title()

        if nominee not in ["Yes", "No"]:
            nominee = "No"

        kyc = input("KYC Status (Pending/Verified/Rejected) : ").strip()
        kyc = validate_kyc_status(kyc)

        balance = input("Enter Opening Balance : ").strip()
        validate_opening_balance(balance)

        cursor.execute(
            """
            INSERT INTO Customer
            (Customer_Name, Account_Number, Account_Type, Mobile_Number, Email, Address, Balance, Available_Balance, Account_Status, Aadhaar_Number, PAN_Number, Date_Of_Birth, Occupation, Annual_Income, City, State, PIN_Code, Nominee_Available, KYC_Status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Active', %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (name, account_number, account_type.title(), phone, email, address, float(balance), float(balance), aadhaar, pan, date_of_birth, occupation, annual_income, city, state, pin_code, nominee, kyc)
        )
        conn.commit()

        log_audit_action("Customer", "Customer Creation", account_number,
                         "New customer profile created")
        print("\nCustomer Added Successfully.")

    except (ValueError, DuplicateCustomerError) as e:
        print("Validation Error :", e)
    except Exception as e:
        print("Error :", e)
        if conn:
            conn.rollback()
    finally:
        try:
            cursor.close()
            conn.close()
        except Exception:
            pass


def view_customers():
    try:
        conn = get_connection()
        if conn is None:
            return
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                Customer_ID,
                Customer_Name,
                Account_Number,
                Account_Type,
                Mobile_Number,
                Email,
                Address,
                Balance,
                Account_Status,
                Aadhaar_Number,
                PAN_Number,
                Date_Of_Birth,
                Occupation,
                Annual_Income,
                City,
                State,
                PIN_Code,
                Nominee_Available,
                KYC_Status,
                Account_Opening_Date,
                Last_Updated_At
            FROM Customer
            ORDER BY Customer_ID
            """
        )

        records = cursor.fetchall()
        print("\n========== CUSTOMER LIST ==========")

        if not records:
            print("No Customers Found.")
            return

        for row in records:
            _print_customer_record(row)

    except Exception as e:
        print("Error :", e)
    finally:
        try:
            cursor.close()
            conn.close()
        except Exception:
            pass


def search_customer():
    try:
        conn = get_connection()
        if conn is None:
            return
        cursor = conn.cursor()

        print("\nSearch by:")
        print("1. Customer ID")
        print("2. Customer Name")
        print("3. Account Number")
        print("4. Mobile Number")
        print("5. PAN Number")
        print("6. Aadhaar Number")
        print("7. Transaction Reference Number")
        choice = input("Enter your choice : ").strip()

        search_map = {
            "1": "Customer_ID",
            "2": "Customer_Name",
            "3": "Account_Number",
            "4": "Mobile_Number",
            "5": "PAN_Number",
            "6": "Aadhaar_Number",
            "7": "Transaction_Reference_Number",
        }

        if choice not in search_map:
            print("Invalid Choice.")
            return

        value = input(f"Enter {search_map[choice]} : ").strip()
        if choice == "7":
            query = """
            SELECT c.Customer_ID, c.Customer_Name, c.Account_Number, c.Account_Type,
                c.Mobile_Number, c.Email, c.Address, c.Balance, c.Account_Status,
                c.Aadhaar_Number, c.PAN_Number, c.Date_Of_Birth, c.Occupation, c.Annual_Income,
                c.City, c.State, c.PIN_Code, c.Nominee_Available, c.KYC_Status,
                c.Account_Opening_Date, c.Last_Updated_At
            FROM Customer c JOIN Transactions t ON t.Account_Number=c.Account_Number
            WHERE t.Transaction_Reference_Number LIKE %s ORDER BY c.Customer_ID
            """
        else:
            query = f"""
            SELECT
                Customer_ID,
                Customer_Name,
                Account_Number,
                Account_Type,
                Mobile_Number,
                Email,
                Address,
                Balance,
                Account_Status,
                Aadhaar_Number,
                PAN_Number,
                Date_Of_Birth,
                Occupation,
                Annual_Income,
                City,
                State,
                PIN_Code,
                Nominee_Available,
                KYC_Status,
                Account_Opening_Date,
                Last_Updated_At
            FROM Customer
            WHERE {search_map[choice]} LIKE %s
            ORDER BY Customer_ID
            """

        cursor.execute(query, (f"%{value}%",))
        records = cursor.fetchall()

        if not records:
            print("Customer Not Found.")
            return

        print("\n========== CUSTOMER DETAILS ==========")
        for row in records:
            _print_customer_record(row)

    except Exception as e:
        print("Error :", e)
    finally:
        try:
            cursor.close()
            conn.close()
        except Exception:
            pass


def update_customer():

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        account_number = input("Enter Account Number : ").strip()

        cursor.execute("""
        SELECT
            Customer_Name,
            Mobile_Number,
            Email,
            Address,
            Account_Status,
            Aadhaar_Number,
            PAN_Number,
            Occupation,
            Annual_Income,
            Nominee_Available,
            KYC_Status,
            Date_Of_Birth,
            City,
            State,
            PIN_Code
        FROM Customer
        WHERE Account_Number=%s
        """, (account_number,))

        customer = cursor.fetchone()

        if customer is None:
            print("Customer Not Found.")
            return

        print("\nLeave blank to keep existing values.\n")

        name = input(f"Customer Name ({customer[0]}) : ").strip()
        phone = input(f"Mobile Number ({customer[1]}) : ").strip()
        email = input(f"Email ({customer[2]}) : ").strip()
        address = input(f"Address ({customer[3]}) : ").strip()
        status = input(f"Account Status ({customer[4]}) [Active/Inactive/Blocked] : ").strip()

        aadhaar = input(f"Aadhaar Number ({customer[5]}) : ").strip()
        pan = input(f"PAN Number ({customer[6]}) : ").strip().upper()
        occupation = input(f"Occupation ({customer[7]}) : ").strip()
        annual_income = input(f"Annual Income ({customer[8]}) : ").strip()
        nominee = input(f"Nominee Available ({customer[9]}) [Yes/No] : ").strip()
        kyc = input(f"KYC Status ({customer[10]}) [Pending/Verified/Rejected] : ").strip()
        date_of_birth = input(f"Date of Birth ({customer[11]}) [YYYY-MM-DD] : ").strip()
        city = input(f"City ({customer[12]}) : ").strip()
        state = input(f"State ({customer[13]}) : ").strip()
        pin_code = input(f"PIN Code ({customer[14]}) : ").strip()

        name = customer[0] if name == "" else validate_name(name)

        phone = customer[1] if phone == "" else validate_phone(phone)
        if phone != customer[1] and check_duplicate_mobile(phone):
            print("Mobile Number already exists.")
            return

        email = customer[2] if email == "" else validate_email(email)
        address = customer[3] if address == "" else address

        status = customer[4] if status == "" else status.title()

        if status not in ["Active", "Inactive", "Blocked"]:
            print("Invalid Account Status.")
            return

        aadhaar = customer[5] if aadhaar == "" else validate_aadhaar(aadhaar)

        if aadhaar != customer[5] and check_duplicate_aadhaar(aadhaar):
            print("Aadhaar Number already exists.")
            return

        pan = customer[6] if pan == "" else validate_pan(pan)

        if pan != customer[6] and check_duplicate_pan(pan):
            print("PAN Number already exists.")
            return

        occupation = customer[7] if occupation == "" else occupation

        annual_income = (
            customer[8]
            if annual_income == ""
            else validate_annual_income(annual_income)
        )

        nominee = customer[9] if nominee == "" else nominee.title()

        if nominee not in ["Yes", "No"]:
            print("Nominee must be Yes or No.")
            return

        kyc = customer[10] if kyc == "" else validate_kyc_status(kyc)
        date_of_birth = customer[11] if date_of_birth == "" else validate_date_of_birth(date_of_birth)
        city = customer[12] if city == "" else city
        state = customer[13] if state == "" else state
        pin_code = customer[14] if pin_code == "" else validate_pin_code(pin_code)

        cursor.execute("""
        UPDATE Customer
        SET
            Customer_Name=%s,
            Mobile_Number=%s,
            Email=%s,
            Address=%s,
            Account_Status=%s,
            Aadhaar_Number=%s,
            PAN_Number=%s,
            Occupation=%s,
            Annual_Income=%s,
            Nominee_Available=%s,
            KYC_Status=%s,
            Date_Of_Birth=%s,
            City=%s,
            State=%s,
            PIN_Code=%s
        WHERE Account_Number=%s
        """, (
            name,
            phone,
            email,
            address,
            status,
            aadhaar,
            pan,
            occupation,
            annual_income,
            nominee,
            kyc,
            date_of_birth,
            city,
            state,
            pin_code,
            account_number
        ))

        conn.commit()

        log_audit_action(
            "Customer",
            "Customer updated",
            account_number,
            previous_value=str({"name": customer[0], "phone": customer[1], "email": customer[2], "status": customer[4]}),
            updated_value=str({"name": name, "phone": phone, "email": email, "status": status})
        )

        print("\nCustomer Updated Successfully.")

    except ValueError as e:
        print("Validation Error :", e)

    except Exception as e:

        print("Error :", e)

        if conn:
            conn.rollback()

    finally:

        try:
            if cursor:
                cursor.close()

            if conn:
                conn.close()

        except Exception:
            pass
def delete_customer():
    try:
        conn = get_connection()
        if conn is None:
            return
        cursor = conn.cursor()

        account_number = input("Enter Account Number : ").strip()
        cursor.execute(
            "SELECT Customer_ID, Customer_Name, Account_Number FROM Customer WHERE Account_Number=%s",
            (account_number,),
        )
        customer = cursor.fetchone()

        if not customer:
            print("Customer Not Found.")
            return

        cursor.execute(
            "SELECT COUNT(*) FROM Transactions WHERE Account_Number=%s",
            (account_number,),
        )
        transaction_count = cursor.fetchone()[0]
        if transaction_count > 0:
            print("Customer cannot be deleted because transaction history exists.")
            return

        if not confirm_action("Are you sure you want to delete this customer? (Y/N): "):
            print("Deletion Cancelled.")
            return

        cursor.execute("DELETE FROM Customer WHERE Account_Number=%s", (account_number,))
        conn.commit()

        log_audit_action("Customer", "Customer Deletion", account_number,
                         "Customer profile deleted")
        print("Customer Deleted Successfully.")

    except Exception as e:
        print("Error :", e)
        if conn:
            conn.rollback()
    finally:
        try:
            cursor.close()
            conn.close()
        except Exception:
            pass


def update_customer_kyc():
    """Dedicated KYC action with a compact audit record."""
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        account = input("Enter Account Number: ").strip()
        status = validate_kyc_status(input("KYC Status (Pending/Verified/Rejected): ").strip())
        cursor.execute("UPDATE Customer SET KYC_Status=%s WHERE Account_Number=%s", (status, account))
        if not cursor.rowcount:
            print("Customer not found.")
            return
        conn.commit()
        log_audit_action("Customer", "KYC Updated", account, status)
        print("KYC status updated.")
    except Exception as error:
        conn.rollback()
        print("Error:", error)
    finally:
        cursor.close()
        conn.close()


def change_account_status():
    """Explicit Activate, Deactivate and Block workflow with a status audit trail."""
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        account = validate_account_number(input("Enter Account Number: ").strip())
        cursor.execute("SELECT Account_Status FROM Customer WHERE Account_Number=%s", (account,))
        row = cursor.fetchone()
        if not row:
            print("Invalid account number.")
            return
        print("1. Activate\n2. Deactivate\n3. Block")
        selected = input("Choose status action: ").strip()
        statuses = {"1": "Active", "2": "Inactive", "3": "Blocked"}
        new_status = statuses.get(selected)
        if not new_status:
            print("Invalid status action.")
            return
        previous = row[0]
        if previous == new_status:
            print(f"Account is already {new_status.lower()}.")
            return
        cursor.execute("UPDATE Customer SET Account_Status=%s WHERE Account_Number=%s", (new_status, account))
        cursor.execute("""INSERT INTO Account_Status_History
            (Account_Number, Previous_Status, New_Status, Remarks) VALUES (%s,%s,%s,%s)""",
            (account, previous, new_status, "Account status changed through customer management"))
        conn.commit()
        log_audit_action("Account", "Status changed", account, previous_value=previous, updated_value=new_status)
        print(f"Account status updated to {new_status}.")
    except ValueError as error:
        conn.rollback()
        print("Status update error:", error)
    except Exception as error:
        conn.rollback()
        print("Status update error:", error)
    finally:
        cursor.close()
        conn.close()


def customer_profile_summary():
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        account = input("Enter Account Number: ").strip()
        cursor.execute("""SELECT c.Customer_ID, c.Customer_Name, c.Account_Number, c.Account_Type,
            c.Mobile_Number, c.Email, c.Address, c.City, c.State, c.PIN_Code, c.Date_Of_Birth,
            c.Occupation, c.Annual_Income, c.Available_Balance, c.KYC_Status, c.Nominee_Available,
            c.Account_Status, c.Is_Frozen, c.Account_Opening_Date, c.Last_Updated_At, b.Branch_Name
            FROM Customer c LEFT JOIN Branch b ON b.Branch_ID=c.Branch_ID
            WHERE c.Account_Number=%s""", (account,))
        row = cursor.fetchone()
        if not row:
            print("Customer not found.")
            return
        labels = ("Customer ID", "Name", "Account", "Type", "Mobile", "Email", "Address", "City", "State", "PIN code", "Date of birth", "Occupation", "Annual income", "Available balance", "KYC", "Nominee", "Status", "Frozen", "Account created", "Last updated", "Branch")
        print("\n========== CUSTOMER PROFILE SUMMARY ==========")
        for label, value in zip(labels, row):
            print(f"{label:<20}: {value}")
    finally:
        cursor.close()
        conn.close()


def customer_menu():
    actions = {"1": add_customer, "2": view_customers, "3": search_customer, "4": update_customer,
               "5": delete_customer, "6": update_customer_kyc, "7": customer_profile_summary,
               "8": change_account_status}
    while True:
        print_menu("CUSTOMER MANAGEMENT", [
            (1, "Add customer"), (2, "View all customers"), (3, "Search customer"),
            (4, "Update customer"), (5, "Delete customer"), (6, "Update KYC"),
            (7, "Profile summary"), (8, "Activate / deactivate / block account"),
        ])
        choice = input("Choice: ").strip()
        if choice == "9":
            return
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid choice.")
