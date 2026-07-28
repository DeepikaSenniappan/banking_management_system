# Sample Inputs

Use the entries in this order when the program prompts for them. Create the branch and customers first; the later samples depend on those records.

## 1. Branch Management

**Add Branch**

```
Branch name: Chennai Main
IFSC code: HDFC0001234
Branch address: 10 Anna Salai, Chennai
Manager name: Priya Kumar
Contact number: 9876543210
```

**Second branch**

```
Branch name: Coimbatore Central
IFSC code: ICIC0005678
Branch address: 25 RS Puram, Coimbatore
Manager name: Arjun Raj
Contact number: 9876543211
```

After adding branches, note the generated Branch IDs (normally `1` and `2`).

## 2. Customer Management

**Add Customer 1**

```
Customer Name: Deepika S
Account Number: 1234567890
Account Type: Savings
Mobile Number: 9876543212
Email: deepika@example.com
Address: Chennai, Tamil Nadu
Aadhaar Number: 123456789012
PAN Number: ABCDE1234F
Occupation: Software Engineer
Annual Income: 850000
Nominee Available: Yes
KYC Status: Verified
Opening Balance: 25000
```

**Add Customer 2**

```
Customer Name: Karthik Kumar
Account Number: 1234567891
Account Type: Current
Mobile Number: 9876543213
Email: karthik@example.com
Address: Coimbatore, Tamil Nadu
Aadhaar Number: 234567890123
PAN Number: PQRST5678L
Occupation: Business Owner
Annual Income: 1200000
Nominee Available: No
KYC Status: Pending
Opening Balance: 50000
```

**Update KYC**

```
Account Number: 1234567891
KYC Status: Verified
```

**Search Customer**

```
Choice: 5
PAN_Number: ABCDE1234F
```

or

```
Choice: 6
Aadhaar_Number: 123456789012
```

## 3. Account Management

**Assign customer to branch**

```
Customer account number: 1234567890
Branch ID: 1
```

**Deposit**

```
Account Number: 1234567890
Deposit amount: 5000
Channel: UPI
Remarks: Salary credit
```

**Withdrawal**

```
Account Number: 1234567890
Withdrawal amount: 1000
Channel: ATM
Remarks: Cash withdrawal
```

**Freeze / unfreeze**

```
Account Number: 1234567890
```

After freezing, deposit and withdrawal must be rejected. Use the same account number for unfreeze, then transact again.

## 4. Beneficiary Management

Use Customer ID `1` if Deepika was the first customer. Use the actual generated ID otherwise.

**Add Beneficiary**

```
Customer ID: 1
Beneficiary name: Karthik Kumar
Beneficiary account number: 1234567891
Bank name: ICICI Bank
IFSC code: ICIC0005678
Nickname: Karthik
Favourite: Yes
```

**Search Beneficiary**

```
Search name, nickname, or account: Karthik
```

**Activate / deactivate**

```
Beneficiary ID: 1
```

Do not enter the same account number as the customer's own account; it is intentionally rejected.

## 5. Transactions

**Reference search**

Copy the reference printed after a deposit/withdrawal, for example:

```
Reference number: DEP-20260723123000000000-AB12
```

**Date-range filter**

```
From YYYY-MM-DD: 2026-07-01
To YYYY-MM-DD: 2026-07-31
```

**Failed transaction reversal**

Enter a reference which has `Failed` status:

```
Failed transaction reference: TXN-20260723123500000000-CD34
```

## 6. Loan Management

**Apply Loan**

```
Customer ID: 1
Loan Type: Personal Loan
Loan Category: Personal
Loan Amount: 200000
Interest Rate (%): 10.5
Loan Tenure (Months): 24
Processing Fee: 1500
Loan Remarks: Home renovation
Confirm Loan Application: Y
```

The customer KYC must be `Verified` before selecting **Approve Loan**.

**Approve / reject**

```
Loan ID: 1
Approve Remarks: Documents verified
Confirm Approved Loan: Y
```

**EMI payment**

```
Loan ID: 1
EMI payment amount: 9230
```

**Close loan**

```
Loan ID: 1
```

Loan closure succeeds only after the outstanding amount is fully paid.

## 7. Fixed Deposit

**Create FD**

```
Customer ID: 1
Deposit Amount: 100000
Interest Rate: 7.25
FD Tenure (Months): 12
Nominee Name: S. Lakshmi
Interest Payout Type: Maturity
Auto Renewal: Yes
FD Remarks: Annual savings FD
Confirm Fixed Deposit: Y
```

**Close FD**

```
FD ID: 1
Confirm Close Fixed Deposit: Y
```

## 8. Employee Management

**Add Employee**

```
Employee name: Ramesh Kumar
Designation: Branch Operations Manager
Branch ID: 1
Email: ramesh.kumar@bank.com
Phone number: 9876543214
```

**Update Employee**

```
Employee ID: 1
Name: Ramesh Kumar
Designation: Senior Branch Manager
Branch: 1
Email: ramesh.kumar@bank.com
Phone: 9876543214
```

**Search Employee**

```
Employee ID, name, or email: Ramesh
```

## 9. Dashboard, Reports, and Audit

Dashboard and most reports do not need input. Create the sample customers, transactions, loan, FD, and branch assignment above first so that the results contain data.

For high-value reports, use a threshold such as:

```
Minimum amount: 10000
```

## Validation Test Inputs

These inputs should be rejected by validation:

```
Invalid PAN: ABC123
Invalid Aadhaar: 12345
Invalid mobile: 1234567890
Invalid IFSC: HDFC123
Negative amount: -500
```
