import tkinter as tk
from tkinter import ttk 
from views.customer.shopping_view import ShoppingView
from views.customer.cart_view import CartView

class CustomerDashboard(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        #create a tab manager thru tkinter notebook
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        #create frames for the tabs
        self.shopping_tab = ShoppingView(self.notebook, controller)
        self.cart_tab = CartView(self.notebook, controller)

        self.notebook.add(self.shopping_tab, text="Book Search")
        self.notebook.add(self.cart_tab, text="My Cart")

        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)
    
    def on_tab_change(self, event):
        #which tab is open right now
        selected_tab_id = self.notebook.select()

        #get widget associated with that id
        selected_widget = self.notebook.nametowidget(selected_tab_id)

        #check if cart is updated
        if selected_widget == self.cart_tab:
            print("Switched to Cart Tab - Refreshing...")
            self.cart_tab.refresh_cart()