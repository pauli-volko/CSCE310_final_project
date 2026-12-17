import tkinter as tk 
from tkinter import ttk, messagebox

class ShoppingView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        #search bar - top frame
        search_frame = tk.Frame(self)
        search_frame.pack(side="top", fill="x", padx=10, pady=10)

        self.search_entry = tk.Entry(search_frame)
        self.search_entry.pack(side="left", padx=5)

        btn_search = tk.Button(search_frame, text="Search", command=self.perform_search)
        btn_search.pack(side="left", padx=5)

        #buy, rent, logout buttons - bottom frame
        bottom_frame = tk.Frame(self)
        bottom_frame.pack(side="bottom", fill="x", padx=10, pady=10)

        #buttons to add to cart
        btn_buy = tk.Button(bottom_frame, text="Buy", command= self.add_to_cart_buy)
        btn_buy.pack(side="left", padx=5)
        btn_rent = tk.Button(bottom_frame, text="Rent", command= self.add_to_cart_rent)
        btn_rent.pack(side="left", padx=5)
        btn_logout = tk.Button(bottom_frame, text="Logout", command=self.controller.auth_controller.logout)
        btn_logout.pack(side="right", padx=5)

        #table created using tkinter's treeview
        columns = ('ID', 'Title', 'Author', 'User Rating', 'Reviews', 'Price to Buy', 'Price to Rent', 'Year Publ', 'Genre', 'Stock Quantity')

        #need to hide empty first column, it's a feature of treeview
        self.tree = ttk.Treeview(self, columns=columns, show='headings')

        #self.tree.column('ID', width=0, stretch=False)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        #layout, scrollbar on right, display on left 
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        self.bind('<Visibility>', self.on_show)
    
    def on_show(self, event):
        self.perform_search()


    #update table with each search
    def update_table(self, books):

        #get_children returns row ids 
        #clearing all previous content
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for book in books:
            row_values = (
                book['book_id'],
                book['title'],
                book['author'],
                book['user_rating'],
                book['reviews'],
                book['price_buy'],
                book['price_rent'],
                book['year_publ'],
                book['genre'],
                book['stock_quantity']
            )
            self.tree.insert("", "end", values=row_values)


    def perform_search(self):
        query = self.search_entry.get()
        books = self.controller.customer_controller.search_books(query)
        self.update_table(books)

    def add_to_cart_buy(self):
        #get row id of selected row
        selected_items = self.tree.selection()

        if not selected_items: 
            messagebox.showwarning("Warning", "Please select a book!")
            return

        #get first id from tuple
        selected_row_id = selected_items[0] 
       
        item_data = self.tree.item(selected_row_id)
        values = item_data['values']

        print(f"DEBUG: Values are {values}")

        if values:
            book_id = values[0]
            title = values[1]
            price = values[5]
            stock = values[9]
            print(f"Selected: {title}, {price}")

        self.controller.customer_controller.add_to_cart(book_id, title, price, "buy", stock)
        self.perform_search()

    def add_to_cart_rent(self):
        #same structure as add_to_cart_buy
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
            title = values[1]
            price = values[6]
            stock = values[9]
            print(f"Selected: {title}, {price}")

        self.controller.customer_controller.add_to_cart(book_id, title, price, "rent", stock)
        self.perform_search()
