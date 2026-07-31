from customer import customer_menu
from banking import banking_menu
from transfer import transfer_menu
from transaction import transaction_menu
from loan import loan_menu
from fixed_deposit import fixed_deposit_menu
from reports import reports_menu
from reports_phase3 import advanced_reports_menu
from dashboard import banking_dashboard
from beneficiary import beneficiary_menu
from branch import branch_menu
from employee import employee_menu
from statement import statement_menu
from profile import profile_menu
from scheduled_transaction import scheduled_transaction_menu
from utils import print_menu
from audit import log_audit_action


# ==========================================
# MAIN MENU
# ==========================================

def main():

    # The console application has no credential screen yet; record its session
    # start as a system login activity so the audit trail remains complete.
    log_audit_action("Authentication", "Login Activity", "System", "Banking application session started")

    while True:

        print_menu("BANKING MANAGEMENT SYSTEM", [
            (1, "Customer Management"), (2, "Banking Transactions"),
            (3, "Fund Transfer"), (4, "Transaction History"),
            (5, "Loan Management"), (6, "Fixed Deposit"), (7, "Reports"),
            (8, "Advanced Reports"), (9, "Dashboard"),
            (10, "Beneficiary Management"), (11, "Branch Management"),
            (12, "Employee Management"), (13, "Account Statement"),
            (14, "Customer Profile"), (15, "Scheduled Transactions"),
        ], back_label="Exit")

        choice = input("\nEnter Your Choice : ").strip()

        if choice == "1":
            customer_menu()

        elif choice == "2":
            banking_menu()

        elif choice == "3":
            transfer_menu()

        elif choice == "4":
            transaction_menu()

        elif choice == "5":
            loan_menu()

        elif choice == "6":
            fixed_deposit_menu()

        elif choice == "7":
            reports_menu()

        elif choice == "8":
            advanced_reports_menu()

        elif choice == "9":
            banking_dashboard()

        elif choice == "10":
            beneficiary_menu()
        elif choice == "11":
            branch_menu()
        elif choice == "12":
            employee_menu()
        elif choice == "13":
            statement_menu()
        elif choice == "14":
            profile_menu()
        elif choice == "15":
            scheduled_transaction_menu()
        elif choice == "16":
            print("\nThank you for using Banking Management System.")
            break

        else:
            print("\nInvalid Choice. Please try again.")


if __name__ == "__main__":
    main()
