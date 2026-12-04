
# Import Python's built-in SQLite library to create and manage the database.
import sqlite3

# Decimal provides accurate decimal arithmetic for monetary values.
# ROUND_HALF_UP controls rounding to two decimal places.
# InvalidOperation is used to catch invalid Decimal conversions.
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation


# List of valid categories that products can belong to.
categories = ['electronics', 'clothing', 'home', 'food', 'other']


# ============================================================
# DISPLAY MAIN MENU
# ============================================================

def display_choices():
    # Display all available inventory management operations.
    # sep="\n" prints each argument on a separate line.
    # end="\n\n" adds two newlines after the menu.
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


# ============================================================
# GET AND VALIDATE USER MENU CHOICE
# ============================================================

def get_choice():
    # Ask the user to enter a menu option.
    # Convert the input into an integer.
    try:
        choice = int(input("Enter your choice: "))
        print("")

    # Handle inputs that cannot be converted into integers.
    except ValueError:
        print("Invalid input.")
        return

    # Only allow menu options from 1 through 7.
    if not 1 <= choice <= 7:
        print("Invalid choice.")
        return

    # Return the validated menu choice to the calling function.
    return choice


# ============================================================
# CONNECT TO SQLITE DATABASE
# ============================================================

def get_connection(db_name):
    try:
        # Connect to the specified SQLite database.
        # SQLite creates the database file if it does not exist.
        conn = sqlite3.connect(db_name)

        # Create a cursor for executing SQL statements.
        # The cursor is also used to retrieve query results.
        cursor = conn.cursor()

        # Return both objects so other functions can use them.
        return conn, cursor

    # Display database connection errors and raise them again.
    except Exception as e:
        print(f"Error: {e}")
        raise


# ============================================================
# CREATE PRODUCTS TABLE
# ============================================================

# Step 2 - Create a Table in the Database
def create_table(conn, cursor):

    # SQL statement to create the products table if it does not exist.
    #
    # id: Unique integer identifier generated automatically.
    # name: Product name; cannot be NULL.
    # category: Must belong to one of the five valid categories.
    # quantity: Number of available units.
    # unit_price: Product price stored as an integer number of cents.
    #
    # NOT NULL prevents missing database values.
    # CHECK restricts the category to the allowed values.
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
        # Execute the SQL statement inside a transaction.
        # The connection context manager commits on success
        # or rolls back if an exception occurs.
        with conn:
            cursor.execute(query)

        print("Products table initialized successfully!")

    # Handle SQLite errors that occur during table creation.
    except sqlite3.Error as e:
        print(f"Failed to create products table: {e}")
        raise


# ============================================================
# ADD A NEW PRODUCT
# ============================================================

def add_product(conn, cursor):

    # Parameterized INSERT statement used to save a new product.
    # Question marks are placeholders for the user's values.
    # SQLite automatically generates the product ID.
    query = "INSERT INTO products (name, category, quantity, unit_price) VALUES (?, ?, ?, ?)"

    # Request the product name and normalize its formatting.
    name = input("Enter product name: ").strip().lower()

    # Reject empty product names.
    if name == "":
        print("Product name cannot be empty.")
        return

    # Request the product category and normalize its formatting.
    category = input("Enter category(electronics, clothing, home, food, other): ").strip().lower()

    # Verifies that user enters one of the five categories
    if category not in categories:
        print("Not a valid category.")
        return

    try:
        # Convert the entered quantity into an integer.
        quantity = int(input("Enter quantity: "))

        # Convert the entered price into a Decimal.
        # Round to two decimal places using ROUND_HALF_UP.
        # Multiply by 100 and convert to an integer so the database
        # stores prices in cents instead of floating-point dollars.
        unit_price = int(
            (Decimal(input("Enter a price: ")).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)) * 100
        )

    # Catch invalid integer conversions.
    except ValueError:
        print("Invalid input.")
        return

    # Catch invalid Decimal operations.
    except InvalidOperation:
        print("Invalid input.")
        return

    # Products cannot have a negative quantity or price.
    # A quantity or price of zero is allowed.
    if quantity < 0 or unit_price < 0:
        print("Quantity and unit prices cannot be negative.")
        return

    try:
        # Insert the validated product into the database.
        # Values are passed separately from the SQL statement.
        # This avoids constructing SQL using raw user input.
        with conn:
            cursor.execute(query,(name, category, quantity, unit_price))

        print(f"Product: {name} has been successfully added to your database!")

    # Display an error if the database insert fails.
    except Exception as e:
        print(e)


