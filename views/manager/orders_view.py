import tkinter as tk
from tkinter import ttk, messagebox

class OrdersView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller  = controller

        bottom_frame = tk.Frame(self)
        bottom_frame.pack(side="bottom", fill="x", padx=10, pady=10)
        
        btn_logout = tk.Button(bottom_frame, text="Logout", command=self.controller.auth_controller.logout)
        btn_logout.pack(side="right", padx=5)

        #payment status label + button
        self.current_status_var = tk.StringVar()
        self.current_status_var.set("Selected Order Status: None")

        lbl_status = tk.Label(bottom_frame, textvariable=self.current_status_var, font=("Arial", 10, "bold"))
        lbl_status.pack(side="left", padx=10)

        btn_update = tk.Button(bottom_frame, text="Mark as Paid", command=self.mark_as_paid)
        btn_update.pack(side="left", padx=5)

        columns = ('Order ID', 'User ID', 'Order Date', 'Payment Status', 'Total Price')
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
        self.tree.bind('<<TreeviewSelect>>', self.on_row_select)
    
    def on_show(self, event):
        self.view_orders()

    def view_orders(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        orders = self.controller.manager_controller.get_orders()
        for order in orders:
            row_values = (
                order['order_id'],
                order['user_id'],
                order['order_date'],
                order['payment_status'],
                order['total_price']
            )
            self.tree.insert("", "end", values=row_values)
    
    def on_row_select(self, event):
        selected_items = self.tree.selection()
        if selected_items:
            item = self.tree.item(selected_items[0])
            status = item['values'][3] #inddex 3 - payment status
            self.current_status_var.set(f"Selected Order Status: {status}")
        else:
            self.current_status_var.set("Selected Order Status: None")
    
    def mark_as_paid(self):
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
            current_status = values[3]

            #check if it's paid
            if current_status == "paid":
                messagebox.showinfo("Info", "This order is already Paid. No action needed.")
                return

            #confirming action
            confirm = messagebox.askyesno("Confirm Update", f"Are you sure you want to mark Order #{order_id} as Paid?")
            
            if confirm:
                success, message = self.controller.manager_controller.update_payment_status(order_id, "Paid")
                
                if success:
                    messagebox.showinfo("Success", "Order marked as Paid successfully.")
                    self.view_orders()
                    self.current_status_var.set("Selected Order Status: Paid")
                else:
                    messagebox.showerror("Error", message)

    def update_payment_status(self):
        selected_items = self.tree.selection()

        if not selected_items:
            messagebox.showwarning("Warning", "Please select an order!")
            return

        selected_row_id = selected_items[0]
        item_data = self.tree.item(selected_row_id)
        values = item_data['values']

        if values:
            order_id = values[0]
            new_status = self.status_var.get()

        self.controller.manager_controller.update_payment_status(order_id, new_status)
        self.view_orders()
        if new_status == "Paid":
            self.pay_status.current(1)
        else:
            self.pay_status.current(0)
