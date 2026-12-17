import tkinter as tk
from tkinter import ttk, messagebox

class RentalView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller  = controller        

        bottom_frame = tk.Frame(self)
        bottom_frame.pack(side="bottom", fill="x", padx=10, pady=10)
        
        btn_logout = tk.Button(bottom_frame, text="Logout", command=self.controller.auth_controller.logout)
        btn_logout.pack(side="right", padx=5)

        btn_refresh = tk.Button(bottom_frame, text="Refresh List", command=self.view_rentals)
        btn_refresh.pack(side="left")

        btn_update = tk.Button(bottom_frame, text="Rental Returned", command=self.mark_as_returned)
        btn_update.pack(side="left", padx=5)

        #creating treeview
        columns = ('Order ID', 'Book ID', 'Book Title', 'Username', 'Quantity', 'Price')
        self.tree = ttk.Treeview(self, columns=columns, show='headings')

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        #bindings
        self.bind('<Visibility>', self.on_show)
        #self.tree.bind('<<TreeviewSelect>>', self.on_row_select)

    def on_show(self, event):
        self.view_rentals()
        
    def view_rentals(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        rentals = self.controller.manager_controller.get_rentals()
        print(f"DEBUG: View received these rentals: {rentals}")
        for rental in rentals:
            row_values = (
                rental['order_id'],
                rental['book_id'],
                rental['title'],
                rental['username'],
                rental['quantity'],
                rental['price']
            )
            self.tree.insert("", "end", values=row_values)
    
    def mark_as_returned(self):
        selected_items = self.tree.selection()

        if not selected_items:
            messagebox.showwarning("Warning", "Please select an order!")
            return

        # Get Data
        selected_row_id = selected_items[0]
        item_data = self.tree.item(selected_row_id)
        values = item_data['values']
        
        if values:
            order_id = values[0]
            book_id = values[1]
            quantity = values[4]

            #confirming action
            confirm = messagebox.askyesno("Confirm Update", f"Are you sure you want to mark this Rental #{order_id} as Returned?")
            
            if confirm:
                success, message = self.controller.manager_controller.update_rental_status(order_id, book_id)
                
                if success:
                    messagebox.showinfo("Success", "Rental marked as returned successfully.")
                    self.view_rentals()
                else:
                    messagebox.showerror("Error", message)


