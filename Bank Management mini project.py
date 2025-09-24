import mysql.connector
from datetime import datetime

#1.Database Connection
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Abcd@1234",
        database="bank_system"
    )

#2.User Registration
def register_user(name,mobile_number,account_no, pin, account_type):
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name,mobile_no,account_no, pin, account_type)VALUES (%s, %s,%s, %s,%s)",(name,mobile_number,account_no, pin, account_type))
        
        conn.commit()
        cursor.execute("SELECT account_no FROM users WHERE name=%s AND pin=%s ORDER BY id DESC LIMIT 1", (name, pin))
        acc_no = cursor.fetchone()[0]
        print(f"Dear {name} your Registered SUCCESSFULLY.")
        print(f"Your Account Number is:{acc_no}")
    except Exception as e:
        print("Error:", e)
    finally:
        cursor.close()
        conn.close()


#3.User Login
def user_login(account_no, pin):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE account_no=%s AND pin=%s",
                   (account_no, pin))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user

#4.View Account Details
def view_account(account_no):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name, mobile_no, account_no,pin, account_type, amount FROM users WHERE account_no=%s", (account_no,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result

#5.Debit / Credit
def update_balance(account_no, amount, operation):
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT amount FROM users WHERE account_no=%s",
                   (account_no,))
    current_balance = cursor.fetchone()[0]
    
    if operation == 'debit':
        if amount > current_balance:
            print("Insufficient balance!")
        else:
            cursor.execute("UPDATE users SET amount = amount - %s WHERE account_no=%s", (amount, account_no))
            cursor.execute("INSERT INTO transactions (account_no, type, amount) VALUES (%s, 'debit', %s)", (account_no, amount))
            conn.commit()
            print(f"Debited ₹{amount:.2f}")
    else:
        cursor.execute("UPDATE users SET amount = amount + %s WHERE account_no=%s", (amount, account_no))
        cursor.execute("INSERT INTO transactions (account_no, type, amount) VALUES (%s, 'credit', %s)", (account_no, amount))
        conn.commit()
        print(f"Credited ₹{amount:.2f}")
    
    cursor.close()
    conn.close()

#6.Change PIN
def change_pin(account_no, old_pin, new_pin):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE account_no=%s AND pin=%s",(account_no, old_pin))
    if cursor.fetchone():
        cursor.execute("UPDATE users SET pin=%s WHERE account_no=%s",(new_pin, account_no))
        cursor.execute("INSERT INTO transactions (account_no, type, amount) VALUES (%s, 'pin_change', 0)", (account_no,))
        conn.commit()
        print("PIN changed successfully.")
    else:
        print("Incorrect old PIN.")
    cursor.close()
    conn.close()

#7.View Statement
def view_statement(account_no, start_date, end_date):
    conn = connect_db()
    cursor = conn.cursor()
    #cursor.execute("""SELECT * FROM transactions
     #           WHERE account_no=%s AND date BETWEEN %s AND %s""",
      #             (account_no, start_date,end_date))
    
    cursor.execute("""SELECT type, amount, date FROM transactions WHERE account_no=%s AND date BETWEEN %s AND %s""",(account_no, start_date,end_date))
    
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    return records

#8.View All Users (Admin)
def view_all_users():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name,mobile_no, account_no,pin, account_type, amount FROM users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return users

#9.View User by Account Number
def view_user_by_account(account_no):
    return view_account(account_no)

#10.View User Transactions
def view_user_transactions(account_no):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transactions WHERE account_no=%s", (account_no,))
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    return records

#11.Transactions of Specific Day
def view_transactions_by_day(date):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transactions WHERE DATE(date) = %s", (date,))
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    return records

#  User Menu 
def user_menu(account_no):
    while True:
        print(f"\n--- Welcome User {account_no} ---")
        print("1. View Account")
        print("2. Debit")
        print("3. Credit")
        print("4. Change PIN")
        print("5. View Statement")
        print("6. Logout")
        
        choice = input("Enter choice: ")
        if choice == '1':
            a = ['Name','Mobile Number','Account','Pin','Account Type','Balance']
    
            for i in zip(a,view_account(account_no)):
                print(f"{i[0]:^20} : {i[1]:^}")
                #print(f"{i[0]:^20} : {i[1]:^}")
        
        elif choice == '2':
            amount = float(input("Enter amount to debit: "))
            update_balance(account_no, amount, 'debit')
        
        elif choice == '3':
            amount = float(input("Enter amount to credit: "))
            update_balance(account_no, amount, 'credit')
        
        elif choice == '4':
            old_pin = input("Enter old PIN: ")
            new_pin = input("Enter new PIN: ")
            change_pin(account_no, old_pin, new_pin)
        
        elif choice == '5':

            from datetime import datetime

            def is_date(string, date_format="%Y-%m-%d"):
                try:
                    datetime.strptime(string, date_format).date()
                    return True
                except ValueError:
                    return False
            while True:
                start_date = input("Enter start date (YYYY-MM-DD): ")
                end_date = input("Enter end date (YYYY-MM-DD): ")
                if is_date(start_date) and is_date(end_date):
                    transactions = view_statement(account_no, start_date, end_date)
                    break
                else:
                    print("insufficient date")
            for t in transactions:
                print(t)
        
        elif choice == '6':
            print("Logged out.")
            break
        
        else:
            print("Invalid choice. Try again.")

