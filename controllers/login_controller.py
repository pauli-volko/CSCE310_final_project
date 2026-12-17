import requests 
from tkinter import messagebox

class LoginController:
    def __init__(self, app):
        self.app = app #reference to main window
        self.API_URL = "http://127.0.0.1:5000"

    def login_user(self, username, password):
        print(f"Attempting login for: {username}")
        try:
            #send data to flask
            response = requests.post(f"{self.API_URL}/login", json={
                "username": username,
                "password": password,
            })

            #handle response
            if response.status_code == 200:
                data = response.json()
                role = data.get("role")
                user_id = data.get("user_id")

                self.app.current_user_id = user_id
                self.app.handle_login_success(role)
                #todo - save udata to session manager
                #todo - self.app.show_frame("Dashboard")
            else:
                error_msg = response.json().get("error", "Login failed")
                messagebox.showerror("Error", error_msg)

        except requests.exceptions.ConnectionError: 
            print("Error: Could not connect to server. Check Flask connection")

    def register_user(self, email, username, password):
        print(f"Attempting to create account for: {username}")
        try:
            #send data to flask
            response = requests.post(f"{self.API_URL}/register", json={
                "email": email,
                "username": username,
                "password": password
            })

            #handle response
            if response.status_code == 201:
                return True
            else:
                return False
        except requests.exceptions.ConnectionError: 
            print("Error: Could not connect to server. Check Flask connection")

    def logout(self):
        print("Logging out....")
        self.app.current_user_id = None
        self.app.customer_controller.cart = []
        login_view = self.app.frames["LoginView"]
        login_view.clear_fields()
        self.app.show_frame("LoginView")