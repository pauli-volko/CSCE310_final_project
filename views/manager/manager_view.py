import tkinter as tk
from tkinter import ttk
from views.manager.orders_view import OrdersView
from views.manager.rental_view import RentalView
from views.manager.add_book_view import AddBookView

class ManagerDashboard(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        #tab manager
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        #create frames for tabs
        self.orders_tab = OrdersView(self.notebook, controller)
        self.rentals_tab = RentalView(self.notebook, controller)
        self.add_book_tab = AddBookView(self.notebook, controller)

        self.notebook.add(self.orders_tab, text="Orders")
        self.notebook.add(self.rentals_tab, text="Rentals")
        self.notebook.add(self.add_book_tab, text="Add New Book")
