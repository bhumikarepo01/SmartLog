
import mysql.connector
import os

connection = None

try:
    password = os.environ.get("SMARTLOG_DB_PASSWORD")

    if not password:
        raise ValueError("Database password is not configured.")

    connection = mysql.connector.connect(
        host="localhost",
        user="smartlog_user",
        password=password,
        database="smartlog_db"
    )

    if connection.is_connected():
        print("MySQL connection successful!")
        print("Connected Database: smartlog_db")

except (mysql.connector.Error, ValueError):
    print("MySQL connection failed. Check your database configuration.")

finally:
    if connection is not None:
        try:
            connection.close()
            print("MySQL connection closed.")
        except mysql.connector.Error:
            print("Warning: Could not close the database connection.")
