from audit import log_audit_action
from database import get_connection
from validations import validate_ifsc, validate_account_number, validate_required


def add_beneficiary():
    conn = get_connection()
    if conn is None: return
    cursor = conn.cursor()
    try:
        customer_id = validate_required(input("Customer ID: "), "Customer ID")
        name = validate_required(input("Beneficiary name: "), "Beneficiary name")
        account = validate_account_number(input("Beneficiary account number: ").strip())
        bank = validate_required(input("Bank name: "), "Bank name")
        ifsc = validate_ifsc(input("IFSC code: ").strip()); nickname = input("Nickname (optional): ").strip()
        favourite = input("Favourite (Yes/No): ").strip().lower() in {"yes", "y"}
        cursor.execute("SELECT Account_Number FROM Customer WHERE Customer_ID=%s", (customer_id,)); owner = cursor.fetchone()
        if not owner: print("Customer not found."); return
        if owner[0] == account: print("A customer cannot add their own account as beneficiary."); return
        cursor.execute("SELECT 1 FROM Beneficiary WHERE Customer_ID=%s AND Beneficiary_Account_Number=%s", (customer_id, account))
        if cursor.fetchone(): print("Duplicate beneficiary account number."); return
        cursor.execute("INSERT INTO Beneficiary (Customer_ID, Beneficiary_Name, Beneficiary_Account_Number, Bank_Name, IFSC_Code, Beneficiary_Nickname, Is_Favourite) VALUES (%s,%s,%s,%s,%s,%s,%s)", (customer_id,name,account,bank,ifsc,nickname,favourite))
        conn.commit(); log_audit_action("Beneficiary", "Beneficiary Addition", account,
                                       f"Added for customer ID {customer_id}"); print("Beneficiary added.")
    except Exception as error: conn.rollback(); print("Invalid beneficiary:", error)
    finally: cursor.close(); conn.close()


def _list(query, params=()):
    conn=get_connection()
    if conn is None:return
    cursor=conn.cursor()
    try:
        cursor.execute(query,params); rows=cursor.fetchall(); print(*rows,sep="\n") if rows else print("No beneficiaries found.")
    finally:cursor.close();conn.close()

def view_beneficiaries(): _list("SELECT Beneficiary_ID, Beneficiary_Name, Beneficiary_Account_Number, Beneficiary_Nickname, Is_Favourite, Beneficiary_Status FROM Beneficiary WHERE Customer_ID=%s", (input("Customer ID: ").strip(),))
def search_beneficiary():
    value=input("Search name, nickname, or account: ").strip(); _list("SELECT Beneficiary_ID, Customer_ID, Beneficiary_Name, Beneficiary_Account_Number, Beneficiary_Status FROM Beneficiary WHERE Beneficiary_Name LIKE %s OR Beneficiary_Nickname LIKE %s OR Beneficiary_Account_Number LIKE %s", (f"%{value}%",)*3)
def favourite_beneficiaries(): _list("SELECT Beneficiary_ID, Beneficiary_Name, Beneficiary_Account_Number, Beneficiary_Nickname FROM Beneficiary WHERE Customer_ID=%s AND Is_Favourite=1", (input("Customer ID: ").strip(),))


def edit_beneficiary():
    """Update only the beneficiary values the operator supplies."""
    conn = get_connection()
    if conn is None: return
    cursor = conn.cursor()
    try:
        ident = input("Beneficiary ID: ").strip()
        cursor.execute("SELECT Beneficiary_Name, Bank_Name, IFSC_Code, Beneficiary_Nickname, Is_Favourite FROM Beneficiary WHERE Beneficiary_ID=%s", (ident,))
        current = cursor.fetchone()
        if not current:
            print("Beneficiary not found."); return
        print("Leave a value blank to retain it.")
        name = input(f"Name ({current[0]}): ").strip() or current[0]
        bank = input(f"Bank ({current[1] or ''}): ").strip() or current[1]
        ifsc_input = input(f"IFSC ({current[2] or ''}): ").strip()
        ifsc = validate_ifsc(ifsc_input) if ifsc_input else current[2]
        nickname = input(f"Nickname ({current[3] or ''}): ").strip() or current[3]
        favourite_input = input(f"Favourite [Yes/No] ({'Yes' if current[4] else 'No'}): ").strip().lower()
        favourite = current[4] if not favourite_input else favourite_input in {"yes", "y"}
        cursor.execute("UPDATE Beneficiary SET Beneficiary_Name=%s, Bank_Name=%s, IFSC_Code=%s, Beneficiary_Nickname=%s, Is_Favourite=%s WHERE Beneficiary_ID=%s", (name, bank, ifsc, nickname, favourite, ident))
        conn.commit(); log_audit_action("Beneficiary", "Updated", ident); print("Beneficiary updated.")
    except Exception as error:
        conn.rollback(); print("Beneficiary update error:", error)
    finally: cursor.close(); conn.close()


def list_by_status():
    customer_id = input("Customer ID: ").strip()
    status = input("Status (Active/Inactive): ").strip().title()
    if status not in {"Active", "Inactive"}:
        print("Status must be Active or Inactive."); return
    _list("SELECT Beneficiary_ID, Beneficiary_Name, Beneficiary_Account_Number, Beneficiary_Nickname, Is_Favourite, Beneficiary_Status FROM Beneficiary WHERE Customer_ID=%s AND Beneficiary_Status=%s", (customer_id, status))

def change_status(active):
    conn=get_connection()
    if conn is None:return
    cursor=conn.cursor()
    try:
        ident=input("Beneficiary ID: ").strip(); status="Active" if active else "Inactive"
        cursor.execute("UPDATE Beneficiary SET Beneficiary_Status=%s WHERE Beneficiary_ID=%s", (status,ident))
        if not cursor.rowcount: print("Beneficiary not found."); return
        conn.commit(); log_audit_action("Beneficiary", f"Beneficiary {status}", ident,
                                       f"Beneficiary status set to {status}"); print(f"Beneficiary {status.lower()}.")
    finally: cursor.close();conn.close()

def beneficiary_menu():
    actions={"1":add_beneficiary,"2":view_beneficiaries,"3":search_beneficiary,"4":favourite_beneficiaries,"5":edit_beneficiary,"6":list_by_status,"7":lambda:change_status(True),"8":lambda:change_status(False)}
    while True:
        print("\nBENEFICIARIES\n1. Add\n2. View customer beneficiaries\n3. Search\n4. Favourites\n5. Edit\n6. View by status\n7. Activate\n8. Deactivate\n9. Back")
        choice=input("Choice: ").strip()
        if choice=="9":return
        action=actions.get(choice)
        action() if action else print("Invalid choice.")
