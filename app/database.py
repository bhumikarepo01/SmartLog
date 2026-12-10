
import mysql.connector
import os


def get_db_connection():
    password = os.environ.get("SMARTLOG_DB_PASSWORD")

    if not password:
        raise ValueError("Database password is not configured.")

    connection = mysql.connector.connect(
        host="localhost",
        user="smartlog_user",
        password=password,
        database="smartlog_db"
    )

    return connection
