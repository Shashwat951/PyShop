from datetime import datetime


class Product:
    def __init__(self, product_id, name, category, price, stock):
        self.product_id = product_id
        self.name = name
        self.category = category
        self.price = float(price)
        self.stock = int(stock)

    def to_dict(self):
        return {
            "product_id": self.product_id,
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "stock": self.stock,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["product_id"],
            data["name"],
            data["category"],
            data["price"],
            data["stock"],
        )


class Coupon:
    def __init__(
        self,
        code,
        discount_percent,
        expiry_date,
        usage_limit,
        min_cart_value,
        times_used=0,
    ):
        self.code = code.upper()
        self.discount_percent = float(discount_percent)
        self.expiry_date = expiry_date  # Format: "YYYY-MM-DD"
        self.usage_limit = int(usage_limit)
        self.min_cart_value = float(min_cart_value)
        self.times_used = int(times_used)

    def validate(self, cart_total):
        """Validates expiry, usage limit, and minimum cart value."""
        exp_dt = datetime.strptime(self.expiry_date, "%Y-%m-%d")
        if datetime.now() > exp_dt:
            return False, f"Coupon '{self.code}' expired on {self.expiry_date}."
        if self.times_used >= self.usage_limit:
            return False, f"Coupon '{self.code}' has reached its maximum usage limit."
        if cart_total < self.min_cart_value:
            return (
                False,
                f"Minimum cart value of ₹{self.min_cart_value:.2f} required for '{self.code}'.",
            )
        return True, "Coupon applied successfully!"

    def to_dict(self):
        return {
            "code": self.code,
            "discount_percent": self.discount_percent,
            "expiry_date": self.expiry_date,
            "usage_limit": self.usage_limit,
            "min_cart_value": self.min_cart_value,
            "times_used": self.times_used,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["code"],
            data["discount_percent"],
            data["expiry_date"],
            data["usage_limit"],
            data["min_cart_value"],
            data.get("times_used", 0),
        )


class Cart:
    def __init__(self, items=None):
        # Dictionary mapping product_id -> quantity
        self.items = items if items is not None else {}

    def add_item(self, product, quantity):
        current_qty = self.items.get(product.product_id, 0)
        if current_qty + quantity > product.stock:
            raise ValueError(
                f"Only {product.stock} units available in stock (You already have {current_qty} in cart)."
            )
        self.items[product.product_id] = current_qty + quantity

    def update_quantity(self, product, new_quantity):
        if new_quantity <= 0:
            self.remove_item(product.product_id)
        elif new_quantity > product.stock:
            raise ValueError(f"Cannot exceed available stock ({product.stock}).")
        else:
            self.items[product.product_id] = new_quantity

    def remove_item(self, product_id):
        if product_id in self.items:
            del self.items[product_id]
        else:
            raise KeyError("Item not found in your cart.")

    def clear(self):
        self.items.clear()


class Order:
    def __init__(
        self,
        order_id,
        username,
        items,
        subtotal,
        discount,
        final_total,
        address,
        payment_method,
        timestamp=None,
    ):
        self.order_id = order_id
        self.username = username
        self.items = items  # List of dicts: [{"product_id", "name", "qty", "price"}]
        self.subtotal = float(subtotal)
        self.discount = float(discount)
        self.final_total = float(final_total)
        self.address = address
        self.payment_method = payment_method
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        return {
            "order_id": self.order_id,
            "username": self.username,
            "items": self.items,
            "subtotal": self.subtotal,
            "discount": self.discount,
            "final_total": self.final_total,
            "address": self.address,
            "payment_method": self.payment_method,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["order_id"],
            data["username"],
            data["items"],
            data["subtotal"],
            data["discount"],
            data["final_total"],
            data["address"],
            data["payment_method"],
            data["timestamp"],
        )


class User:
    def __init__(
        self,
        username,
        password,
        referral_code,
        is_admin=False,
        cart=None,
        earned_coupons=None,
    ):
        self.username = username
        self.password = password
        self.referral_code = referral_code
        self.is_admin = is_admin
        self.cart = Cart(cart)
        self.earned_coupons = earned_coupons if earned_coupons is not None else []

    def to_dict(self):
        return {
            "username": self.username,
            "password": self.password,
            "referral_code": self.referral_code,
            "is_admin": self.is_admin,
            "cart": self.cart.items,
            "earned_coupons": self.earned_coupons,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["username"],
            data["password"],
            data["referral_code"],
            data.get("is_admin", False),
            data.get("cart", {}),
            data.get("earned_coupons", []),
        )
