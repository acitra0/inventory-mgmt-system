import sqlite3

categories = ['electronics', 'clothing', 'home', 'food', 'other']

def display_choices(): 
    print(
        "===== INVENTORY MANAGER =====",
        "",
        "1. Add Product",
        "2. View All Products",
        "3. Search Products",
        "4. Update Stock",
        "5. Delete Product",
        "6. Inventory Summary",
        "7. Exit",
        sep="\n",
        end="\n\n"
    )

def get_choice():
    try:
        choice = int(input("Enter your choice: "))
        print("")
    except ValueError:
        print("Invalid input.")
        return
    
    if not 1 <= choice <= 7:
        print("Invalid choice.")
        return
    
    return choice

def get_connection(db_name):
    try: 
        return sqlite3.connect(db_name)
    except Exception as e:
        print(f"Error: {e}")
        raise

# Step 2 - Create a Table in the Database
def create_table(conn):
    query = """
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT CHECK(category IN ('electronics', 'clothing', 'home', 'food', 'other')) NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price INTEGER NOT NULL
    )    
    """
    try:
        with conn:
            conn.execute(query)
    except Exception as e:
        print(e)

def add_product(conn):
    query = "INSERT INTO products (name, category, quantity, unit_price) VALUES (?, ?, ?, ?)"

    name = input("Enter product name: ").strip().lower()

    category = input("Enter category(electronics, clothing, home, food, other): ").strip().lower()
    # Verifies that user enters one of the five categories
    if category not in categories:
        print("Not a valid category.")
        return

    try: 
        quantity = int(input("Enter quantity: "))
        unit_price = round(float(input("Enter a price: ")), 2) * 100
    except ValueError:
        print("Invalid input.")
        return

    if quantity < 0 or unit_price < 0:
        print("Quantity and unit prices cannot be negative.")
        return

    try:
        with conn:
            conn.execute(query,(name, category, quantity, unit_price))
        print(f"Product: {name} has been successfully added to your database!")
    except Exception as e:
        print(e)

def view_products(conn):
    query = "SELECT * FROM products"

    try:
        with conn:
            rows = conn.execute(query).fetchall()
        
    except Exception as e:
        print(e)
        return

    print(f"{'Product ID':<12}{'Name':<12}{'Category':<15}{'Quantity':<10}{'Unit Price':<5}")
    print("-" * 60)

    for product in rows:
        print(f"{product[0]:<12}{product[1]:<12}{product[2]:<15}{product[3]:<10}{product[4]:<5}")

def search_products(conn):
    print("Hello!")

def update_stock(conn):
    print("Hello!")

def delete_product(conn):
    print("Hello!")

def inventory_summary(conn):
    print("Hello!")

def handle_choice(choice):
    actions = {
        1: add_product,
        2: view_products,
        3: search_products,
        4: update_stock,
        5: delete_product,
        6: inventory_summary 
    }

    actions[choice](conn)

# Gets a connection with inventory.db, storing it in conn variable
conn = get_connection("inventory.db")

def main():
    create_table(conn)
    try:
        create_table(conn)
        while True:
            # Shows user the choices
            display_choices()

            # Gets a choice from the user and stores it into variable
            choice = get_choice()

            # Breaks out of loop if choice is 7 and starts loop again if choice is None
            if choice is None:
                continue
            elif choice == 7:
                break
            
            # Evalutes choice if it ranges from 1-6
            handle_choice(choice)
            
    except Exception as e:
        print(e)

    finally: 
        conn.close()
            
    print("Goodbye!")

if __name__ == "__main__":
    main()