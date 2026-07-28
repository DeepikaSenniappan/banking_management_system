from audit import log_audit_action
from database import get_connection
from validations import validate_email, validate_phone


def add_employee():
    conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:
        name=input("Employee name: ").strip(); designation=input("Designation: ").strip(); branch=input("Branch ID: ").strip()
        email=validate_email(input("Email: ").strip()); phone=validate_phone(input("Phone number: ").strip())
        cursor.execute("SELECT 1 FROM Branch WHERE Branch_ID=%s",(branch,))
        if not cursor.fetchone(): print("Branch not found.");return
        cursor.execute("INSERT INTO Employee (Employee_Name, Designation, Branch_ID, Email, Phone_Number) VALUES (%s,%s,%s,%s,%s)",(name,designation,branch,email,phone))
        conn.commit();log_audit_action("Employee","Added",cursor.lastrowid);print("Employee added.")
    except Exception as error:conn.rollback();print("Error:",error)
    finally:cursor.close();conn.close()

def update_employee():
    conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:
        ident=input("Employee ID: ").strip();cursor.execute("SELECT Employee_Name, Designation, Branch_ID, Email, Phone_Number FROM Employee WHERE Employee_ID=%s",(ident,));old=cursor.fetchone()
        if not old:print("Employee not found.");return
        name=input(f"Name ({old[0]}): ").strip() or old[0]; designation=input(f"Designation ({old[1]}): ").strip() or old[1]; branch=input(f"Branch ({old[2]}): ").strip() or old[2]
        email=input(f"Email ({old[3]}): ").strip(); phone=input(f"Phone ({old[4]}): ").strip(); email=validate_email(email) if email else old[3];phone=validate_phone(phone) if phone else old[4]
        cursor.execute("UPDATE Employee SET Employee_Name=%s, Designation=%s, Branch_ID=%s, Email=%s, Phone_Number=%s WHERE Employee_ID=%s",(name,designation,branch,email,phone,ident));conn.commit();log_audit_action("Employee","Updated",ident);print("Employee updated.")
    finally:cursor.close();conn.close()

def find_employee(detail=False):
    value=input("Employee ID, name, or email: ").strip();conn=get_connection()
    if not conn:return
    cursor=conn.cursor()
    try:
        cursor.execute("SELECT e.Employee_ID,e.Employee_Name,e.Designation,b.Branch_Name,e.Email,e.Phone_Number FROM Employee e LEFT JOIN Branch b ON b.Branch_ID=e.Branch_ID WHERE CAST(e.Employee_ID AS CHAR)=%s OR e.Employee_Name LIKE %s OR e.Email LIKE %s",(value,f"%{value}%",f"%{value}%"));print(*(cursor.fetchall() or ["No employees found."]),sep="\n")
    finally:cursor.close();conn.close()

def employee_menu():
    actions={"1":add_employee,"2":update_employee,"3":find_employee,"4":lambda:find_employee(True)}
    while True:
        print("\nEMPLOYEE MANAGEMENT\n1. Add\n2. Update\n3. Search\n4. View details\n5. Back");choice=input("Choice: ").strip()
        if choice=="5":return
        action=actions.get(choice);action() if action else print("Invalid choice.")
