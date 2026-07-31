-- Operational SQL reports (MySQL)

-- Top 5 customers by successful transaction count
SELECT c.Customer_ID, c.Customer_Name, c.Account_Number, COUNT(t.Transaction_ID) AS transaction_count
FROM Customer c JOIN Transactions t ON t.Account_Number = c.Account_Number
WHERE t.Transaction_Status = 'Success' AND COALESCE(t.Reversed, 0) = 0
GROUP BY c.Customer_ID, c.Customer_Name, c.Account_Number
ORDER BY transaction_count DESC, c.Customer_ID LIMIT 5;

-- Top 5 customers by account balance
SELECT Customer_ID, Customer_Name, Account_Number, Balance FROM Customer
ORDER BY Balance DESC, Customer_ID LIMIT 5;

-- Customers with no transactions
SELECT c.Customer_ID, c.Customer_Name, c.Account_Number FROM Customer c
WHERE NOT EXISTS (SELECT 1 FROM Transactions t WHERE t.Account_Number = c.Account_Number)
ORDER BY c.Customer_Name;

-- Daily deposit report
SELECT DATE(Transaction_DateTime) AS transaction_date, COUNT(*) AS deposit_count, SUM(Amount) AS total_deposits
FROM Transactions WHERE Transaction_Type = 'Deposit' AND Transaction_Status = 'Success' AND COALESCE(Reversed,0) = 0
GROUP BY DATE(Transaction_DateTime) ORDER BY transaction_date DESC;

-- Daily withdrawal report
SELECT DATE(Transaction_DateTime) AS transaction_date, COUNT(*) AS withdrawal_count, SUM(Amount) AS total_withdrawals
FROM Transactions WHERE Transaction_Type = 'Withdrawal' AND Transaction_Status = 'Success' AND COALESCE(Reversed,0) = 0
GROUP BY DATE(Transaction_DateTime) ORDER BY transaction_date DESC;

-- Fund transfer summary (one row per transfer, rather than both posting rows)
SELECT DATE(Transfer_DateTime) AS transfer_date, COUNT(*) AS transfer_count, SUM(Transfer_Amount) AS total_transferred
FROM Transfer_History GROUP BY DATE(Transfer_DateTime) ORDER BY transfer_date DESC;

-- Account-wise transaction summary
SELECT c.Account_Number, c.Customer_Name, COUNT(t.Transaction_ID) AS transaction_count,
       COALESCE(SUM(CASE WHEN t.Transaction_Type='Deposit' THEN t.Amount ELSE 0 END),0) AS deposits,
       COALESCE(SUM(CASE WHEN t.Transaction_Type='Withdrawal' THEN t.Amount ELSE 0 END),0) AS withdrawals,
       COALESCE(SUM(CASE WHEN t.Transaction_Type='Transfer' THEN t.Amount ELSE 0 END),0) AS transfers
FROM Customer c LEFT JOIN Transactions t ON t.Account_Number=c.Account_Number
  AND t.Transaction_Status='Success' AND COALESCE(t.Reversed,0)=0
GROUP BY c.Customer_ID, c.Account_Number, c.Customer_Name ORDER BY c.Account_Number;

-- Customer-wise transaction summary
SELECT c.Customer_ID, c.Customer_Name, c.Account_Number,
       COALESCE(SUM(CASE WHEN t.Transaction_Type='Deposit' THEN t.Amount ELSE 0 END),0) AS total_deposits,
       COALESCE(SUM(CASE WHEN t.Transaction_Type='Withdrawal' THEN t.Amount ELSE 0 END),0) AS total_withdrawals,
       COALESCE(SUM(CASE WHEN t.Transaction_Type='Transfer' THEN t.Amount ELSE 0 END),0) AS total_fund_transfers,
       COUNT(t.Transaction_ID) AS transaction_count, MAX(t.Transaction_DateTime) AS last_transaction_date
FROM Customer c LEFT JOIN Transactions t ON t.Account_Number=c.Account_Number
  AND t.Transaction_Status='Success' AND COALESCE(t.Reversed,0)=0
GROUP BY c.Customer_ID, c.Customer_Name, c.Account_Number
ORDER BY c.Customer_ID;

-- Account-wise balance report
SELECT Customer_ID, Customer_Name, Account_Number, Account_Type, Account_Status,
       Balance, Available_Balance, Last_Transaction_Date
FROM Customer ORDER BY Account_Number;

