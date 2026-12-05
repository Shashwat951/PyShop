import random
import uuid
from models import Order

CATEGORIES = ["Electronics", "Clothing", "Books", "Groceries"]


def browse_catalog(products):
    print("\n--- PRODUCT CATALOG ---")
    print("Filter by Category:")
    for idx, cat in enumerate(CATEGORIES, 1):
        print(f"  {idx}. {cat}")
    print("  5. All Categories")

    choice = input("Select category (1-5): ").strip()
    selected_cat = None
    if choice in ["1", "2", "3", "4"]:
        selected_cat = CATEGORIES[int(choice) - 1]

    print(f"\n{'ID':<6} | {'Product Name':<38} | {'Category':<12} | {'Price':<10} | {'Stock'}")
    print("-" * 82)
    found = False
    for p in products.values():
        if selected_cat is None or p.category == selected_cat:
            print(f"{p.product_id:<6} | {p.name:<38} | {p.category:<12} | ₹{p.price:<9.2f} | {p.stock}")
            found = True
    if not found:
        print("No products available in this category.")


def manage_cart(user, products):
    while True:
        print("\n--- YOUR SHOPPING CART ---")
        if not user.cart.items:
            print("Your cart is currently empty.")
        else:
            total = 0.0
            print(f"{'ID':<6} | {'Item':<35} | {'Qty':<5} | {'Unit Price':<11} | {'Subtotal'}")
            print("-" * 78)
            for pid, qty in user.cart.items.items():
                prod = products.get(pid)
                if prod:
                    sub = prod.price * qty
                    total += sub
                    print(f"{pid:<6} | {prod.name:<35} | {qty:<5} | ₹{prod.price:<10.2f} | ₹{sub:.2f}")
            print("-" * 78)
            print(f"Cart Subtotal: ₹{total:.2f}")

        print("\n1. Add Item to Cart")
        print("2. Update Item Quantity")
        print("3. Remove Item from Cart")
        print("4. Back to Main Menu")
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                pid = input("Enter Product ID to add (e.g., P101): ").strip().upper()
                if pid not in products:
                    raise KeyError("Invalid Product ID.")
                qty = int(input("Enter quantity: ").strip())
                if qty <= 0:
                    raise ValueError("Quantity must be greater than zero.")
                user.cart.add_item(products[pid], qty)
                print(f"Added {qty} x {products[pid].name} to cart.")

            elif choice == "2":
                pid = input("Enter Product ID to update: ").strip().upper()
                if pid not in user.cart.items:
                    raise KeyError("Product is not in your cart.")
                qty = int(input("Enter new quantity (0 to remove): ").strip())
                user.cart.update_quantity(products[pid], qty)
                print("Cart updated.")

            elif choice == "3":
                pid = input("Enter Product ID to remove: ").strip().upper()
                user.cart.remove_item(pid)
                print("Item removed from cart.")

            elif choice == "4":
                break
            else:
                print("Invalid option.")
        except (ValueError, KeyError) as e:
            print(f"[Error] {e}")


def play_spin_wheel(user):
    """Mini-game allowing users to earn coupon codes."""
    print("\n--- SPIN & WIN COUPON GAME ---")
    print("Guess a lucky number between 1 and 5 to win a 15% discount coupon (LUCKY15)!")
    try:
        guess = int(input("Your guess (1-5): ").strip())
        if guess < 1 or guess > 5:
            raise ValueError("Number must be between 1 and 5.")
        winning_num = random.randint(1, 5)
        print(f"The wheel landed on: {winning_num}")
        if guess == winning_num:
            if "LUCKY15" not in user.earned_coupons:
                user.earned_coupons.append("LUCKY15")
            print("Congratulations! You won coupon code 'LUCKY15' (15% OFF)!")
        else:
            print("Better luck next time! Share your referral code to earn 'REFERRAL20'.")
    except ValueError as e:
        print(f"[Error] {e}")


