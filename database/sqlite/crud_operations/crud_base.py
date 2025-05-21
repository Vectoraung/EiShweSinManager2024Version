from database.sqlite.connection import DatabaseConnection  # Import the DatabaseConnection class

class CRUDBase:
    @staticmethod
    def _execute_query(query, params=None):
        """Helper method to execute a query with a context-managed connection."""
        db_connection = DatabaseConnection()  # Create an instance of DatabaseConnection
        connection = db_connection.get_connection()  # Get the connection
        cursor = connection.cursor()
        cursor.execute(query, params or [])
        
        # Commit changes for non-select queries
        if not query.lower().startswith("select"):
            connection.commit()

        return cursor  # Return the cursor to fetch results later
    
    @staticmethod
    def get_cursor():
        db_connection = DatabaseConnection()  # Create an instance of DatabaseConnection
        connection = db_connection.get_connection()  # Get the connection
        cursor = connection.cursor()
        return cursor