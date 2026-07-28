from database import get_connection


# ==========================================
# INTEREST CALCULATION
# ==========================================

def calculate_interest():

    try:

        conn = get_connection()

        if conn is None:
            return

        cursor = conn.cursor()

        account_number = input("Enter Account Number : ").strip()

        cursor.execute("""
            SELECT Customer_Name, Balance
            FROM Customer
            WHERE Account_Number=%s
        """, (account_number,))

        customer = cursor.fetchone()

        if customer is None:
            print("Customer Not Found.")
            return

        customer_name = customer[0]
        balance = float(customer[1])

        rate = float(input("Enter Interest Rate (%) : "))
        years = float(input("Enter Time (Years) : "))

        interest = (balance * rate * years) / 100
        maturity_amount = balance + interest

        print("\n========== INTEREST CALCULATION ==========")
        print(f"Customer Name    : {customer_name}")
        print(f"Account Number   : {account_number}")
        print(f"Current Balance  : ₹{balance:.2f}")
        print(f"Interest Rate    : {rate}%")
        print(f"Time             : {years} Year(s)")
        print(f"Interest Amount  : ₹{interest:.2f}")
        print(f"Maturity Amount  : ₹{maturity_amount:.2f}")

    except ValueError:
        print("Please enter valid numeric values.")

    except Exception as e:
        print("Error :", e)

    finally:

        try:
            cursor.close()
            conn.close()
        except:
            pass