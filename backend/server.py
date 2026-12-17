import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv
import os
import datetime

load_dotenv()

EMAIL_USER = os.getenv('EMAIL_USER')
EMAIL_PASS = os.getenv('EMAIL_PASS')


from flask import Flask, request, jsonify
import mysql.connector
import bcrypt
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Polik2003!',
    'database':'final_project'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

#email helper function
def send_bill_email(to_email, username, cart_items, total_price, quantity):
    order_id = f"ORD-{int(datetime.datetime.now().timestamp())}"

    body = f"""
    Thank you for your order, {username}!

    Order ID: {order_id}
    -------------------------------------
    """

    for item in cart_items:
        body += f"{item['title']} ({item['action']} - {item['price']}, quant: {quantity})\n"

        body += f"""
        ---------------------------
        Total Amount Paid: ${total_price:.2f}

        This is an automated message. Please do not reply.
        """

        #set up email
        msg = MIMEText(body)
        msg['Subject'] = f"Your Bookstore Bill - {order_id}"
        msg['From'] = EMAIL_USER
        msg['To'] = to_email

        try:
            #port 587 is standard for TLS
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(EMAIL_USER, EMAIL_PASS)
                server.send_message(msg)
                print(f"Email sent successfully to {to_email}")
                return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False 

#------------------ ROUTES -------------------#

#create account
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')

    if not all([email, username, password]):
        return jsonify({"error": "Missing fields"}), 400
    
    hashed_pass = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = "INSERT INTO Users (username, email, password_hash, user_role) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (username, email, hashed_pass, 'customer'))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "User account created successfully"}), 201
    except mysql.connector.IntegrityError:
        return jsonify({"message": "Username or email already exists"}), 409
    except Exception as e:
        return jsonify({"error": str(e)}), 500

