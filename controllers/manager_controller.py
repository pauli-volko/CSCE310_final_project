import requests
from tkinter import messagebox

class ManagerController:
    def __init__(self, app):
        self.app = app
        self.API_URL = "http://127.0.0.1:5000"
    
    def get_orders(self):
        try:
            response = requests.get(f"{self.API_URL}/orders")

            if response.status_code == 200:
                return response.json()
            else:
                return []
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Error", "Could not connect to server")
            return []
    
    def update_payment_status(self, order_id, new_status):
        payload = {
            "order_id": order_id, 
            "status": new_status, 
        }

        try:
            response = requests.post(f"{self.API_URL}/update_status", json=payload)

            if response.status_code == 200:
                return True, response.json().get("message")
            else:
                return False, "Failed to update payment status"
        except Exception as e: 
            print(f"Errror: {e}")
            return False, "Connection Error"
    
    #get current rentals
    def get_rentals(self):
        try:
            response = requests.get(f"{self.API_URL}/rentals")
            if response.status_code == 200:
                return response.json()
            else: 
                return []
        except Exception:
            return []
    
    def update_rental_status(self, order_id, book_id):
        payload = { "order_id": order_id, "book_id": book_id}

        try:
            response = requests.post(f"{self.API_URL}/update_rental", json=payload)

            if response.status_code == 200:
                return True, response.json().get("message")
            else:
                return False, "Failed to update rental status"
        except Exception as e: 
            print(f"Errror: {e}")
            return False, "Connection Error"
    
    #add book to db
    def add_book(self, book_data):
        # book_data is a dictionary passed from the view
        try:
            response = requests.post(f"{self.API_URL}/books/add", json=book_data)
            
            if response.status_code == 201:
                return True, response.json().get("message")
            else:
                return False, f"Failed: {response.text}"
        except Exception as e:
            return False, f"Connection Error: {e}"
        

