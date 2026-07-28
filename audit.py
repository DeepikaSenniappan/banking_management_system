"""Audit trail helpers used by every banking workflow."""
from datetime import datetime
import random
import string

from database import get_connection


def generate_reference(prefix="TXN"):
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
    return f"{prefix}-{timestamp}-{''.join(random.choices(string.ascii_uppercase + string.digits, k=4))}"


def log_audit_action(module_name, action, record_id="", remarks="", user_name="System",
                     previous_value=None, updated_value=None):
    """Write a complete audit row.  The optional values keep legacy callers compatible."""
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("""INSERT INTO Audit_Log
            (User_Name, Module_Name, Action_Performed, Reference_Number, User_Action, Record_ID, Remarks,
             Previous_Value, Updated_Value)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (user_name, module_name, action, str(record_id), action, str(record_id), remarks,
             previous_value, updated_value))
        conn.commit()
    except Exception as error:
        conn.rollback()
        print("Audit Log Error:", error)
    finally:
        cursor.close()
        conn.close()


def view_audit_logs():
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT User_Name, Module_Name, Action_Performed, Record_ID, Previous_Value, Updated_Value, Action_DateTime FROM Audit_Log ORDER BY Action_DateTime DESC")
        for row in cursor.fetchall() or []:
            print(row)
    finally:
        cursor.close()
        conn.close()
