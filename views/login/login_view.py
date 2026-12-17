import re 
import tkinter as tk

class LoginView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        #creating widgets 

        #labels
        lb1_username = tk.Label(self, text='Username:')
        lb2_password = tk.Label(self, text='Password:')

        #entries 
        self.username_entry = tk.Entry(self)
        self.password_entry = tk.Entry(self, show="*")

        #buttons
        btn_login = tk.Button(self, text="Login", command=self.handle_login)
        btn_register = tk.Button(self, text="New? Create account", command=lambda: controller.show_frame("RegisterView"))


        #layout using a grid 
        lb1_username.grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)

        lb2_password.grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)

        btn_login.grid(row=2, column=0, columnspan=2, pady=10)
        btn_register.grid(row=3, column=0, columnspan=2)
    
    def handle_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        #self controller refers to BookstoreApp
        #access auth_controller from main
        self.controller.auth_controller.login_user(username, password)

    #helper function to clear entry fields
    def clear_fields(self):
        self.username_entry.delete(0, 'end')
        self.password_entry.delete(0, 'end')

