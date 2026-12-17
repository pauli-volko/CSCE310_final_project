import tkinter as tk
from tkinter import messagebox
from views.login.login_view import LoginView
from views.login.register_view import RegisterView
from views.customer.dashboard_view import CustomerDashboard
from views.manager.manager_view import ManagerDashboard
from controllers.login_controller import LoginController
from controllers.customer_controller import CustomerController
from controllers.manager_controller import ManagerController

class BookstoreApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.current_user_id = None

        self.title("Bookstore Management System")
        self.geometry("1000x600")

        #initialize logic controller
        #pass 'self' so that logic controller can call methods on the App
        self.auth_controller = LoginController(self)
        self.customer_controller = CustomerController(self)
        self.manager_controller = ManagerController(self)

        #this is the "stack" for all the frames
        self.container = tk.Frame(self)
        self.container.pack(side="top", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        #initialize frames
        self.frames = {}

        #loop through View classes to create their instances
        for F in (LoginView, RegisterView, CustomerDashboard, ManagerDashboard):
            page_name = F.__name__

            #pas 'self' as controller to the views! 
            #that way, the View can call self.controller.method
            frame = F(parent=self.container, controller=self)

            self.frames[page_name] = frame

            #stack on top of each other
            frame.grid(row=0, column=0, sticky="nsew")
        
        #initial page - login
        self.show_frame("LoginView")
    
    def show_frame(self, page_name):
        #brings frame to top of stack
        frame = self.frames[page_name]
        frame.tkraise()

    def handle_login_success(self, role):
        #called by LoginController when API returns succesfully
        #determines whether to dispay manager or user dashboard

        print(f"Login Sucessful! Redirecting {role}...")

        if role == "manager":
            self.show_frame("ManagerDashboard")
        elif role == "customer":
           self.show_frame("CustomerDashboard")
        

if __name__ == "__main__":
    app = BookstoreApp()
    app.mainloop()
