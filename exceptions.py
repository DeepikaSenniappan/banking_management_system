"""
exceptions.py
Custom Exceptions for Banking Management System - Phase 3
"""


class BankingError(Exception):
    """Base class for all banking exceptions."""
    pass


class DatabaseConnectionError(BankingError):
    pass


class CustomerNotFoundError(BankingError):
    pass


class AccountNotFoundError(BankingError):
    pass


class InvalidAmountError(BankingError):
    pass


class InsufficientBalanceError(BankingError):
    pass


class LoanProcessingError(BankingError):
    pass


class LoanNotFoundError(BankingError):
    pass


class LoanAlreadyProcessedError(BankingError):
    pass


class FixedDepositError(BankingError):
    pass


class FixedDepositNotFoundError(BankingError):
    pass


class DuplicateFixedDepositError(BankingError):
    pass


class InvalidTransactionError(BankingError):
    pass


class DuplicateCustomerError(BankingError):
    pass


class TransactionProcessingError(BankingError):
    pass


def raise_if_connection_failed(conn):
    if conn is None:
        raise DatabaseConnectionError(
            "Unable to connect to the database."
        )


def raise_if_customer_not_found(customer):
    if customer is None:
        raise CustomerNotFoundError(
            "Customer not found."
        )


def raise_if_account_not_found(account):
    if account is None:
        raise AccountNotFoundError(
            "Account not found."
        )


def raise_if_invalid_amount(amount):
    if amount <= 0:
        raise InvalidAmountError(
            "Amount must be greater than zero."
        )


def raise_if_insufficient_balance(balance, amount):
    if amount > balance:
        raise InsufficientBalanceError(
            "Insufficient balance."
        )


def raise_if_loan_not_found(loan):
    if loan is None:
        raise LoanNotFoundError(
            "Loan record not found."
        )


def raise_if_fd_not_found(fd):
    if fd is None:
        raise FixedDepositNotFoundError(
            "Fixed Deposit record not found."
        )


def print_exception(error):
    print("\n" + "=" * 50)
    print("ERROR")
    print("=" * 50)
    print(type(error).__name__)
    print(error)
    print("=" * 50)
