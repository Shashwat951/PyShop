import random
import string
from models import User


def generate_referral_code(username):
    suffix = "".join(random.choices(string.digits, k=3))
    return f"REF{username[:4].upper()}{suffix}"


def register_user(users):
    print("\n--- CREATE NEW ACCOUNT ---")
    username = input("Choose a username: ").strip().lower()
    if not username or username in users:
        print("Error: Username is empty or already taken.")
        return None

    password = input("Choose a password (min 4 chars): ").strip()
    if len(password) < 4:
        print("Error: Password must be at least 4 characters.")
        return None

    ref_input = input("Have a friend's referral code? (Press Enter to skip): ").strip().upper()
    earned_coupons = ["WELCOME10"]

    if ref_input:
        referrer = next((u for u in users.values() if u.referral_code == ref_input), None)
        if referrer:
            earned_coupons.append("REFERRAL20")
            if "REFERRAL20" not in referrer.earned_coupons:
                referrer.earned_coupons.append("REFERRAL20")
            print(f"Referral valid! Both you and {referrer.username} unlocked coupon 'REFERRAL20' (20% OFF)!")
        else:
            print("Invalid referral code entered. Continuing without referral bonus.")

    new_ref_code = generate_referral_code(username)
    new_user = User(username, password, new_ref_code, is_admin=False, earned_coupons=earned_coupons)
    users[username] = new_user
    print(f"Account created! Your personal referral code is: {new_ref_code}")
    return new_user


def login_user(users):
    print("\n--- USER LOGIN ---")
    username = input("Username: ").strip().lower()
    password = input("Password: ").strip()

    user = users.get(username)
    if user and user.password == password:
        print(f"\nWelcome back, {user.username}!")
        return user
    print("Invalid username or password.")
    return None
