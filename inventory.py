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
    while True:
        display_choices()

        choice = get_choice()

        if choice is None:
            continue
        elif choice == 7:
            break
        
        handle_choice(choice)


            
    print("Goodbye!")

if __name__ == "__main__":
    main()