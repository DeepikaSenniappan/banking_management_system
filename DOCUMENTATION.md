# Banking Management System — Project Documentation

## 1. Overview

This is a Python and MySQL console application for customer, account, transaction, beneficiary, transfer, reporting and audit operations. Run the application with `python main.py`. The database migration in `database.py` creates missing tables, columns and indexes without deleting existing data.

## 2. Database Schema

| Table | Purpose | Key fields |
| --- | --- | --- |
| `Customer` | Customer profile and account balance | `Customer_ID`, `Account_Number`, DOB, occupation, income, address, status, balances, timestamps |
| `Transactions` | Deposit, withdrawal, transfer, failure and reversal postings | reference number, account, type, amount, status, remarks, timestamp, balance after transaction |
| `Transfer_History` | One business-level record per fund transfer | transfer reference, sender, receiver, amount, remarks, timestamp |
| `Beneficiary` | Saved payees for a customer | customer, beneficiary account, bank, IFSC, favourite, status |
| `Branch` | Branch master data | branch ID, name, IFSC, address |
| `Audit_Log` | User activity trail | user, module, action, reference, remarks, date/time |
| `Account_Status_History` | Account status change history | account, previous/new status, remarks, timestamp |

The full, idempotent schema is defined in `database.py`. The baseline SQL file is `banking_management.sql`.

## 3. Table Relationships

```mermaid
erDiagram
    BRANCH ||--o{ CUSTOMER : serves
    CUSTOMER ||--o{ TRANSACTIONS : owns
    CUSTOMER ||--o{ BENEFICIARY : saves
    CUSTOMER ||--o{ ACCOUNT_STATUS_HISTORY : changes
    CUSTOMER ||--o{ TRANSFER_HISTORY : sends_or_receives
    CUSTOMER ||--o{ AUDIT_LOG : generates
```

`Transfer_History` stores a single transfer reference, while `Transactions` stores the debit and credit postings tied to that reference.

## 4. Application Workflow

1. Start the app using `python main.py`; a Login Activity audit record is created.
2. Add a customer with the required profile, contact, identity and account fields.
3. Update only required profile fields by leaving all other update prompts blank.
4. Deposit or withdraw money only from active, unfrozen accounts.
5. Select sender, receiver, amount, channel and remarks for a transfer; review the confirmation screen before approving it.
6. Use transaction history for status/reference searches and the latest 20 postings per customer.
7. View the dashboard, reports and audit log for operational monitoring.

## 5. Folder Structure

```text
BANKING MANAGEMENT SYSTEM/
├── main.py                    # Main application menu
├── database.py                # Connection and schema migration
├── customer.py                # Customer CRUD, profile and account status
├── banking.py                 # Deposit, withdrawal and freeze controls
├── transfer.py                # Confirmed fund transfers and receipt
├── transaction.py             # History, reference search and reversals
├── beneficiary.py             # Beneficiary CRUD and status controls
├── dashboard.py               # Banking dashboard metrics
├── reports.py                 # Console reports and report menu
├── sql_reports.sql            # Executable operational SQL report pack
├── audit.py                   # Audit logging and reference generation
├── validations.py             # Reusable input validations
├── transaction_rules.py       # Active-account and transfer-limit rules
├── exceptions.py              # Custom application exceptions
├── utils.py                   # Menu, table and formatting helpers
├── README.md                  # Quick-start guide
└── DOCUMENTATION.md           # This complete guide
```

## 6. Module Descriptions

| Module | Main capabilities |
| --- | --- |
| Customer | Complete profile, selected-field update, account timestamps, account status controls |
| Transactions | Unique references, automatic timestamps, remarks, Success/Failed/Reversed status, reference search, latest 20 transactions |
| Beneficiary | Add/edit, favourites, Active/Inactive filtering, duplicate prevention |
| Fund Transfer | Balance/receiver preview, confirmation, remarks, atomic balance update and receipt |
| Dashboard | Customer/account counts, today’s activity, available bank balance and recent transactions |
| Reports | Customer, branch, balance, transaction, deposit, withdrawal, transfer and account-opening reports |
| Audit | Login, customer, transaction, transfer, beneficiary and account-status activity logs |

## 7. SQL Queries Used

`sql_reports.sql` contains the requested SQL reports:

1. Customer-wise Transaction Summary
2. Branch-wise Customer Count
3. Top Customers by Balance
4. Customers with No Transactions
5. Daily Transaction Summary
6. Monthly Transaction Summary
7. Deposit Summary
8. Withdrawal Summary
9. Fund Transfer Summary
10. Recently Opened Accounts

The same reports are available in the app through `Reports → SQL Operational Reports`.

## 8. Validation Rules

| Area | Rule |
| --- | --- |
| Mandatory data | Required customer address, occupation, city, state and key beneficiary fields cannot be blank. |
| Contact data | Email must be valid; Indian mobile number must be 10 digits and start with 6–9. |
| Identity data | PAN must match `ABCDE1234F`; Aadhaar must contain 12 digits. |
| Customer records | Account number, PAN and Aadhaar are checked for duplicates. |
| Transactions | Amount must be positive; inactive, blocked and frozen accounts cannot transact. |
| Transfers | Sender and receiver must differ; the sender must have sufficient balance after minimum-balance rules. |
| Beneficiaries | A customer cannot add their own account or the same beneficiary account twice. |

## 9. Exception Handling Approach

Database work uses parameterized queries, `commit()` for success and `rollback()` for errors. Validation errors are shown as clear console messages. Custom exceptions in `exceptions.py` distinguish invalid accounts, insufficient balance, duplicate customers and processing failures. Failed deposit/withdrawal attempts for known accounts are written to `Transactions` with status `Failed`; balance changes occur only after successful validation.

## 10. Screenshots of Major Functionalities

The following captures use the project’s existing test data and show the console output users receive.

### Banking dashboard

![Banking dashboard output](docs/screenshots/dashboard.svg)

### Customer profile

![Customer profile output](docs/screenshots/customer-profile.svg)

### Transaction mini statement

![Transaction mini statement output](docs/screenshots/transaction-mini-statement.svg)

## 11. Running the Project

1. Create the MySQL database `banking_management_db`.
2. Install the dependency: `pip install mysql-connector-python`.
3. Confirm credentials in `database.py`.
4. Run `python main.py`.

Do not rely only on the baseline SQL file for upgrades. Starting the application runs the safe schema migration in `database.py`, which adds newly required fields to an existing database.
