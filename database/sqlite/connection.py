# database/connection.py

import sqlite3
import os

from .tables import CREATE_TABLE_QUERIES

class DatabaseConnection:
    def __init__(self, db_path="data/local_database.db"):
        self.db_path = db_path
        self.connection = None

    def connect(self):
        """Establish a connection to the database."""
        if not os.path.exists("data"):
            os.makedirs("data")
        self.connection = sqlite3.connect(self.db_path)
        self.prepare_tables(self.connection)
        return self.connection

    def close(self):
        """Close the database connection if it's open."""
        if self.connection:
            self.connection.close()
            self.connection = None  # Set to None to prevent reuse of a closed connection

    def get_connection(self):
        """Get a connection to the database, establishing a new one if needed."""
        if self.connection is None:
            return self.connect()
        return self.connection
    
    def prepare_tables(self, conn):
        for query in CREATE_TABLE_QUERIES:
            conn.execute(query)
    
    def __enter__(self):
        self.get_connection()  # Get connection when entering context
        return self.connection

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()  # Ensure the connection is closed when exiting context
