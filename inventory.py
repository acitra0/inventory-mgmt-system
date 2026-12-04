import sqlite3
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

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
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        return conn, cursor
    except Exception as e:
        print(f"Error: {e}")
        raise

# Step 2 - Create a Table in the Database
def create_table(conn, cursor):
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
            cursor.execute(query)
        
        print("Products table initialized successfully!")

    except sqlite3.Error as e:
        print(f"Failed to create products table: {e}")
        raise

def add_product(conn, cursor):
    query = "INSERT INTO products (name, category, quantity, unit_price) VALUES (?, ?, ?, ?)"

    name = input("Enter product name: ").strip().lower()
    if name == "":
        print("Product name cannot be empty.")
        return

    category = input("Enter category(electronics, clothing, home, food, other): ").strip().lower()
    # Verifies that user enters one of the five categories
    if category not in categories:
        print("Not a valid category.")
        return

    try: 
        quantity = int(input("Enter quantity: "))
        unit_price = int(
            (Decimal(input("Enter a price: ")).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)) * 100
        )
    except ValueError:
        print("Invalid input.")
        return
    except InvalidOperation:
        print("Invalid input.")
        return

    if quantity < 0 or unit_price < 0:
        print("Quantity and unit prices cannot be negative.")
        return

    try:
        with conn:
            cursor.execute(query,(name, category, quantity, unit_price))
        print(f"Product: {name} has been successfully added to your database!")
    except Exception as e:
        print(e)

def display_results(results):
    print(f"{'Product ID':<12}{'Name':<12}{'Category':<15}{'Quantity':<10}{'Unit Price':<5}")
    print("-" * 60)

    for product in results:
        print(f"{product[0]:<12}{product[1]:<12}{product[2]:<15}{product[3]:<10}{product[4]/100:<5.2f}")

def view_products(conn, cursor):
    query = "SELECT * FROM products"

    try:
        with conn:
            results = cursor.execute(query).fetchall()
        
    except Exception as e:
        print(e)
        return

    if not results:
        print("No products found.")
        return

    display_results(results)

def search_products(conn, cursor):
    word = input("Search for product: ").strip().lower()
    if word == "":
        print("Search cannot be empty.")
        return

    query = "SELECT * FROM products WHERE name LIKE ?"

    try:
        with conn:
            results = cursor.execute(query, (f"%{word}%",)).fetchall()
    except Exception as e:
        print(e)
        return
    
    if not results:
        print("No matches.")
        return

    display_results(results)

def id_exists(conn, cursor, product_id:int):
    query = "SELECT 1 FROM products WHERE id = ?"

    try:
        with conn:
            cursor.execute(query, (product_id,))
            return cursor.fetchone() is not None
    except Exception as e:
        print(e)
        return

def update_stock(conn, cursor):
    try:
        product_id = int(input("Enter a product ID: "))
        if id_exists(conn, cursor, product_id):
            pass
        else:
            print(f"Product ID {product_id} does not exist.")
            return
        new_quantity = int(input("Enter updated quantity: "))
    except ValueError:
        print("Invalid input.")
        return

    if new_quantity < 0:
        print("Quantity cannot be negative.")
        return

    query = "UPDATE products SET quantity = ? WHERE id = ?"
    
    try:
        with conn:
            cursor.execute(query, (new_quantity, product_id))
        print("Stock updated successfully!")
    except Exception as e:
        print(e)
        return

def delete_product(conn, cursor):
    try:
        product_id = int(input("Enter a product ID: "))
        if id_exists(conn, cursor, product_id):
            pass
        else:
            print(f"Product ID {product_id} does not exist.")
            return
    except ValueError:
        print("Invalid input.")
        return
    
    display_query = "SELECT * FROM products WHERE id = ?"

    try:
        with conn:
            results = cursor.execute(display_query, (product_id,)).fetchall()
    except Exception as e:
        print(e)
        return

    display_results(results)

    confirm = input("Are you sure you want to delete this?(Yes/No): ").strip().lower()
    if confirm == "yes":
        pass
    elif confirm == "no":
        return
    else:
        print("That is not a valid option.")
        return

    query = "DELETE FROM products WHERE id = ?"
    
    try:
        with conn:
            cursor.execute(query, (product_id,))
        print(f"Product ID {product_id} has been successfully deleted.")
    except Exception as e:
        print(e)
        return

def inventory_summary(conn, cursor):
    query = """
    SELECT
        COUNT(*) as total_products,
        COALESCE(SUM(quantity), 0) AS total_units,
        COALESCE(SUM(quantity * unit_price), 0) AS total_inventory,
        COUNT(CASE WHEN quantity < 5 THEN 1 END) AS low_stock_count
    FROM products
    """
    try:
        with conn:
            total_products, total_units, total_inventory, low_stock_count = cursor.execute(query).fetchone()
    except Exception as e:
        print(e)
        return

    print(
        "===== INVENTORY SUMMARY =====",
        "",
        f"Total Products: {total_products}",
        f"Total Units: {total_units}",
        f"Total Inventory: ${total_inventory/100:.2f}",
        "",
        f"Low Stock Products: {low_stock_count}",
        "",
        "=============================",
        sep="\n"
    )

def handle_choice(choice, conn, cursor):
    actions = {
        1: add_product,
        2: view_products,
        3: search_products,
        4: update_stock,
        5: delete_product,
        6: inventory_summary 
    }

    actions[choice](conn, cursor)

def main():
    # Gets a connection with inventory.db, storing it in conn variable
    conn, cursor = get_connection("inventory.db")
    try:
        create_table(conn, cursor)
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
            handle_choice(choice, conn, cursor)
            
    except Exception as e:
        print(e)

    finally: 
        cursor.close()
        conn.close()
            
    print("Goodbye!")

if __name__ == "__main__":
    main()