# ============================================================
# DISPLAY DATABASE QUERY RESULTS
# ============================================================

def display_results(results):

    # Print column headers with fixed-width formatting.
    # Alignment values keep the output organized in columns.
    print(f"{'Product ID':<12}{'Name':<12}{'Category':<15}{'Quantity':<10}{'Unit Price':<5}")
    print("-" * 60)

    # Each product is a tuple returned by SQLite.
    #
    # product[0] = Product ID
    # product[1] = Product name
    # product[2] = Category
    # product[3] = Quantity
    # product[4] = Unit price in cents
    for product in results:

        # Divide the stored price by 100 to display dollars.
        # :.2f formats the result to two decimal places.
        print(f"{product[0]:<12}{product[1]:<12}{product[2]:<15}{product[3]:<10}{product[4]/100:<5.2f}")


# ============================================================
# VIEW ALL PRODUCTS
# ============================================================

def view_products(conn, cursor):

    # Retrieve every column from every product record.
    query = "SELECT * FROM products"

    try:
        # Execute the SELECT query.
        # fetchall() returns a list of tuples containing the records.
        with conn:
            results = cursor.execute(query).fetchall()

    # Handle errors when retrieving products.
    except Exception as e:
        print(e)
        return

    # An empty result list means no products were found.
    if not results:
        print("No products found.")
        return

    # Use the shared formatting function to display products.
    display_results(results)


# ============================================================
# SEARCH PRODUCTS BY NAME
# ============================================================

def search_products(conn, cursor):

    # Ask the user for a search term.
    # Remove surrounding whitespace and convert to lowercase.
    word = input("Search for product: ").strip().lower()

    # Prevent empty searches.
    if word == "":
        print("Search cannot be empty.")
        return

    # LIKE allows partial text matching in SQL.
    # The question mark represents the search pattern.
    query = "SELECT * FROM products WHERE name LIKE ?"

    try:
        # Add % before and after the search term.
        # % matches zero or more characters in SQL LIKE expressions.
        #
        # Example: searching for "lap" creates "%lap%",
        # which can match a product named "laptop".
        #
        # The value is passed as a parameter rather than being
        # inserted directly into the SQL statement.
        with conn:
            results = cursor.execute(query, (f"%{word}%",)).fetchall()

    # Handle errors during the search query.
    except Exception as e:
        print(e)
        return

    # Notify the user if no matching products were returned.
    if not results:
        print("No matches.")
        return

    # Display all products matching the search term.
    display_results(results)


# ============================================================
# CHECK WHETHER A PRODUCT ID EXISTS
# ============================================================

def id_exists(conn, cursor, product_id:int):

    # SELECT 1 checks whether a matching record exists.
    # It avoids retrieving all product columns unnecessarily.
    query = "SELECT 1 FROM products WHERE id = ?"

    try:
        with conn:
            # Execute the query using the supplied product ID.
            cursor.execute(query, (product_id,))

            # fetchone() returns one matching tuple or None.
            # The expression returns True if the product exists.
            return cursor.fetchone() is not None

    # Display database errors.
    # If an exception occurs, the function implicitly returns None.
    except Exception as e:
        print(e)
        return


# ============================================================
# UPDATE PRODUCT STOCK QUANTITY
# ============================================================

def update_stock(conn, cursor):
    try:
        # Ask the user for the product ID to update.
        product_id = int(input("Enter a product ID: "))

        # Check whether the product exists before updating it.
        if id_exists(conn, cursor, product_id):
            pass
        else:
            print(f"Product ID {product_id} does not exist.")
            return

        # Request the new quantity for the selected product.
        new_quantity = int(input("Enter updated quantity: "))

    # Handle non-integer product IDs or quantities.
    except ValueError:
        print("Invalid input.")
        return

    # Stock quantities cannot be negative.
    # A quantity of zero indicates that no units are in stock.
    if new_quantity < 0:
        print("Quantity cannot be negative.")
        return

    # Update the quantity of the product with the matching ID.
    query = "UPDATE products SET quantity = ? WHERE id = ?"

    try:
        # Pass the new quantity and product ID as SQL parameters.
        # Commit the change when the transaction succeeds.
        with conn:
            cursor.execute(query, (new_quantity, product_id))

        print("Stock updated successfully!")

    # Handle database errors during the update.
    except Exception as e:
        print(e)
        return


