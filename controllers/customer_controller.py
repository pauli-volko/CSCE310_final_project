import requests
from tkinter import messagebox

class CustomerController:
    def __init__(self, app):
        self.app = app
        self.API_URL = "http://127.0.0.1:5000"
        self.cart = []

    def search_books(self, query):
        try:
            response = requests.get(f"{self.API_URL}/books/search", params={'q': query})

            if response.status_code == 200:
                #return list of books to customer
                books_from_db = response.json()

                for book in books_from_db:
                    #check if this book is in the cart
                    book['stock_quantity'] = max(0, book['stock_quantity'])
                    for cart_item in self.cart:
                        if cart_item['book_id'] == book['book_id']:
                            book['stock_quantity'] = max(0, book['stock_quantity'] - cart_item['quantity'])
                return books_from_db
            else: 
                return []
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Error", "Could not connect to server")
            return []
    
    def add_to_cart(self, book_id, title, price, buy_or_rent, available_stock, quantity=1):
        if quantity > available_stock:
            messagebox.showwarning("Can't add to cart", "This book is not in stock!")
            return

        found_item = False
        for item in self.cart:
            if item['book_id'] == book_id and item['action'] == buy_or_rent:
                item['quantity'] += int(quantity)
                found_item = True
                break
        if not found_item:
            new_item = {"book_id": book_id, "title": title, "price": price, "action": buy_or_rent, "quantity": int(quantity)}
            self.cart.append(new_item)
        print(F"Current Cart: {self.cart}")
    
    #removing from cart
    def remove_from_cart(self, book_id, buy_or_rent):
        item_to_remove = None
        
        for item in self.cart:
            if item['book_id'] == book_id and item['action'] == buy_or_rent:
                if item['quantity'] > 1:
                    item['quantity'] -= 1
                else:
                    self.cart.remove(item)
                break

    
    def place_order(self):
        total = 0.0

        for item in self.cart:
            try:
                price_val = float(str(item['price']).replace('$',''))
                quant_val = int(item['quantity'])
                total += price_val * quant_val
            except ValueError:
                print(f"Error calculating price for {item['title']}")
                pass

        payload = {
            "user_id": self.app.current_user_id, 
            "cart": self.cart,
            "total": total
        }

        try:
            response = requests.post(f"{self.API_URL}/checkout", json=payload)
            
            if response.status_code == 200:
                self.cart = [] # Clear the cart in memory
                return True, response.json().get("message")
            else:
                return False, "Checkout Failed"
        except Exception as e:
            print(f"Error: {e}")
            return False, "Connection Error"
