# Banking Management System

## Overview

A console-based Banking Management System developed using **Python** and
**MySQL**. The project is organized into multiple phases and
demonstrates CRUD operations, validations, reporting, dashboard
analytics, and banking workflows.

## Tech Stack

-   Python 3
-   MySQL
-   mysql-connector-python
-   VS Code

## Features

### Customer Management

-   Add Customer
-   Update Customer
-   Delete Customer
-   View Customer
-   Search Customer
-   Dedicated account controls to activate, deactivate, or block an account
-   Current account status displayed in customer details and profile summaries
-   KYC, PAN, Aadhaar, occupation, income and nominee details
-   Customer profile summary and search by PAN/Aadhaar

### Account, Branch and Employee Management

-   Account opening/last transaction dates, minimum and available balance
-   Freeze/unfreeze controls with account-status lifecycle history
-   Branch CRUD, IFSC validation, customer assignment and branch-wise customer views
-   Employee CRUD/search with branch assignment

### Beneficiaries and Transactions

-   Beneficiary nickname, favourites and activate/deactivate state
-   Duplicate and self-beneficiary prevention
-   Transaction channel, remarks, reference status, date-range and reference search
-   Mini statement for the latest 10 transactions, including post-transaction available balance
-   Customer transaction summary: deposits, withdrawals, outgoing transfers, balance, last transaction, and transaction count
-   Search customers by customer ID, account number, mobile number, or transaction reference number
-   Failed transaction history and reversal records

### Banking

-   Deposit
-   Withdraw
-   Balance Enquiry
-   Fund Transfer with sender/receiver account preview, confirmation, remarks, and updated balances
-   Transaction History
-   Last 10 Transactions

### Loan Module

-   Apply Loan
-   Loan Approval Status
-   Loan Statistics
-   Loan Reference Number
-   Remarks
-   Approval Date
-   Category, processing fee, EMI dates, outstanding amount, EMI payments and closure history

### Fixed Deposit

-   Create FD
-   View FD
-   FD Reference Number
-   Maturity Amount
-   FD Statistics
-   Nominee, interest payout type, auto-renewal, early closure and penalty fields

### Reports

-   Customer Report
-   Branch Report
-   Transaction Report
-   Loan Report
-   Fixed Deposit Report
-   Top Customers
-   Active Loans
-   High Value Transactions
-   Low Balance Accounts
-   Monthly Account Opening
-   Debit Card Report
-   Cheque Book Report
-   Nominee Report
-   Audit Log Report
-   Branch Customer Summary
-   Monthly Transaction Summary
-   SQL report pack (`sql_reports.sql`) for customer transaction summaries, account balances, highest balances, daily deposits/withdrawals, and transaction counts by account

### Dashboard

-   Total Customers
-   Active / Inactive / Blocked Accounts
-   Total Balance
-   Today's Transactions
-   Total Loans
-   Approved Loans
-   Total Fixed Deposits
-   Total FD Amount
-   Last 10 Transactions

### Validations

-   Amount
-   Balance
-   Account Status
-   Mobile
-   Email
-   PAN
-   Aadhaar
-   IFSC
-   Interest Rate
-   Loan Amount
-   Fixed Deposit Amount
-   Duplicate account-number prevention
-   Invalid account and transaction amount checks
-   Inactive, blocked, and frozen account transaction prevention

### Audit

-   Generate Reference Numbers
-   Audit Logging
-   View Audit Logs

### Exception Handling

-   Database connection failures
-   Invalid account numbers and transaction amounts
-   Duplicate customer/account records
-   Deposit, withdrawal, and fund-transfer processing errors

## Project Structure

    database.py
    main.py
    customer.py
    banking.py
    transfer.py
    transaction.py
    loan.py
    fixed_deposit.py
    reports.py
    reports_phase3.py
    dashboard.py
    audit.py
    validations.py

## Database Tables

-   Customer
-   Branch
-   Transactions
-   Loan
-   Fixed_Deposit
-   Debit_Card
-   Cheque_Book
-   Nominee
-   Audit_Log
-   Beneficiary, Employee, Account_Status_History, Loan_History, FD_Renewal_History

## Data model and workflow

`Branch 1—N Customer`, `Customer 1—N Transactions/Loans/Fixed Deposits/Beneficiaries`,
and `Loan 1—N Loan_History`. Account status changes are recorded in
`Account_Status_History`; operational actions are recorded in `Audit_Log`.

The application uses parameterized MySQL queries. PAN, Aadhaar, account number,
branch name/IFSC and transaction reference are unique where legacy data permits;
mobile, email and IFSC formats are validated. Withdrawals cannot breach the minimum
balance, and inactive, blocked, or frozen accounts cannot transact. New transaction
records store `Balance_After_Transaction`, allowing mini statements to show the
available balance immediately after each transaction. Loan approval requires verified KYC.

## Folder Structure

Core modules: `customer.py`, `banking.py`, `transaction.py`, `beneficiary.py`,
`loan.py`, `fixed_deposit.py`, `branch.py`, `employee.py`, `dashboard.py`,
`reports.py`. `database.py` owns idempotent schema migrations, while `audit.py`
and `validations.py` provide shared utilities. Run the queries in `sql_reports.sql`
directly in MySQL to generate the advanced operational reports.

## Installation

1.  Clone the repository.

2.  Install dependencies:

    ``` bash
    pip install mysql-connector-python
    ```

3.  Create the MySQL database.

4.  Execute the SQL scripts.

5.  Update database credentials in `database.py`.

6.  Run:

    ``` bash
    python main.py
    ```

## Future Enhancements

-   User Authentication
-   ATM Module
-   Internet Banking
-   Backup & Restore

## Author

Deepika Senniappan
