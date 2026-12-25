"""Online Shop: Admin و User، ذخیره اطلاعات در JSON"""
import json
import os
# فایل‌های JSON کنار همین کد خوانده می‌شوند، حتی اگر برنامه از پوشه دیگری اجرا شود
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_json(filename, default):
    try:
        with open(os.path.join(BASE_DIR, filename), "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return default


def save_json(filename, data):
    with open(os.path.join(BASE_DIR, filename), "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def input_int(message):
    """عدد صحیح می‌گیرد. اگر ورودی عدد نبود None برمی‌گرداند."""
    try:
        return int(input(message))
    except ValueError:
        print("Error: please enter a whole number.")
        return None


def show_menu(title, options):
    print("\n========================")
    print(title.center(24))
    print("========================")
    for option in options:
        print(option)
    print("========================")
    return input("Enter your choice: ").strip()


class Product:
    def __init__(self, id, name, price, quantity):
        self.id = id
        self.name = name
        self.price = price
        self.quantity = quantity

    def to_dict(self):
        return {"id": self.id, "name": self.name,
                "price": self.price, "quantity": self.quantity}


def load_products():
    return [Product(**item) for item in load_json("products.json", [])]


def save_products(products):
    save_json("products.json", [p.to_dict() for p in products])


def find_product(products, product_id):
    for product in products:
        if product.id == product_id:
            return product
    return None


def print_products(products):
    if not products:
        print("There are no products.")
        return
    print(f"\n{'ID':<6}{'Name':<15}{'Price':<13}{'Quantity'}")
    print("-" * 42)
    for p in products:
        quantity = p.quantity if p.quantity > 0 else "Out of Stock"
        print(f"{p.id:<6}{p.name:<15}{p.price:<13}{quantity}")


class Shop:
    def __init__(self, username):
        self.username = username
        # سبد هر کاربر جدا ذخیره می‌شود: {"شناسه محصول": تعداد}
        self.cart = load_json("carts.json", {}).get(username, {})

    def save_cart(self):
        carts = load_json("carts.json", {})
        carts[self.username] = self.cart
        save_json("carts.json", carts)

    def cart_items(self):
        """لیستی از (محصول، تعداد) برمی‌گرداند."""
        products = load_products()
        items = []
        for product_id, quantity in list(self.cart.items()):
            product = find_product(products, int(product_id))
            if product is None:  # مدیر این محصول را حذف کرده است
                del self.cart[product_id]
                self.save_cart()
            else:
                items.append((product, quantity))
        return items

    def show_products(self):
        print_products(load_products())

    def add_to_cart(self):
        product_id = input_int("Enter product ID: ")
        if product_id is None:
            return
        product = find_product(load_products(), product_id)
        if product is None:
            print("Error: product not found.")
            return
        quantity = input_int("Enter quantity: ")
        if quantity is None:
            return
        if quantity <= 0:
            print("Error: quantity must be greater than zero.")
            return
        key = str(product_id)  # کلیدهای JSON همیشه رشته هستند
        total_quantity = self.cart.get(key, 0) + quantity
        if total_quantity > product.quantity:
            print(f"Error: not enough stock. Available: {product.quantity}, "
                  f"already in cart: {self.cart.get(key, 0)}")
            return
        self.cart[key] = total_quantity
        self.save_cart()
        print("Product added to cart.")

    def show_cart(self):
        items = self.cart_items()
        if not items:
            print("Your cart is empty.")
            return
        print("\n========================")
        print("Shopping Cart".center(24))
        print("========================")
        print(f"{'Name':<12}{'Qty':<6}{'Total'}")
        print("-" * 24)
        total = 0
        for product, quantity in items:
            print(f"{product.name:<12}{quantity:<6}{product.price * quantity}")
            total += product.price * quantity
        print("-" * 24)
        print(f"Total: {total}")

    def remove_from_cart(self):
        product_id = input_int("Enter product ID: ")
        if product_id is None:
            return
        if str(product_id) not in self.cart:
            print("Error: this product is not in your cart.")
            return
        del self.cart[str(product_id)]
        self.save_cart()
        print("Product removed from cart.")

    def checkout(self):
        items = self.cart_items()
        if not items:
            print("Error: your cart is empty.")
            return
        total = sum(product.price * quantity for product, quantity in items)
        print("\n========================")
        print("Checkout".center(24))
        print("========================")
        print(f"Total Price: {total}")

        answer = input("Confirm purchase? (y/n): ").strip().lower()
        if answer != "y":
            print("Purchase cancelled.")
            return

        # بررسی دوباره موجودی قبل از کم کردن
        products = load_products()
        for item, quantity in items:
            product = find_product(products, item.id)
            if product is None or quantity > product.quantity:
                print(f"Error: not enough stock for {item.name}.")
                return

        bought = []
        for item, quantity in items:
            find_product(products, item.id).quantity -= quantity
            bought.append({"product_id": item.id, "name": item.name,
                           "quantity": quantity, "price": item.price})
        save_products(products)

        orders = load_json("orders.json", [])
        orders.append({"username": self.username, "products": bought, "total": total})
        save_json("orders.json", orders)

        self.cart = {}
        self.save_cart()
        print("Purchase completed successfully!")

    def purchase_history(self):
        orders = [o for o in load_json("orders.json", [])
                  if o["username"] == self.username]
        if not orders:
            print("You have no purchases yet.")
            return
        print("\n========================")
        print("My Purchase History")
        print("========================")
        for order in orders:
            for item in order["products"]:
                print(f"Product: {item['name']}")
                print(f"Quantity: {item['quantity']}")
                print(f"Total: {item['price'] * item['quantity']}")
                print("------------------------")

    def menu(self):
        actions = {"1": self.show_products, "2": self.add_to_cart,
                   "3": self.show_cart, "4": self.remove_from_cart,
                   "5": self.checkout, "6": self.purchase_history}
        while True:
            choice = show_menu("Shop Menu", [
                "1. Show Products", "2. Add to Cart", "3. Show Cart",
                "4. Remove from Cart", "5. Checkout", "6. Purchase History",
                "0. Logout"])
            if choice == "0":
                break
            elif choice in actions:
                actions[choice]()
            else:
                print("Error: invalid choice.")


class User:
    def signup(self):
        username = input("Enter username: ").strip()
        password = input("Enter password: ").strip()
        if not username or not password:
            print("Error: username and password cannot be empty.")
            return
        users = load_json("users.json", [])
        for user in users:
            if user["username"] == username:
                print("Error: this username already exists.")
                return
        users.append({"username": username, "password": password})
        save_json("users.json", users)
        print("Sign up successful!")

    def login(self):
        """در صورت موفقیت نام کاربری و در غیر این صورت None برمی‌گرداند."""
        username = input("Enter username: ").strip()
        password = input("Enter password: ").strip()
        for user in load_json("users.json", []):
            if user["username"] == username and user["password"] == password:
                print(f"Welcome, {username}!")
                return username
        print("Error: wrong username or password.")
        return None

    def menu(self):
        while True:
            choice = show_menu("User Menu", ["1. Login", "2. Sign Up", "0. Back"])
            if choice == "1":
                username = self.login()
                if username:
                    Shop(username).menu()
            elif choice == "2":
                self.signup()
            elif choice == "0":
                break
            else:
                print("Error: invalid choice.")


class Admin:
    def login(self):
        username = input("Enter admin username: ").strip()
        password = input("Enter admin password: ").strip()
        admin = load_json("admin.json", None)
        if admin is None:
            print("Error: admin.json was not found.")
            return False
        if username == admin["username"] and password == admin["password"]:
            return True
        print("Error: wrong username or password.")
        return False

    def show_products(self):
        print_products(load_products())

    def new_id(self, products):
        # شناسه محصولات فروخته‌شده هم دوباره استفاده نمی‌شود
        ids = [p.id for p in products]
        for order in load_json("orders.json", []):
            ids += [item["product_id"] for item in order["products"]]
        return max(ids, default=0) + 1

    def add_product(self):
        name = input("Enter product name: ").strip()
        if not name:
            print("Error: name cannot be empty.")
            return
        price = input_int("Enter product price: ")
        if price is None:
            return
        if price <= 0:
            print("Error: price must be greater than zero.")
            return
        quantity = input_int("Enter product quantity: ")
        if quantity is None:
            return
        if quantity < 0:
            print("Error: quantity cannot be negative.")
            return
        products = load_products()
        products.append(Product(self.new_id(products), name, price, quantity))
        save_products(products)
        print("Product added.")

    def delete_product(self):
        product_id = input_int("Enter product ID: ")
        if product_id is None:
            return
        products = load_products()
        product = find_product(products, product_id)
        if product is None:
            print("Error: product not found.")
            return
        products.remove(product)
        save_products(products)
        # محصول حذف‌شده از سبد همه کاربران هم پاک می‌شود
        carts = load_json("carts.json", {})
        for cart in carts.values():
            cart.pop(str(product_id), None)
        save_json("carts.json", carts)
        print("Product deleted.")

    def update_product(self):
        product_id = input_int("Enter product ID: ")
        if product_id is None:
            return
        products = load_products()
        product = find_product(products, product_id)
        if product is None:
            print("Error: product not found.")
            return

        while True:
            choice = show_menu("Update Product", [
                "1. Update Name", "2. Update Price",
                "3. Update Quantity", "0. Back"])
            if choice == "0":
                break
            elif choice == "1":
                name = input("Enter new name: ").strip()
                if not name:
                    print("Error: name cannot be empty.")
                    continue
                product.name = name
            elif choice == "2":
                price = input_int("Enter new price: ")
                if price is None or price <= 0:
                    print("Error: price must be greater than zero.")
                    continue
                product.price = price
            elif choice == "3":
                quantity = input_int("Enter new quantity: ")
                if quantity is None or quantity < 0:
                    print("Error: quantity cannot be negative.")
                    continue
                product.quantity = quantity
            else:
                print("Error: invalid choice.")
                continue
            save_products(products)
            print("Product updated.")

    def show_users(self):
        users = load_json("users.json", [])
        print("\n========================")
        print("Registered Users")
        print("========================")
        if not users:
            print("No users yet.")
        for number, user in enumerate(users, start=1):
            print(f"{number}. {user['username']}")

    def show_purchases(self):
        orders = load_json("orders.json", [])
        print("\n========================")
        print("Purchase History")
        print("========================")
        if not orders:
            print("No purchases yet.")
        for order in orders:
            for item in order["products"]:
                print(f"Username: {order['username']}")
                print(f"Product: {item['name']}")
                print(f"Quantity: {item['quantity']}")
                print(f"Total: {item['price'] * item['quantity']}")
                print("------------------------")

    def menu(self):
        actions = {"1": self.show_products, "2": self.add_product,
                   "3": self.delete_product, "4": self.update_product,
                   "5": self.show_users, "6": self.show_purchases}
        while True:
            choice = show_menu("Admin Panel", [
                "1. Show Products", "2. Add Product", "3. Delete Product",
                "4. Update Product", "5. Show Users", "6. Show Purchases",
                "0. Logout"])
            if choice == "0":
                break
            elif choice in actions:
                actions[choice]()
            else:
                print("Error: invalid choice.")


def create_admin():
    """در اولین اجرا، حساب مدیر را می‌سازد تا رمز داخل کد نوشته نشود."""
    if load_json("admin.json", None) is not None:
        return
    print("First run: create the admin account.")
    username, password = "", ""
    while not username or not password:
        username = input("New admin username: ").strip()
        password = input("New admin password: ").strip()
    save_json("admin.json", {"username": username, "password": password})


def main():
    try:
        create_admin()
    except (KeyboardInterrupt, EOFError):
        return

    while True:
        try:
            choice = show_menu("Online Shop", ["1. Admin", "2. User", "0. Exit"])
            if choice == "1":
                admin = Admin()
                if admin.login():
                    admin.menu()
            elif choice == "2":
                User().menu()
            elif choice == "0":
                print("Goodbye!")
                break
            else:
                print("Error: invalid choice.")
        except (ValueError, KeyError, TypeError):
            print("Error: a JSON file is damaged. Please check its content.")
        except OSError:
            print("Error: could not read or write a file.")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
