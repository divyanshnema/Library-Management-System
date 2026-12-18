"""
Database Connectivity Module
Class 12 CBSE Computer Science - Library Management System

This module provides helper functions to:
1. Connect to MySQL using credentials from config.py.
2. Handle and display informative connection errors.
3. Safely close database connections and cursors.
4. Test the active database connection.
"""

import mysql.connector
from mysql.connector import errorcode
import config


def get_connection():
    """
    Establishes and returns a new MySQL database connection.

    Returns:
        mysql.connector.connection.MySQLConnection: Connection object if successful,
        None if the connection could not be established.
    """
    try:
        connection = mysql.connector.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME
        )
        return connection
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("[ERROR] Access Denied: Incorrect MySQL username or password.")
            print("        Please update 'DB_PASSWORD' in config.py with your local MySQL password.")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print(f"[ERROR] Database '{config.DB_NAME}' does not exist.")
            print("        Please execute 'database/library.sql' in MySQL to create the database.")
        elif err.errno == 2003:  # CR_CONN_HOST_ERROR
            print("[ERROR] Can't connect to MySQL server on host.")
            print("        Please make sure the MySQL service (e.g. MySQL80) is running.")
        else:
            print(f"[ERROR] Database connection failed: {err}")
        return None


def close_connection(connection=None, cursor=None):
    """
    Safely closes a database cursor and connection.

    Args:
        connection: Active MySQL connection to close.
        cursor: Active MySQL cursor to close.
    """
    if cursor is not None:
        try:
            cursor.close()
        except Exception as err:
            print(f"[WARNING] Error closing cursor: {err}")

    if connection is not None:
        try:
            if connection.is_connected():
                connection.close()
        except Exception as err:
            print(f"[WARNING] Error closing connection: {err}")


def test_connection():
    """
    Tests the connection to MySQL and reports status and server details.

    Returns:
        bool: True if connection test succeeds, False otherwise.
    """
    print("=" * 60)
    print("  LIBRARY MANAGEMENT SYSTEM - DATABASE CONNECTION TEST")
    print("=" * 60)
    print(f"Target Host     : {config.DB_HOST}")
    print(f"Target Port     : {config.DB_PORT}")
    print(f"Target User     : {config.DB_USER}")
    print(f"Target Database : {config.DB_NAME}")
    print("-" * 60)

    connection = get_connection()
    if connection is not None and connection.is_connected():
        cursor = None
        try:
            cursor = connection.cursor()
            # Parameterized or simple read query to verify connectivity
            cursor.execute("SELECT VERSION(), DATABASE();")
            version, current_db = cursor.fetchone()
            print("[SUCCESS] Connected successfully to MySQL Server!")
            print(f"MySQL Version   : {version}")
            print(f"Active Database : {current_db}")
            print("-" * 60)
            return True
        except mysql.connector.Error as err:
            print(f"[ERROR] Query failed during connection test: {err}")
            return False
        finally:
            close_connection(connection, cursor)
    else:
        print("[FAILED] Connection could not be established.")
        print("-" * 60)
        return False


if __name__ == "__main__":
    test_connection()
