import sqlite3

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
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT CHECK(category IN ('electronics', 'clothing', 'home', 'food', 'other)) NOT NULL,
        quantity INTEGER NOT NULL
        unit_price INTEGER NOT NULL
    )    
    """
    try:
        with conn:
            conn.execute(query)
    except Exception as e:
        print(e)

def handle_choice(choice):
    actions = {
        1: add_product,
        2: view_products,
        3: search_products,
        4: update_stock,
        5: delete_product,
        6: inventory_summary
    }

    actions[choice]()


def main():
    # Gets a connection with inventory.db, storing it in conn variable
    conn = get_connection("inventory.db")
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
        print()




    finally: 
        conn.close()
            
    print("Goodbye!")

if __name__ == "__main__":
    main()