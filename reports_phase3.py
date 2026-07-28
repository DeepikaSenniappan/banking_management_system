from reports import (
    customer_report,
    branch_report,
    transaction_report,
    loan_report,
    fixed_deposit_report,
    top_customers_report,
    active_loans_report,
    top_transaction_customers_report,
    customers_without_transactions_report,
    transactions_today_report,
    high_value_transaction_report,
    low_balance_accounts_report,
    monthly_account_opening_report,
    debit_card_report,
    cheque_book_report,
    nominee_report,
    account_status_report,
    audit_log_report,
    loan_statistics_report,
    fixed_deposit_statistics_report,
    branch_customer_summary_report,
    monthly_transaction_summary_report
)

# ==========================================
# ADVANCED REPORTS MENU
# ==========================================

def advanced_reports_menu():

    while True:

        print("\n")
        print("=" * 70)
        print("               ADVANCED REPORTS")
        print("=" * 70)

        print("1. Customer Report")
        print("2. Branch Report")
        print("3. Transaction Report")
        print("4. Loan Report")
        print("5. Fixed Deposit Report")
        print("6. Top 10 Customers")
        print("7. Active Loans Report")
        print("8. Top Transaction Customers")
        print("9. Customers Without Transactions")
        print("10. Today's Transactions")
        print("11. High Value Transactions")
        print("12. Low Balance Accounts")
        print("13. Monthly Account Opening Report")
        print("14. Debit Card Report")
        print("15. Cheque Book Report")
        print("16. Nominee Report")
        print("17. Account Status Report")
        print("18. Audit Log Report")
        print("19. Loan Statistics Report")
        print("20. Fixed Deposit Statistics Report")
        print("21. Branch Customer Summary Report")
        print("22. Monthly Transaction Summary Report")
        print("23. Back")

        choice = input("\nEnter Your Choice : ").strip()

        if choice == "1":
            customer_report()
        elif choice == "2":
            branch_report()
        elif choice == "3":
            transaction_report()
        elif choice == "4":
            loan_report()
        elif choice == "5":
            fixed_deposit_report()
        elif choice == "6":
            top_customers_report()
        elif choice == "7":
            active_loans_report()
        elif choice == "8":
            top_transaction_customers_report()
        elif choice == "9":
            customers_without_transactions_report()
        elif choice == "10":
            transactions_today_report()
        elif choice == "11":
            high_value_transaction_report()
        elif choice == "12":
            low_balance_accounts_report()
        elif choice == "13":
            monthly_account_opening_report()
        elif choice == "14":
            debit_card_report()
        elif choice == "15":
            cheque_book_report()
        elif choice == "16":
            nominee_report()
        elif choice == "17":
            account_status_report()
        elif choice == "18":
            audit_log_report()
        elif choice == "19":
            loan_statistics_report()
        elif choice == "20":
            fixed_deposit_statistics_report()
        elif choice == "21":
            branch_customer_summary_report()
        elif choice == "22":
            monthly_transaction_summary_report()
        elif choice == "23":
            break
        else:
            print("\nInvalid Choice. Please try again.")
