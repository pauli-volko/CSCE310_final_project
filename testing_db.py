import mysql.connector

config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Polik2003!',
    'database': 'final_project' # Change this if your DB name is different!
}

print("Attempting to connect...")
try:
    conn = mysql.connector.connect(**config)
    print("SUCCESS! Connected to Database.")
    conn.close()
except mysql.connector.Error as err:
    print(f"FAILED: {err}")