#login
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    user_id = data.get('user_id')

    if not all([username, password]):
        return jsonify({"error:", "Missing fields"}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True) #using dictionary cursor to access columns
        query = "SELECT * FROM Users WHERE username = %s"
        cursor.execute(query, (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            stored_hash = user['password_hash'].encode('utf-8')
            if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
                return jsonify({
                    "message": "Login successful!", 
                    "role": user['user_role'],
                    "user_id": user['user_id']
                }), 200
            
            return jsonify({"error": "Username or password is incorrect"}), 401

    except Exception as e:
            return jsonify({"error": str(e)}), 500

#search books
@app.route('/books/search', methods=['GET'])
def search_books():
    user_input = request.args.get('q', '')

    try: 
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM Books WHERE title LIKE %s OR author LIKE %s"
        search_term = f"%{user_input}%"
        cursor.execute(query, (search_term, search_term))
        books = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(books), 200
    
    except Exception as e:
        print(f"SEARCH ERROR: {e}")
        return jsonify({"error": str(e)}), 500

#checkout method
@app.route('/checkout', methods=['POST'])
def checkout():
    data = request.get_json()
    user_id = data.get('user_id')
    cart = data.get('cart')
    total_price = data.get('total')

    if not cart:
        return jsonify({"error": "Cart is empty"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        #get user email
        cursor.execute("SELECT username, email FROM Users WHERE user_id = %s", (user_id,))
        user = cursor.fetchone()

        if not user:
            return jsonify({"error": "User not found"}), 404

        #save orders to database
        order_query = "INSERT INTO Orders (user_id, payment_status, total_price, email_sent) VALUES (%s, %s, %s, %s)"
        
        cursor.execute(order_query, (user_id, 'Pending', total_price, 0))

        new_order_id = cursor.lastrowid

        item_query = "INSERT INTO Order_Items (order_id, book_id, quantity, item_type, price, rental_returned) VALUES (%s, %s, %s, %s, %s, %s)"
        for item in cart:
            item_price = float(str(item['price']).replace('$', ''))

        for item in cart:
            cursor.execute(item_query, (
                new_order_id, 
                item['book_id'], 
                item['quantity'],
                item['action'],
                item_price,
                0 #default rental_returned = 0
                ))
            cursor.execute("SELECT stock_quantity FROM Books WHERE book_id = %s", (item['book_id'],))
            current_stock = cursor.fetchone()['stock_quantity']

            if current_stock < item['quantity']:
                conn.rollback()
                return jsonify({"error": f"Not enough stock for {item['title']}"}), 400
            cursor.execute("UPDATE Books SET stock_quantity = stock_quantity - %s WHERE book_id = %s", (item['quantity'], item['book_id']))
        
        email_success = send_bill_email(user['email'], user['username'], cart, total_price, item['quantity'])

        if email_success:
            cursor.execute("UPDATE Orders SET email_sent = 1 WHERE order_id = %s", (new_order_id,))

        conn.commit()
        cursor.close()
        conn.close()

        msg = "Order placed successfully!" if email_success else "Order placed, but email failed."
        return jsonify({"message": msg}), 200
    except Exception as e:
        print(f"CHECKOUT ERROR: {e}")
        return jsonify({"error": str(e)}), 500

# ----- MANAGER ROUTES ----- #

#get all orders
@app.route('/orders', methods=['GET'])
def get_orders():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM Orders"
        cursor.execute(query)
        orders = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(orders), 200
    except Exception as e:
        print(f"Error while fetching orders:", {e})
        return jsonify({"error": str(e)}), 500

@app.route('/update_status', methods=['POST'])
def update_payment_status():
    data = request.get_json()

    order_id = data.get('order_id')
    new_status = data.get('status')

    if not order_id or not new_status:
        return jsonify({"error": "Missing data"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = "UPDATE Orders set payment_status = %s WHERE order_id = %s"
        cursor.execute(query, (new_status, order_id))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Payment status updated"}), 200
    except Exception as e:
        print(f"Failed to update status: {e}")
        return jsonify({"error": str(e)}), 500

#get all rented items
@app.route('/rentals', methods =['GET'])
def get_rentals():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        #need to join tables to see book title and users 
        query = """
            SELECT oi.order_id, oi.book_id, b.title, u.username, oi.quantity, oi.price
            FROM Order_Items oi
            JOIN Books b ON oi.book_id = b.book_id
            JOIN Orders o ON oi.order_id = o.order_id
            JOIN Users u ON o.user_id = u.user_id
            WHERE oi.item_type = 'rent' 
            AND (oi.rental_returned = 0 OR oi.rental_returned IS NULL)
        """
        cursor.execute(query)
        rentals = cursor.fetchall()

        # print("--- DEBUG RAW DATA ---")
        # for r in rentals:
        #     print(r)
        # print("----------------------")
        conn.close()
        return jsonify(rentals)
    except Exception as e:
        print(f"Failed to update status: {e}")
        return jsonify({"error": str(e)}), 500
    
#manage rental return
@app.route('/update_rental', methods=['POST'])
def update_rental_status():
    data = request.get_json()
    order_id = data.get('order_id')
    book_id = data.get('book_id')

    if not order_id:
        return jsonify({"error": "Missing data"}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        check_query = """
            SELECT quantity FROM Order_Items 
            WHERE order_id = %s AND book_id = %s AND item_type = 'rent'
        """
        cursor.execute(check_query, (order_id, book_id))
        item = cursor.fetchone()

        if not item:
            return jsonify({"error": "Rental item not found"}), 404

        qty_to_return = item['quantity']

        #updating rental status are returned
        update_item_query = """
            UPDATE Order_Items 
            SET rental_returned = 1 
            WHERE order_id = %s AND book_id = %s
        """
        cursor.execute(update_item_query, (order_id, book_id))

        #updating the stock after rental is retuurned
        update_stock_query = """
            UPDATE Books 
            SET stock_quantity = stock_quantity + %s 
            WHERE book_id = %s
        """
        cursor.execute(update_stock_query, (qty_to_return, book_id))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Rental status updated"}), 200

    except Exception as e:
        print(f"Failed to update rental status or stock: {e}")
        return jsonify({"error": str(e)}), 500

#add book to database
@app.route('/books/add', methods=['POST'])
def add_new_book():
    data = request.get_json()
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO Books 
            (title, author, genre, year_publ, price_buy, price_rent, stock_quantity, user_rating, reviews) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(query, (
            data['title'],
            data['author'],
            data['genre'],
            data['year_publ'],
            data['price_buy'],
            data['price_rent'],
            data['stock_quantity'],
            0, #default rating
            0  #default review
        ))

        conn.commit()
        new_book_id = cursor.lastrowid
        cursor.close()
        conn.close()

        return jsonify({"message": f"Book added successfully with ID: {new_book_id}"}), 201

    except Exception as e:
        print(f"ADD BOOK ERROR: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__': 
    app.run(debug=True, port=5000)
    