-- Customers with the highest balances
SELECT Customer_ID, Customer_Name, Account_Number, Available_Balance
FROM Customer ORDER BY Available_Balance DESC, Customer_ID LIMIT 10;

-- Daily deposit summary
SELECT DATE(Transaction_DateTime) AS transaction_date, COUNT(*) AS deposit_count,
       COALESCE(SUM(Amount),0) AS total_deposits
FROM Transactions WHERE Transaction_Type='Deposit' AND Transaction_Status='Success'
  AND COALESCE(Reversed,0)=0
GROUP BY DATE(Transaction_DateTime) ORDER BY transaction_date DESC;

-- Daily withdrawal summary
SELECT DATE(Transaction_DateTime) AS transaction_date, COUNT(*) AS withdrawal_count,
       COALESCE(SUM(Amount),0) AS total_withdrawals
FROM Transactions WHERE Transaction_Type='Withdrawal' AND Transaction_Status='Success'
  AND COALESCE(Reversed,0)=0
GROUP BY DATE(Transaction_DateTime) ORDER BY transaction_date DESC;

-- Total transactions by account
SELECT c.Account_Number, c.Customer_Name, COUNT(t.Transaction_ID) AS total_transactions
FROM Customer c LEFT JOIN Transactions t ON t.Account_Number=c.Account_Number
GROUP BY c.Account_Number, c.Customer_Name ORDER BY total_transactions DESC, c.Account_Number;

-- Branch-wise customer count
SELECT b.Branch_ID, b.Branch_Name, COUNT(c.Customer_ID) AS customer_count
FROM Branch b LEFT JOIN Customer c ON c.Branch_ID=b.Branch_ID
GROUP BY b.Branch_ID, b.Branch_Name ORDER BY customer_count DESC, b.Branch_Name;

-- Monthly transaction summary
SELECT DATE_FORMAT(Transaction_DateTime, '%Y-%m') AS transaction_month,
       COUNT(*) AS transaction_count, COALESCE(SUM(Amount),0) AS transaction_amount
FROM Transactions
WHERE Transaction_Status='Success' AND COALESCE(Reversed,0)=0
GROUP BY DATE_FORMAT(Transaction_DateTime, '%Y-%m') ORDER BY transaction_month DESC;

-- Recently opened accounts
SELECT Customer_ID, Customer_Name, Account_Number, Account_Type, Account_Status, Account_Opening_Date
FROM Customer ORDER BY Account_Opening_Date DESC LIMIT 20;

-- Pending scheduled transactions
SELECT Schedule_ID, Customer_ID, Account_Number, Transaction_Type, Beneficiary_Account, Amount, Scheduled_Date, Remarks
FROM Scheduled_Transaction WHERE Status='Pending' ORDER BY Scheduled_Date, Schedule_ID;

-- Executed scheduled transactions
SELECT Schedule_ID, Customer_ID, Account_Number, Transaction_Type, Amount, Scheduled_Date, Executed_Date, Remarks
FROM Scheduled_Transaction WHERE Status='Executed' ORDER BY Executed_Date DESC, Schedule_ID DESC;

-- Cancelled scheduled transactions
SELECT Schedule_ID, Customer_ID, Account_Number, Transaction_Type, Amount, Scheduled_Date, Cancellation_Date, Remarks
FROM Scheduled_Transaction WHERE Status='Cancelled' ORDER BY Cancellation_Date DESC, Schedule_ID DESC;

-- Customer-wise scheduled transactions
SELECT c.Customer_ID, c.Customer_Name, s.Schedule_ID, s.Transaction_Type, s.Amount, s.Scheduled_Date, s.Status
FROM Customer c JOIN Scheduled_Transaction s ON s.Customer_ID=c.Customer_ID
ORDER BY c.Customer_ID, s.Scheduled_Date DESC;

-- Today's scheduled transactions
SELECT Schedule_ID, Customer_ID, Account_Number, Transaction_Type, Amount, Status, Remarks
FROM Scheduled_Transaction WHERE Scheduled_Date=CURDATE() ORDER BY Schedule_ID;

-- Monthly scheduled transaction summary
SELECT DATE_FORMAT(Scheduled_Date, '%Y-%m') AS scheduled_month, Status,
       COUNT(*) AS transaction_count, COALESCE(SUM(Amount),0) AS total_amount
FROM Scheduled_Transaction
GROUP BY DATE_FORMAT(Scheduled_Date, '%Y-%m'), Status
ORDER BY scheduled_month DESC, Status;
