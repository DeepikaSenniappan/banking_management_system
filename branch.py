from audit import log_audit_action
from database import get_connection
from validations import validate_ifsc, validate_phone


def add_branch():
    conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:
        name=input("Branch name: ").strip();ifsc=validate_ifsc(input("IFSC code: ").strip());address=input("Branch address: ").strip();manager=input("Manager name: ").strip();phone=validate_phone(input("Contact number: ").strip())
        cursor.execute("SELECT 1 FROM Branch WHERE Branch_Name=%s OR IFSC_Code=%s",(name,ifsc))
        if cursor.fetchone():print("Duplicate branch name or IFSC code.");return
        cursor.execute("INSERT INTO Branch (Branch_Name,IFSC_Code,Branch_Address,Manager_Name,Contact_Number) VALUES (%s,%s,%s,%s,%s)",(name,ifsc,address,manager,phone));conn.commit();log_audit_action("Branch","Added",cursor.lastrowid);print("Branch added.")
    except Exception as error:conn.rollback();print("Error:",error)
    finally:cursor.close();conn.close()

def view_branches():
    conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:cursor.execute("SELECT Branch_ID,Branch_Name,IFSC_Code,Branch_Address,Manager_Name,Contact_Number FROM Branch ORDER BY Branch_Name");print(*(cursor.fetchall() or ["No branches found."]),sep="\n")
    finally:cursor.close();conn.close()

def update_branch():
    conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:
        ident=input("Branch ID: ").strip();cursor.execute("SELECT Branch_Name,IFSC_Code,Branch_Address,Manager_Name,Contact_Number FROM Branch WHERE Branch_ID=%s",(ident,));old=cursor.fetchone()
        if not old:print("Branch not found.");return
        name=input(f"Name ({old[0]}): ").strip() or old[0];ifsc=input(f"IFSC ({old[1]}): ").strip();address=input(f"Address ({old[2]}): ").strip() or old[2];manager=input(f"Manager ({old[3]}): ").strip() or old[3];phone=input(f"Contact ({old[4]}): ").strip()
        cursor.execute("UPDATE Branch SET Branch_Name=%s,IFSC_Code=%s,Branch_Address=%s,Manager_Name=%s,Contact_Number=%s WHERE Branch_ID=%s",(name,validate_ifsc(ifsc) if ifsc else old[1],address,manager,validate_phone(phone) if phone else old[4],ident));conn.commit();log_audit_action("Branch","Updated",ident);print("Branch updated.")
    except Exception as error:conn.rollback();print("Error:",error)
    finally:cursor.close();conn.close()

def delete_branch():
    conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:
        ident=input("Branch ID: ").strip();cursor.execute("SELECT COUNT(*) FROM Customer WHERE Branch_ID=%s",(ident,))
        if cursor.fetchone()[0]:print("Reassign customers before deleting this branch.");return
        cursor.execute("DELETE FROM Branch WHERE Branch_ID=%s",(ident,));conn.commit();print("Branch deleted." if cursor.rowcount else "Branch not found.")
    finally:cursor.close();conn.close()

def assign_customer_branch():
    conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:
        account=input("Customer account number: ").strip();branch=input("Branch ID: ").strip();cursor.execute("SELECT 1 FROM Branch WHERE Branch_ID=%s",(branch,))
        if not cursor.fetchone():print("Branch not found.");return
        cursor.execute("UPDATE Customer SET Branch_ID=%s WHERE Account_Number=%s",(branch,account));conn.commit();print("Customer assigned." if cursor.rowcount else "Customer not found.")
    finally:cursor.close();conn.close()

def branch_customers():
    ident=input("Branch ID: ").strip();conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:cursor.execute("SELECT Customer_ID,Customer_Name,Account_Number,Mobile_Number FROM Customer WHERE Branch_ID=%s",(ident,));print(*(cursor.fetchall() or ["No customers found."]),sep="\n")
    finally:cursor.close();conn.close()

def branch_menu():
    actions={"1":add_branch,"2":view_branches,"3":update_branch,"4":delete_branch,"5":assign_customer_branch,"6":branch_customers}
    while True:
        print("\nBRANCH MANAGEMENT\n1. Add\n2. View\n3. Update\n4. Delete\n5. Assign customer\n6. Branch-wise customers\n7. Back");choice=input("Choice: ").strip()
        if choice=="7":return
        action=actions.get(choice);action() if action else print("Invalid choice.")