# ============================================================
# DELETE A PRODUCT
# ============================================================

def delete_product(conn, cursor):
    try:
        # Ask for the ID of the product to delete.
        product_id = int(input("Enter a product ID: "))

        # Check that the product exists before continuing.
        if id_exists(conn, cursor, product_id):
            pass
        else:
            print(f"Product ID {product_id} does not exist.")
            return

    # Handle invalid product IDs.
    except ValueError:
        print("Invalid input.")
        return

    # Retrieve the product so the user can review it before deletion.
    display_query = "SELECT * FROM products WHERE id = ?"

    try:
        with conn:
            results = cursor.execute(display_query, (product_id,)).fetchall()

    # Handle database errors during product retrieval.
    except Exception as e:
        print(e)
        return

    # Display the product that is about to be deleted.
    display_results(results)

    # Ask the user to confirm the deletion.
    # Normalize the answer for case-insensitive comparison.
    confirm = input("Are you sure you want to delete this?(Yes/No): ").strip().lower()

    # Continue only if the user explicitly enters "yes".
    if confirm == "yes":
        pass

    # Cancel the operation if the user enters "no".
    elif confirm == "no":
        return

    # Reject any other confirmation response.
    else:
        print("That is not a valid option.")
        return

    # SQL statement to delete the product with the matching ID.
    query = "DELETE FROM products WHERE id = ?"

    try:
        # Execute the deletion inside a transaction.
        with conn:
            cursor.execute(query, (product_id,))

        print(f"Product ID {product_id} has been successfully deleted.")

    # Handle database errors during deletion.
    except Exception as e:
        print(e)
        return


# ============================================================
# GENERATE INVENTORY SUMMARY
# ============================================================

def inventory_summary(conn, cursor):

    # SQL aggregate query used to calculate inventory statistics.
    #
    # COUNT(*) counts the number of product records.
    # SUM(quantity) calculates the total units in stock.
    # SUM(quantity * unit_price) calculates total value in cents.
    # COALESCE(..., 0) replaces NULL aggregate results with zero.
    #
    # COUNT(CASE WHEN quantity < 5 THEN 1 END) counts products
    # with fewer than five units, including out-of-stock items.
    query = """
    SELECT
        COUNT(*) as total_products,
        COALESCE(SUM(quantity), 0) AS total_units,
        COALESCE(SUM(quantity * unit_price), 0) AS total_inventory,
        COUNT(CASE WHEN quantity < 5 THEN 1 END) AS low_stock_count
    FROM products
    """

    try:
        # Execute the aggregate query.
        # fetchone() returns one tuple containing the four totals.
        #
        # Tuple unpacking assigns each result to a separate variable.
        with conn:
            total_products, total_units, total_inventory, low_stock_count = cursor.execute(query).fetchone()

    # Handle database errors during summary generation.
    except Exception as e:
        print(e)
        return

    # Display inventory totals.
    # Divide the total inventory value by 100 to convert cents to dollars.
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


# ============================================================
# ROUTE MENU CHOICES TO THE CORRECT FUNCTIONS
# ============================================================

def handle_choice(choice, conn, cursor):

    # Dictionary dispatch maps menu choices to function objects.
    # The functions are referenced without parentheses,
    # so they are not executed when this dictionary is created.
    actions = {
        1: add_product,
        2: view_products,
        3: search_products,
        4: update_stock,
        5: delete_product,
        6: inventory_summary
    }

    # Retrieve the function matching the selected option
    # and execute it using the database connection and cursor.
    actions[choice](conn, cursor)


# ============================================================
# MAIN APPLICATION FUNCTION
# ============================================================

def main():

    # Gets a connection with inventory.db, storing it in conn variable
    # Also retrieves a cursor for executing SQL statements.
    conn, cursor = get_connection("inventory.db")

    try:
        # Create the products table if it does not already exist.
        create_table(conn, cursor)

        # Keep the application running until the user chooses Exit.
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

    # Handle unexpected exceptions during the main application loop.
    except Exception as e:
        print(e)

    finally:
        # Always close the cursor and database connection,
        # whether the application exits normally or an error occurs.
        cursor.close()
        conn.close()

    # Display a message after the main application exits.
    print("Goodbye!")


# Run the application only when this script is executed directly.
# Importing this file into another Python script will not run main().
if __name__ == "__main__":
    main()