def checkout(user, products, coupons, orders):
    if not user.cart.items:
        print("\nYour cart is empty. Add items before checking out.")
        return

    subtotal = 0.0
    order_items = []

    # Verify stock before proceeding
    for pid, qty in user.cart.items.items():
        prod = products.get(pid)
        if not prod or prod.stock < qty:
            print(f"[Error] Insufficient stock for {prod.name if prod else pid}. Please update cart.")
            return
        subtotal += prod.price * qty
        order_items.append({
            "product_id": pid,
            "name": prod.name,
            "qty": qty,
            "price": prod.price,
        })

    print("\n--- CHECKOUT ---")
    print(f"Your Earned/Available Coupons: {', '.join(user.earned_coupons) if user.earned_coupons else 'None'}")
    discount = 0.0
    applied_coupon = None

    coupon_code = input("Enter coupon code to apply (or press Enter to skip): ").strip().upper()
    if coupon_code:
        coupon = coupons.get(coupon_code)
        if not coupon:
            print("Invalid coupon code. Proceeding without discount.")
        else:
            is_valid, msg = coupon.validate(subtotal)
            if is_valid:
                discount = round((subtotal * coupon.discount_percent) / 100, 2)
                applied_coupon = coupon
                print(f"{msg} You saved ₹{discount:.2f}!")
            else:
                print(f"Coupon Rejected: {msg}")

    final_total = round(subtotal - discount, 2)
    address = input("Enter delivery address: ").strip()
    if not address:
        print("Delivery address cannot be empty. Checkout cancelled.")
        return

    print("\nSelect Payment Method:")
    print("1. UPI (GPay / PhonePe / Paytm)")
    print("2. Credit / Debit Card")
    print("3. Cash on Delivery (COD)")
    pay_choice = input("Choice (1-3): ").strip()
    payment_map = {"1": "UPI", "2": "Credit/Debit Card", "3": "Cash on Delivery"}
    payment_method = payment_map.get(pay_choice, "UPI")

    print("\n================ ORDER SUMMARY ================")
    for item in order_items:
        print(f"- {item['name']} (x{item['qty']}): ₹{item['price'] * item['qty']:.2f}")
    print(f"Subtotal       : ₹{subtotal:.2f}")
    print(f"Discount       : -₹{discount:.2f}")
    print(f"Final Payable  : ₹{final_total:.2f}")
    print(f"Delivery Addr  : {address}")
    print(f"Payment Mode   : {payment_method}")
    print("===============================================")

    confirm = input("Confirm and pay? (y/n): ").strip().lower()
    if confirm != "y":
        print("Order cancelled.")
        return

    # Deduct inventory & increment coupon usage
    for item in order_items:
        products[item["product_id"]].stock -= item["qty"]
    if applied_coupon:
        applied_coupon.times_used += 1

    order_id = f"ORD-{uuid.uuid4().hex[:6].upper()}"
    new_order = Order(
        order_id,
        user.username,
        order_items,
        subtotal,
        discount,
        final_total,
        address,
        payment_method,
    )
    orders.append(new_order)
    user.cart.clear()
    print(f"\nPayment Successful! Order ID: {order_id} has been placed.")


def view_order_history(user, products, orders):
    user_orders = [o for o in orders if o.username == user.username]
    print("\n--- YOUR ORDER HISTORY ---")
    if not user_orders:
        print("No previous orders found.")
        return

    for idx, o in enumerate(user_orders, 1):
        print(f"\n[{idx}] Order ID: {o.order_id} | Date: {o.timestamp} | Total: ₹{o.final_total:.2f}")
        print(f"    Address: {o.address} | Payment: {o.payment_method}")
        for item in o.items:
            print(f"      * {item['name']} x{item['qty']} (₹{item['price']:.2f} each)")

    reorder_choice = input("\nEnter order number to RE-ORDER items into cart (or press Enter to go back): ").strip()
    if reorder_choice.isdigit():
        idx = int(reorder_choice) - 1
        if 0 <= idx < len(user_orders):
            selected_order = user_orders[idx]
            for item in selected_order.items:
                pid = item["product_id"]
                if pid in products and products[pid].stock >= item["qty"]:
                    try:
                        user.cart.add_item(products[pid], item["qty"])
                        print(f"Added {item['name']} (x{item['qty']}) to cart.")
                    except ValueError as e:
                        print(f"Could not add {item['name']}: {e}")
                else:
                    print(f"Skipping {item['name']} (Out of stock or discontinued).")
        else:
            print("Invalid order selection.")
