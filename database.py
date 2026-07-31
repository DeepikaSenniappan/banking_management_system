"""Database connection and idempotent schema migration helpers."""

import re

import mysql.connector


SCHEMA = {
    "Branch": """Branch_ID INT AUTO_INCREMENT PRIMARY KEY, Branch_Name VARCHAR(100) NOT NULL,
        IFSC_Code VARCHAR(11) NULL, Branch_Address VARCHAR(255) NULL, Manager_Name VARCHAR(100) NULL,
        Contact_Number VARCHAR(15) NULL""",
    "Customer": """Customer_ID BIGINT AUTO_INCREMENT PRIMARY KEY, Customer_Name VARCHAR(100) NOT NULL,
        Account_Number VARCHAR(30) NOT NULL, Account_Type VARCHAR(20) DEFAULT 'Savings',
        Mobile_Number VARCHAR(15) NOT NULL, Email VARCHAR(100) NOT NULL, Address VARCHAR(255) NULL,
        Balance DECIMAL(14,2) DEFAULT 0.00, Branch_ID INT NULL, Account_Status VARCHAR(20) DEFAULT 'Active',
        Aadhaar_Number VARCHAR(12) NULL, PAN_Number VARCHAR(10) NULL, Date_Of_Birth DATE NULL,
        Occupation VARCHAR(100) NULL, Annual_Income DECIMAL(14,2) DEFAULT 0.00,
        City VARCHAR(100) NULL, State VARCHAR(100) NULL, PIN_Code VARCHAR(6) NULL,
        Nominee_Available VARCHAR(3) DEFAULT 'No',
        KYC_Status VARCHAR(10) DEFAULT 'Pending', Account_Opening_Date DATETIME DEFAULT CURRENT_TIMESTAMP,
        Last_Login_Date DATETIME NULL, Last_Transaction_Date DATETIME NULL, Minimum_Balance DECIMAL(14,2) DEFAULT 0.00,
        Available_Balance DECIMAL(14,2) DEFAULT 0.00, Is_Frozen TINYINT(1) DEFAULT 0,
        Last_Updated_At DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP""",
    "Account_Status_History": """History_ID BIGINT AUTO_INCREMENT PRIMARY KEY, Account_Number VARCHAR(30) NOT NULL,
        Previous_Status VARCHAR(20) NULL, New_Status VARCHAR(20) NOT NULL, Remarks VARCHAR(255) NULL,
        Changed_At DATETIME DEFAULT CURRENT_TIMESTAMP""",
    "Transactions": """Transaction_ID BIGINT AUTO_INCREMENT PRIMARY KEY,
        Transaction_Reference_Number VARCHAR(50) NOT NULL, Account_Number VARCHAR(30) NOT NULL,
        Customer_ID BIGINT NULL, Transaction_Type VARCHAR(30) NOT NULL, Amount DECIMAL(14,2) NOT NULL,
        Transaction_DateTime DATETIME DEFAULT CURRENT_TIMESTAMP, Transaction_Status VARCHAR(20) DEFAULT 'Success',
        Transaction_Channel VARCHAR(20) DEFAULT 'Branch', Transaction_Remarks VARCHAR(255) NULL,
        Balance_After_Transaction DECIMAL(14,2) NULL,
        Branch_ID INT NULL, Transfer_Reference_Number VARCHAR(50) NULL, Reversed TINYINT(1) DEFAULT 0,
        Reversal_Reason VARCHAR(255) NULL, Reversal_Date DATETIME NULL, Reversed_Reference_Number VARCHAR(50) NULL""",
    "Transfer_History": """Transfer_ID BIGINT AUTO_INCREMENT PRIMARY KEY, Transfer_Reference_Number VARCHAR(50) NOT NULL,
        Sender_Account_Number VARCHAR(30) NOT NULL, Receiver_Account_Number VARCHAR(30) NOT NULL,
        Transfer_Amount DECIMAL(14,2) NOT NULL, Transfer_Remarks VARCHAR(255) NULL,
        Transfer_DateTime DATETIME DEFAULT CURRENT_TIMESTAMP""",
    "Beneficiary": """Beneficiary_ID BIGINT AUTO_INCREMENT PRIMARY KEY, Customer_ID BIGINT NOT NULL,
        Beneficiary_Name VARCHAR(100) NOT NULL, Beneficiary_Account_Number VARCHAR(30) NOT NULL,
        Bank_Name VARCHAR(100) NULL, IFSC_Code VARCHAR(11) NULL, Beneficiary_Nickname VARCHAR(100) NULL,
        Is_Favourite TINYINT(1) DEFAULT 0, Beneficiary_Status VARCHAR(12) DEFAULT 'Active',
        Created_At DATETIME DEFAULT CURRENT_TIMESTAMP""",
    "Loan": """Loan_ID BIGINT AUTO_INCREMENT PRIMARY KEY, Customer_ID BIGINT NOT NULL,
        Loan_Reference_Number VARCHAR(50) NOT NULL, Loan_Type VARCHAR(50) NULL, Loan_Category VARCHAR(50) NULL,
        Loan_Amount DECIMAL(14,2) NOT NULL, Interest_Rate DECIMAL(6,2) NOT NULL, Loan_Tenure INT NOT NULL,
        EMI_Amount DECIMAL(14,2) DEFAULT 0.00, Processing_Fee DECIMAL(14,2) DEFAULT 0.00,
        EMI_Start_Date DATE NULL, EMI_Due_Date DATE NULL, Outstanding_Amount DECIMAL(14,2) DEFAULT 0.00,
        Loan_Status VARCHAR(20) DEFAULT 'Pending', Loan_Remarks VARCHAR(255) NULL,
        Application_Date DATETIME DEFAULT CURRENT_TIMESTAMP, Approval_Date DATETIME NULL, Closure_Date DATETIME NULL""",
    "Loan_History": """History_ID BIGINT AUTO_INCREMENT PRIMARY KEY, Loan_ID BIGINT NOT NULL,
        Action VARCHAR(50) NOT NULL, Amount DECIMAL(14,2) NULL, Remarks VARCHAR(255) NULL,
        Action_DateTime DATETIME DEFAULT CURRENT_TIMESTAMP""",
    "Fixed_Deposit": """FD_ID BIGINT AUTO_INCREMENT PRIMARY KEY, Customer_ID BIGINT NOT NULL,
        FD_Reference_Number VARCHAR(50) NOT NULL, Deposit_Amount DECIMAL(14,2) NOT NULL,
        Interest_Rate DECIMAL(6,2) NOT NULL, Tenure_Months INT NOT NULL, Deposit_Date DATE NOT NULL,
        Maturity_Date DATE NOT NULL, Maturity_Amount DECIMAL(14,2) NOT NULL, FD_Status VARCHAR(20) DEFAULT 'Active',
        Nominee_Name VARCHAR(100) NULL, Interest_Payout_Type VARCHAR(20) DEFAULT 'Maturity',
        Auto_Renewal VARCHAR(3) DEFAULT 'No', FD_Remarks VARCHAR(255) NULL, Closure_Date DATETIME NULL,
        Penalty_Amount DECIMAL(14,2) DEFAULT 0.00""",
    "FD_Renewal_History": """Renewal_ID BIGINT AUTO_INCREMENT PRIMARY KEY, FD_ID BIGINT NOT NULL,
        Old_Maturity_Date DATE NULL, New_Maturity_Date DATE NULL, Renewed_At DATETIME DEFAULT CURRENT_TIMESTAMP""",
    "Employee": """Employee_ID INT AUTO_INCREMENT PRIMARY KEY, Employee_Name VARCHAR(100) NOT NULL,
        Designation VARCHAR(100) NOT NULL, Branch_ID INT NULL, Email VARCHAR(100) NOT NULL,
        Phone_Number VARCHAR(15) NOT NULL, Created_At DATETIME DEFAULT CURRENT_TIMESTAMP""",
    "Audit_Log": """Audit_ID BIGINT AUTO_INCREMENT PRIMARY KEY, User_Name VARCHAR(100) DEFAULT 'System',
        Module_Name VARCHAR(100) NOT NULL, Action_Performed VARCHAR(100) NOT NULL,
        Reference_Number VARCHAR(100) NULL, User_Action VARCHAR(100) NULL, Record_ID VARCHAR(100) NULL, Remarks VARCHAR(255) NULL,
        Previous_Value TEXT NULL, Updated_Value TEXT NULL,
        Action_DateTime DATETIME DEFAULT CURRENT_TIMESTAMP""",
    "Scheduled_Transaction": """Schedule_ID BIGINT AUTO_INCREMENT PRIMARY KEY, Customer_ID BIGINT NOT NULL,
        Account_Number VARCHAR(30) NOT NULL, Transaction_Type VARCHAR(20) NOT NULL,
        Beneficiary_Account VARCHAR(30) NULL, Amount DECIMAL(14,2) NOT NULL,
        Scheduled_Date DATE NOT NULL, Remarks VARCHAR(255) NULL, Status VARCHAR(20) DEFAULT 'Pending',
        Cancellation_Date DATETIME NULL, Executed_Date DATETIME NULL, Created_At DATETIME DEFAULT CURRENT_TIMESTAMP""",
}


