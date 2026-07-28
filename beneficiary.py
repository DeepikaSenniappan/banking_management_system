from audit import log_audit_action
from database import get_connection
from validations import validate_ifsc


def add_beneficiary():
    conn = get_connection()
    if conn is None: return
    cursor = conn.cursor()
    try:
        customer_id = input("Customer ID: ").strip(); name = input("Beneficiary name: ").strip()
        account = input("Beneficiary account number: ").strip(); bank = input("Bank name: ").strip()
        ifsc = validate_ifsc(input("IFSC code: ").strip()); nickname = input("Nickname (optional): ").strip()
        favourite = input("Favourite (Yes/No): ").strip().lower() in {"yes", "y"}
        cursor.execute("SELECT Account_Number FROM Customer WHERE Customer_ID=%s", (customer_id,)); owner = cursor.fetchone()
        if not owner: print("Customer not found."); return
        if owner[0] == account: print("A customer cannot add their own account as beneficiary."); return
        cursor.execute("SELECT 1 FROM Beneficiary WHERE Customer_ID=%s AND Beneficiary_Account_Number=%s", (customer_id, account))
        if cursor.fetchone(): print("Duplicate beneficiary account number."); return
        cursor.execute("INSERT INTO Beneficiary (Customer_ID, Beneficiary_Name, Beneficiary_Account_Number, Bank_Name, IFSC_Code, Beneficiary_Nickname, Is_Favourite) VALUES (%s,%s,%s,%s,%s,%s,%s)", (customer_id,name,account,bank,ifsc,nickname,favourite))
        conn.commit(); log_audit_action("Beneficiary", "Added", account); print("Beneficiary added.")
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

def change_status(active):
    conn=get_connection()
    if conn is None:return
    cursor=conn.cursor()
    try:
        ident=input("Beneficiary ID: ").strip(); status="Active" if active else "Inactive"
        cursor.execute("UPDATE Beneficiary SET Beneficiary_Status=%s WHERE Beneficiary_ID=%s", (status,ident))
        if not cursor.rowcount: print("Beneficiary not found."); return
        conn.commit(); log_audit_action("Beneficiary", status, ident); print(f"Beneficiary {status.lower()}.")
    finally: cursor.close();conn.close()

def beneficiary_menu():
    actions={"1":add_beneficiary,"2":view_beneficiaries,"3":search_beneficiary,"4":favourite_beneficiaries,"5":lambda:change_status(True),"6":lambda:change_status(False)}
    while True:
        print("\nBENEFICIARIES\n1. Add\n2. View customer beneficiaries\n3. Search\n4. Favourites\n5. Activate\n6. Deactivate\n7. Back")
        choice=input("Choice: ").strip()
        if choice=="7":return
        action=actions.get(choice)
        action() if action else print("Invalid choice.")