#  Admin Menu 
def admin_menu():
    while True:
        print("\n--- Admin Panel ---")
        print("1. View All Users")
        print("2. View Account of Specific User")
        print("3. View Transactions of Specific User")
        print("4. View Transactions on Specific Day")
        print("5. Logout")
        
        choice = input("Enter choice: ")
        
        if choice == '1':
            users = view_all_users()
            for u in users:
                print(u)
        
        elif choice == '2':
            acc = input("Enter Account Number: ")
            print(view_user_by_account(acc))
        
        elif choice == '3':
            acc = input("Enter Account Number: ")
            txns = view_user_transactions(acc)
            for t in txns:
                print(t)
        
        elif choice == '4':
            day = input("Enter Date (YYYY-MM-DD): ")
            txns = view_transactions_by_day(day)
            for t in txns:
                print(t)
        
        elif choice == '5':
            print("Admin logged out.")
            break
        
        else:
            print("Invalid choice.")

#  Main Menu 
def main_menu():
    while True:
        print("\n--- WELCOME TO ABC Bank ---")
        print("1. User Login")
        print("2. Admin Login")
        print("3. Exit")
        
        choice = input("Enter choice: ")

        if choice == '1':
            while True:
                print("1. Register New User")
                print("2. User login")
                print("3.Exit")
                choic = input("Enter choice: ")
                if choic == '1':
                    while True:
                        name = input("Enter Name: ")
                        if name.isalpha():
                            name=name
                            break
                        else:
                            print("name is invallid.")
                            print("Reenter the name")
                    while True:
                        mob_no=str(int(input("Enter customer Phone number:")))
                        start_in='6789'
                        if len(mob_no)==10:
                            if mob_no[0] in start_in:
                                mobile_number=mob_no
                                break
                            else:
                                print("You are not eligible person")
                        else:
                            print("phone number invallide")
                    print(mobile_number)
                    import random
                    account_no=random.randint(10000000000,999999999999)
                    while True:
                        pin=str(int(input("Generate 4 digit PIN: ")))
                        if (len(pin))==4:
                            pin=pin
                            break
                        else:
                            print("insufficient pin")
                            
                    print('A.saving Account  B.checking Account')
                    a='Saving account'
                    b='Current account'
                    while True:
                        ac_t=input("Enter Account Type:")
                        if ac_t=='a' or ac_t=='A':
                            account_type=a
                            break
                        elif ac_t=='b' or ac_t=='B':
                            account_type=b
                            break
                        else:
                            print('choose the account type')
                    #balance=int(input("Credite some amount in your account:"))
                    
                    register_user(name,mobile_number,account_no, pin, account_type)

                elif choic == '2':
                    while True:
                        account_no = str(input("Enter Account Number: "))
                        if len(account_no)== 12:
                            account_no=account_no
                            break
                        else:
                            print("The length of the account number is invallide")
                    while True:
                        pin = str(input("Enter PIN: "))
                        if len(pin)== 4:
                            pin=pin
                            break
                        else:
                            print("The pin was invalid")
                    user = user_login(account_no, pin)
                    if user:
                        user_menu(account_no)
                    else:
                        print("Login Failed")
                elif choic=='3':
                    break
                else:
                    print("Coose the correct option")

        elif choice == '2':
            admin_id = input("Enter Admin ID: ")
            admin_password = input("Enter Admin Password: ")
            if admin_id == "balaji" and admin_password == "1234":
                admin_menu()
            else:
                print("Invalid Admin Credentials")

        
        elif choice == '3':
            print("Thank you for using the ABC Bank System.")
            break
        else:
            print("Invalid choice. Try again.")

#  Start Program 
if __name__ == "__main__":
    main_menu()

