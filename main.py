from storage import load_data, save_data
from auth import register_user, login_user
from store import (
    CATEGORIES,
    browse_catalog,
    manage_cart,
    play_spin_wheel,
    checkout,
    view_order_history,
)
from models import Product, Coupon
from datetime import datetime


def admin_panel(products, coupons):
    while True:
        print("\n=== ADMIN DASHBOARD ===")
        print("1. Add New Product")
        print("2. Update Product Stock")
        print("3. Generate New Coupon Code")
        print("4. View All Coupons")
        print("5. Exit Admin Mode")
        choice = input("Select option: ").strip()

        try:
            if choice == "1":
                pid = input("Enter New Product ID (e.g., P109): ").strip().upper()
                if pid in products:
                    raise ValueError("Product ID already exists.")
                name = input("Product Name: ").strip()
                print(f"Categories: {', '.join(CATEGORIES)}")
                category = input("Category: ").strip().title()
                if category not in CATEGORIES:
                    raise ValueError(f"Category must be one of {CATEGORIES}")
                price = float(input("Price (₹): ").strip())
                stock = int(input("Initial Stock: ").strip())
                if price <= 0 or stock < 0:
                    raise ValueError("Price must be positive and stock non-negative.")

                products[pid] = Product(pid, name, category, price, stock)
                print(f"Product '{name}' added successfully!")

            elif choice == "2":
                pid = input("Enter Product ID: ").strip().upper()
                if pid not in products:
                    raise KeyError("Product not found.")
                added_stock = int(input("Enter stock quantity to add: ").strip())
                products[pid].stock += added_stock
                print(f"Updated stock for {products[pid].name}: {products[pid].stock}")

            elif choice == "3":
                code = input("New Coupon Code (e.g., FESTIVE25): ").strip().upper()
                if code in coupons:
                    raise ValueError("Coupon code already exists.")
                disc = float(input("Discount Percentage (1-90): ").strip())
                expiry = input("Expiry Date (YYYY-MM-DD): ").strip()
                # Validate date format
                datetime.strptime(expiry, "%Y-%m-%d")
                limit = int(input("Max Usage Limit: ").strip())
                min_val = float(input("Minimum Cart Value (₹): ").strip())

                coupons[code] = Coupon(code, disc, expiry, limit, min_val)
                print(f"Coupon '{code}' created successfully!")

            elif choice == "4":
                print("\n--- ACTIVE & PAST COUPONS ---")
                for c in coupons.values():
                    print(
                        f"{c.code:<12} | {c.discount_percent}% OFF | Min: ₹{c.min_cart_value} | "
                        f"Used: {c.times_used}/{c.usage_limit} | Exp: {c.expiry_date}"
                    )

            elif choice == "5":
                break
            else:
                print("Invalid choice.")
        except (ValueError, KeyError) as e:
            print(f"[Admin Error] {e}")


def customer_session(user, products, users, coupons, orders):
    while True:
        print(f"\n=== PYSHOP STOREFRONT (User: {user.username} | Referral Code: {user.referral_code}) ===")
        print("1. Browse Products by Category")
        print("2. Manage Shopping Cart")
        print("3. Earn Coupons (Spin & Win Mini-Game)")
        print("4. Proceed to Checkout")
        print("5. Order History & Re-order")
        if user.is_admin:
            print("6. [ADMIN MODE] Manage Products & Coupons")
        print("0. Logout")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            browse_catalog(products)
        elif choice == "2":
            manage_cart(user, products)
            save_data(products, users, coupons, orders)
        elif choice == "3":
            play_spin_wheel(user)
            save_data(products, users, coupons, orders)
        elif choice == "4":
            checkout(user, products, coupons, orders)
            save_data(products, users, coupons, orders)
        elif choice == "5":
            view_order_history(user, products, orders)
            save_data(products, users, coupons, orders)
        elif choice == "6" and user.is_admin:
            admin_panel(products, coupons)
            save_data(products, users, coupons, orders)
        elif choice == "0":
            save_data(products, users, coupons, orders)
            print("Logged out safely.")
            break
        else:
            print("Invalid option. Please try again.")


def main():
    products, users, coupons, orders = load_data()

    while True:
        print("\n==========================================")
        print("   WELCOME TO PYSHOP E-COMMERCE PLATFORM  ")
        print("==========================================")
        print("1. Login")
        print("2. Create New Account")
        print("3. Exit")
        print("------------------------------------------")
        print("Demo Logins -> Admin: admin / admin123 | User: student / pass123")

        choice = input("Select an option (1-3): ").strip()

        if choice == "1":
            user = login_user(users)
            if user:
                customer_session(user, products, users, coupons, orders)
        elif choice == "2":
            user = register_user(users)
            if user:
                save_data(products, users, coupons, orders)
                customer_session(user, products, users, coupons, orders)
        elif choice == "3":
            save_data(products, users, coupons, orders)
            print("Thank you for visiting PyShop. Goodbye!")
            break
        else:
            print("Invalid choice. Enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