def get_connection():
    try:
        connection = mysql.connector.connect(host="localhost", user="root", password="Kamal@15120602",
                                             port="3307", database="banking_management_db")
        ensure_schema(connection)
        return connection
    except mysql.connector.Error as err:
        print("Database Connection Error:", err)
        return None


def ensure_schema(connection):
    """Create tables and add missing columns without removing existing user data."""
    cursor = connection.cursor()
    try:
        for name, definition in SCHEMA.items():
            cursor.execute(f"CREATE TABLE IF NOT EXISTS `{name}` ({definition})")
        for table, definition in SCHEMA.items():
            cursor.execute(f"SHOW COLUMNS FROM `{table}`")
            existing = {row[0] for row in cursor.fetchall()}
            for part in re.split(r",\s*(?=[A-Za-z_]+\s)", definition):
                column = part.strip().split()[0]
                if column.upper() not in {"PRIMARY", "FOREIGN", "UNIQUE", "KEY", "CONSTRAINT"} and column not in existing:
                    cursor.execute(f"ALTER TABLE `{table}` ADD COLUMN {part.strip()}")
        # Legacy installations used shorter VARCHAR fields.  Expand them so
        # current transaction labels and audit values cannot be truncated.
        for statement in (
            "ALTER TABLE `Transactions` MODIFY COLUMN `Transaction_Type` VARCHAR(30) NOT NULL",
            "ALTER TABLE `Transactions` MODIFY COLUMN `Transaction_Channel` VARCHAR(20) NULL",
            "ALTER TABLE `Transactions` MODIFY COLUMN `Transaction_Remarks` VARCHAR(255) NULL",
            "ALTER TABLE `Audit_Log` MODIFY COLUMN `Action_Performed` VARCHAR(100) NOT NULL",
        ):
            try:
                cursor.execute(statement)
            except mysql.connector.Error:
                pass
        indexes = [
            ("Customer", "ux_customer_account", "Account_Number"), ("Customer", "ux_customer_pan", "PAN_Number"),
            ("Customer", "ux_customer_aadhaar", "Aadhaar_Number"), ("Transactions", "ux_transaction_ref", "Transaction_Reference_Number"),
            ("Transactions", "ix_transactions_account_date", "Account_Number, Transaction_DateTime"),
            ("Transactions", "ix_transactions_transfer_ref", "Transfer_Reference_Number"),
            ("Transfer_History", "ux_transfer_ref", "Transfer_Reference_Number"),
            ("Beneficiary", "ux_beneficiary_customer_account", "Customer_ID, Beneficiary_Account_Number"),
            ("Branch", "ux_branch_name", "Branch_Name"), ("Branch", "ux_branch_ifsc", "IFSC_Code"),
            ("Loan", "ux_loan_ref", "Loan_Reference_Number"), ("Fixed_Deposit", "ux_fd_ref", "FD_Reference_Number"),
            ("Scheduled_Transaction", "ix_scheduled_status_date", "Status, Scheduled_Date"),
            ("Scheduled_Transaction", "ix_scheduled_customer", "Customer_ID"),
        ]
        for table, index, cols in indexes:
            cursor.execute(f"SHOW INDEX FROM `{table}` WHERE Key_name=%s", (index,))
            existing_index = cursor.fetchall()
            # A transfer has a debit and credit posting, so its shared transfer
            # reference must be indexed but must never be unique.
            if table == "Transactions" and index == "ix_transactions_transfer_ref" and existing_index:
                if not existing_index[0][1]:  # MySQL SHOW INDEX: Non_unique is column 1
                    cursor.execute(f"DROP INDEX `{index}` ON `{table}`")
                    existing_index = []
            if not existing_index:
                try:
                    keyword = "" if index.startswith("ix_") else "UNIQUE "
                    cursor.execute(f"CREATE {keyword}INDEX `{index}` ON `{table}` ({cols})")
                except mysql.connector.Error:
                    pass  # Existing legacy duplicates are left intact for manual clean-up.
        connection.commit()
    except mysql.connector.Error as err:
        connection.rollback()
        print("Schema Initialization Error:", err)
    finally:
        cursor.close()
