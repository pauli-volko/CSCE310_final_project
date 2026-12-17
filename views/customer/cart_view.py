import tkinter as tk 
from tkinter import ttk, messagebox

class CartView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        #header
        header_label = tk.Label(self, text="My Shopping Cart")
        header_label.pack(pady=10)

        #table
        columns = ('ID', 'Title', 'Price', 'Action', 'Quantity')
        self.tree = ttk.Treeview(self, columns=columns, show='headings')

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        #footer 
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill="x", pady=10)

        btn_checkout = tk.Button(btn_frame, text="Checkout", command=self.checkout)
        btn_checkout.pack(side='right', padx=10)
        btn_logout = tk.Button(btn_frame, text="Logout", command=self.controller.auth_controller.logout)
        btn_logout.pack(side="left", padx=10)
        btn_remove = tk.Button(btn_frame, text="Remove from Cart", command=self.remove_from_cart)
        btn_remove.pack(side="left", padx=10)

    #update cart table
    def refresh_cart(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        cart_items = self.controller.customer_controller.cart

        for item in cart_items:
            self.tree.insert("", "end", values=(item['book_id'], item['title'], item['price'], item['action'], item['quantity']))
    
    #remove selected item from cart
    def remove_from_cart(self):
        selected_items = self.tree.selection()

        if not selected_items: 
            messagebox.showwarning("Warning", "Please select a book!")
            return

        selected_row_id = selected_items[0] 
        item_data = self.tree.item(selected_row_id)
        values = item_data['values']

        print(f"DEBUG: Values are {values}")

        if values:
            book_id = values[0]
            action = values[3]
            print(f"Selected: {book_id}, {action}")

        self.controller.customer_controller.remove_from_cart(book_id, action)
        self.refresh_cart()

    #checkout
    def checkout(self):
        self.refresh_cart()
        
        cart_items = self.controller.customer_controller.cart
        total_price = 0.0

        for item in cart_items:
            try:
                price_val = float(str(item['price']).replace('$',''))
                quant_val = int(item['quantity'])
                total_price += price_val * quant_val
            except:
                pass

        confirm = messagebox.askyesno("Confirm", f"Pay ${total_price:.2f} and place order?")
        
        if confirm:
            success, message = self.controller.customer_controller.place_order()
            if success:
                messagebox.showinfo("Success", message)
                self.refresh_cart() # Clear the table
            else:
                messagebox.showerror("Error", message)

