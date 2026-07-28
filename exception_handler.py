import traceback


# ==========================================
# HANDLE DATABASE ERRORS
# ==========================================

def handle_database_error(error, conn=None):

    print("\nDatabase Error :", error)

    if conn:
        try:
            conn.rollback()
        except:
            pass


# ==========================================
# HANDLE VALIDATION ERRORS
# ==========================================

def handle_validation_error(error):

    print("\nValidation Error :", error)


# ==========================================
# HANDLE KEYBOARD INTERRUPT
# ==========================================

def handle_keyboard_interrupt():

    print("\nOperation Cancelled By User.")


# ==========================================
# HANDLE UNKNOWN ERRORS
# ==========================================

def handle_unknown_error(error):

    print("\nUnexpected Error :", error)

    # Uncomment this during debugging
    # traceback.print_exc()