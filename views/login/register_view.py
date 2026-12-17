import re 
import tkinter as tk

class RegisterView(tk.Frame):

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.feedback_label = tk.Label(self, text="", fg="green")
        self.feedback_label.grid(row=5, column=0, columnspan=2)

        #creating widgets 

        #labels
        lb0_email = tk.Label(self, text='Email:')
        lb1_username = tk.Label(self, text='Username:')
        lb2_password = tk.Label(self, text='Password:')

        #entries 
        self.email_entry = tk.Entry(self)
        self.username_entry = tk.Entry(self)
        self.password_entry = tk.Entry(self, show="*")

        #buttons
        btn_register = tk.Button(self, text="Create account", command= self.handle_register )
        btn_back = tk.Button(self, text="Back", command=lambda: controller.show_frame("LoginView"))

        #layout using a grid 
        lb0_email.grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        self.email_entry.grid(row=0, column=1, padx=10, pady=10)

        lb1_username.grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        self.username_entry.grid(row=1, column=1, padx=10, pady=10)

        lb2_password.grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        self.password_entry.grid(row=2, column=1, padx=10, pady=10)

        btn_register.grid(row=3, column=1, columnspan=1)
        btn_back.grid(row=3, column=0, columnspan=1)
    
    def clear_inputs(self):
        self.email_entry.delete(0, 'end')
        self.username_entry.delete(0, 'end')
        self.password_entry.delete(0, 'end')


    def handle_register(self):
        email = self.email_entry.get()
        username = self.username_entry.get()
        password = self.password_entry.get()

        success = self.controller.auth_controller.register_user(email, username, password)

        if success:
            self.feedback_label.config(text="Account created successfully! Please use the Back button to return to Login view", fg="green")
            self.clear_inputs()
        else:
            self.feedback_label.config(text="Registration failed", fg="red")


