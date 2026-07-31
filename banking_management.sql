CREATE TABLE IF NOT EXISTS Customer (
    Customer_ID BIGINT AUTO_INCREMENT PRIMARY KEY,
    Customer_Name VARCHAR(100) NOT NULL,
    Account_Number VARCHAR(30) NOT NULL UNIQUE,
    Account_Type VARCHAR(20) DEFAULT 'Savings',
    Mobile_Number VARCHAR(15) NOT NULL UNIQUE,
    Email VARCHAR(100) NOT NULL,
    Address VARCHAR(255) DEFAULT NULL,
    Date_Of_Birth DATE DEFAULT NULL,
    Occupation VARCHAR(100) DEFAULT NULL,
    Annual_Income DECIMAL(14,2) DEFAULT 0.00,
    City VARCHAR(100) DEFAULT NULL,
    State VARCHAR(100) DEFAULT NULL,
    PIN_Code VARCHAR(6) DEFAULT NULL,
    Balance DECIMAL(12,2) DEFAULT 0.00,
    Branch_ID INT DEFAULT NULL,
    Account_Status VARCHAR(20) DEFAULT 'Active',
    Last_Login_Date DATETIME DEFAULT NULL,
    Created_At DATETIME DEFAULT CURRENT_TIMESTAMP,
    Last_Updated_At DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Transactions (
    Transaction_ID BIGINT AUTO_INCREMENT PRIMARY KEY,
    Transaction_Reference_Number VARCHAR(50) NOT NULL UNIQUE,
    Account_Number VARCHAR(30) NOT NULL,
    Transaction_Type VARCHAR(30) NOT NULL,
    Amount DECIMAL(12,2) NOT NULL,
    Transaction_DateTime DATETIME DEFAULT CURRENT_TIMESTAMP,
    Balance_After_Transaction DECIMAL(12,2) DEFAULT NULL,
    Remarks VARCHAR(100) DEFAULT NULL,
    Transaction_Status VARCHAR(20) DEFAULT 'Success',
    Transaction_Channel VARCHAR(20) DEFAULT 'Branch',
    Transaction_Remarks VARCHAR(255) DEFAULT NULL,
    Transfer_Reference_Number VARCHAR(50) DEFAULT NULL,
    Reversed TINYINT(1) DEFAULT 0,
    Reversal_Reason VARCHAR(255) DEFAULT NULL,
    Reversal_Date DATETIME DEFAULT NULL,
    Reversed_Reference_Number VARCHAR(50) DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS Transfer_History (
    Transfer_ID BIGINT AUTO_INCREMENT PRIMARY KEY,
    Transfer_Reference_Number VARCHAR(50) NOT NULL UNIQUE,
    Sender_Account_Number VARCHAR(30) NOT NULL,
    Receiver_Account_Number VARCHAR(30) NOT NULL,
    Transfer_Amount DECIMAL(12,2) NOT NULL,
    Transfer_Remarks VARCHAR(100) DEFAULT NULL,
    Transfer_DateTime DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Audit_Log (
    Audit_ID BIGINT AUTO_INCREMENT PRIMARY KEY,
    User_Action VARCHAR(100) NOT NULL,
    Module_Name VARCHAR(100) NOT NULL,
    Record_ID VARCHAR(50) NOT NULL,
    Previous_Value TEXT DEFAULT NULL,
    Updated_Value TEXT DEFAULT NULL,
    Action_DateTime DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Scheduled_Transaction (
    Schedule_ID BIGINT AUTO_INCREMENT PRIMARY KEY,
    Customer_ID BIGINT NOT NULL,
    Account_Number VARCHAR(30) NOT NULL,
    Transaction_Type VARCHAR(20) NOT NULL,
    Beneficiary_Account VARCHAR(30) DEFAULT NULL,
    Amount DECIMAL(14,2) NOT NULL,
    Scheduled_Date DATE NOT NULL,
    Remarks VARCHAR(255) DEFAULT NULL,
    Status VARCHAR(20) DEFAULT 'Pending',
    Cancellation_Date DATETIME DEFAULT NULL,
    Executed_Date DATETIME DEFAULT NULL,
    Created_At DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX ix_scheduled_status_date (Status, Scheduled_Date),
    INDEX ix_scheduled_customer (Customer_ID)
);
