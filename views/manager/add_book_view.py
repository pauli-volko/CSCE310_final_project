import tkinter as tk
from tkinter import messagebox

class AddBookView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Title
        tk.Label(self, text="Add New Book to Inventory").pack(pady=20)

        # Container for the form to keep it centered
        form_frame = tk.Frame(self)
        form_frame.pack(pady=10)

        self.entries = {}
        
        fields = [
            ("Title", "title"),
            ("Author", "author"),
            ("Genre", "genre"),
            ("Year Published", "year_publ"),
            ("Price to Buy ($)", "price_buy"),
            ("Price to Rent ($)", "price_rent"),
            ("Initial Stock", "stock_quantity")
        ]

        for i, (label_text, key) in enumerate(fields):
            tk.Label(form_frame, text=label_text + ":").grid(row=i, column=0, sticky="e", padx=10, pady=5)
            entry = tk.Entry(form_frame, width=30)
            entry.grid(row=i, column=1, sticky="w", padx=10, pady=5)
            self.entries[key] = entry

        #submit
        btn_submit = tk.Button(self, text="Add Book", command=self.submit_book)
        btn_submit.pack(pady=20)

    def submit_book(self):
        data = {}
        try:
            #validation & type conversion
            data['title'] = self.entries['title'].get()
            data['author'] = self.entries['author'].get()
            data['genre'] = self.entries['genre'].get()
            
            #ensure nums are valid
            data['year_publ'] = int(self.entries['year_publ'].get())
            data['price_buy'] = float(self.entries['price_buy'].get())
            data['price_rent'] = float(self.entries['price_rent'].get())
            data['stock_quantity'] = int(self.entries['stock_quantity'].get())

            if not data['title'] or not data['author']:
                messagebox.showwarning("Warning", "Title and Author are required.")
                return

        except ValueError:
            messagebox.showerror("Input Error", "Please ensure Year, Price, and Stock are valid numbers.")
            return

        # 2. Call Controller
        success, message = self.controller.manager_controller.add_book(data)

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
        else:
            messagebox.showerror("Error", message)

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, 'end')