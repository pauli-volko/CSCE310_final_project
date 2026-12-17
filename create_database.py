import mysql.connector

def get_db_connection():
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='Polik2003!',
        allow_local_infile = True
    )
    return conn

conn = None
cursor = None

try:
    print("Connecting to MYSQL server...")
    conn = get_db_connection()
    cursor = conn.cursor()

    #--- Step 1: Create database ---
    #--- CHARACTER SET ensures support for unicode characters, COLLATE sets defaults, like case insensitive (ci)
    try:
        db_name = 'final_project'
        print(f"Creating database: {db_name}...")
        cursor.execute(f"CREATE DATABASE {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci")
        print(f"Database '{db_name}' created")
    except Exception as e:
        if e.errno == 1007:
            print(f"Database '{db_name}' already exists.")
        else:
            raise #raise other errors
    
    #--- Step 2: Use database ---
    cursor.execute(f"USE {db_name}")

    #--- Step 3: Create tables --- 
    USER_TABLE_SQL = """
    create table if not exists Users (
        user_id int not null auto_increment, 
        username varchar(255) not null,
        email varchar(255) not null,
        password_hash varchar(255) not null,
        user_role enum('customer', 'manager'),
        primary key(user_id)
    );
    """

    BOOKS_TABLE_SQL = """
    create table if not exists Books (
        book_id int not null auto_increment, 
        title varchar(255), 
        author varchar(255),
        user_rating decimal(6,2), 
        reviews int,
        price_buy decimal(6,2),
        price_rent decimal(6,2),
        year_publ int, 
        genre varchar(255),
        primary key(book_id)
    );
    """

    ORDERS_TABLE_SQL = """
        create table if not exists Orders (
            order_id int not null auto_increment ,
            user_id int not null,
            order_date timestamp default current_timestamp,
            payment_status enum('pending', 'paid'),
            total_price decimal(6,2), 
            email_sent boolean,  
            primary key(order_id),
            foreign key(user_id) references Users(user_id)
        );
    """

    ORDER_ITEMS_TABLE_SQL = """
    create table if not exists Order_Items (
        item_id int not null auto_increment,
        order_id int, 
        book_id int, 
        item_type enum('buy', 'rent'),
        price decimal(6,2),
        rental_returned boolean default null,
        primary key(item_id),
        foreign key(order_id) references Orders(order_id),
        foreign key(book_id) references Books(book_id)
    );
    """

    cursor.execute(USER_TABLE_SQL)
    conn.commit()
    print("\nCreated 'Users' table")

    cursor.execute(BOOKS_TABLE_SQL)
    conn.commit()
    print("\nCreated 'Books' table")

    cursor.execute(ORDERS_TABLE_SQL)
    conn.commit()
    print("\nCreated 'Orders' table")

    cursor.execute(ORDER_ITEMS_TABLE_SQL)
    conn.commit()
    print("\nCreated 'Order_Items table")

    #--- Step 4: Insert preliminary data ---
    INSERT_DATA_SQL = """
        load data local infile '/mnt/c/Users/volko/OneDrive/Documentos/310_Final/data.csv'
        into table Books
        fields terminated by ','
        lines terminated by '\n'
        ignore 1 lines;
    """
    cursor.execute(INSERT_DATA_SQL)
    conn.commit()
    print("Inserting data into Books")

except Exception as e:
    print(f"\n An error occurred: {e}")

finally:
    #closing connection
    if cursor:
        cursor.close()
    if conn and conn.is_connected():
        conn.close()
        print("Connection closed")






