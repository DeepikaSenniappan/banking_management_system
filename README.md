# Banking Management System

> For the complete database schema, relationships, workflows, module details,
> validation rules, exception approach and console captures, see
> [DOCUMENTATION.md](DOCUMENTATION.md).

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

### Scheduled Transactions

-   Schedule future or same-day deposits, withdrawals and fund transfers
-   View all schedules; search by Schedule ID; filter by status or scheduled date
-   Update the amount, date and remarks of pending schedules
-   Cancel pending schedules with a recorded cancellation date
-   Process today's pending schedules to update balances, transaction history and execution status
-   Prevent past dates, non-positive amounts, invalid customers/accounts, missing fund-transfer beneficiaries, and editing executed schedules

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
-   Scheduled-transaction totals, status counts and today's scheduled count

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
-   Scheduled date must not be in the past; scheduled amounts must be greater than zero
-   Scheduled fund transfers require an existing beneficiary account

### Audit

-   Generate Reference Numbers
-   Audit Logging
-   View Audit Logs

### Exception Handling

-   Database connection failures
-   Invalid account numbers and transaction amounts
-   Duplicate customer/account records
-   Deposit, withdrawal, and fund-transfer processing errors
-   Invalid scheduled customer, account, date, amount and duplicate schedule-data errors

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
    scheduled_transaction.py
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
-   Scheduled_Transaction

## Data model and workflow

`Branch 1—N Customer`, `Customer 1—N Transactions/Loans/Fixed Deposits/Beneficiaries`,
and `Loan 1—N Loan_History`. Account status changes are recorded in
`Account_Status_History`; operational actions are recorded in `Audit_Log`.

Each customer can own multiple scheduled transactions. For a scheduled fund
transfer, `Beneficiary_Account` identifies the destination account.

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

### Scheduled Transaction Processing

Schedules are created with `Pending` status and can be edited or cancelled only
while pending. Select **Scheduled Transactions -> Process today's scheduled
transactions** to process records due today. A successful item updates the account
balance, writes transaction history (and transfer history for fund transfers), and
is marked `Executed`. A failed item remains `Pending` so it can be corrected and
retried. Cancellation stores `Cancellation_Date` and changes the status to
`Cancelled`.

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

## Module 1–10 Enhancement Notes

Customer profiles include DOB, occupation, annual income, city, state, PIN code,
account-opening time, and automatic last-update time. Profile updates accept blank
values to retain fields, making selected-field changes safe and simple.

Transactions retain a unique reference, status, remarks, timestamp, and saved balance
after posting. Reference search is available, and the mini statement shows the latest
20 postings per customer. Transfers preview the sender balance and receiver details,
require confirmation, save remarks, update both balances atomically, and print a
receipt after commit.

Beneficiaries support editing, favourite marking, active/inactive status filtering, and
duplicate account-number prevention. The dashboard reports total customers; active,
inactive and blocked accounts; today's deposits, withdrawals and transfers; total
transactions; total available balance; and recent postings.

### Database Schema and Relationships

`Customer` contains account and complete profile data. `Transactions` stores every
financial posting. `Transfer_History` groups transfer debit/credit postings by transfer
reference. `Beneficiary` belongs to a customer. `Audit_Log` stores the user, module,
action, date/time, reference and remarks. Main relationships are `Branch 1:N Customer`,
`Customer 1:N Transactions`, and `Customer 1:N Beneficiary`.

### Application Workflow

1. Create a validated customer profile.
2. Update only fields that need changing, leaving other prompts blank.
3. Process deposits, withdrawals, and transfers only for active, unfrozen accounts.
4. Review dashboard, transaction history, audit trail, and reports.

### SQL Reports, Validation, and Exceptions

`sql_reports.sql` provides customer-wise transaction summaries, branch-wise customer
counts, top balances, customers without transactions, daily/monthly summaries,
deposit/withdrawal/fund-transfer summaries, and recently opened accounts. Validation
in `validations.py` covers mandatory input, email/mobile/PAN/PIN formats, duplicate
account/PAN/beneficiary checks, and balances. Database operations use parameterized
queries with commit/rollback blocks and user-friendly validation and processing errors.

### Screenshots

As this is a console application, capture the customer profile, transfer confirmation
and receipt, dashboard, and transaction history after entering sample data for the
project submission.

## Author

Deepika Senniappan
