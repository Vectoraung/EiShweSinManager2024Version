from .crud_base import CRUDBase
import json
from datetime import datetime

SELECT_FACTORY_QUERY = "SELECT * FROM factory ORDER BY created_date ASC"
SELECT_FACTORY_BY_ID_QUERY = "SELECT * FROM factory WHERE id = ? ORDER BY created_date ASC"
SELECT_EMPLOYEE_COUNT = "SELECT COUNT(*) FROM employee WHERE factory_id = ?"
ADD_FACTORY_QUERY = "INSERT INTO factory (name, created_date) VALUES (?, ?)"
DELETE_FACTORY_QUERY = "DELETE FROM factory WHERE id = ?"
DELETE_EMPLOYEE_WITH_FACTORY_QUERY = "DELETE FROM employee WHERE factory_id = ?"
CHECK_IF_FACTORY_NAME_EXISTS = "SELECT EXISTS (SELECT 1 FROM factory WHERE name = ?)"

class FactoryCRUD(CRUDBase):
    @staticmethod
    def get_factory():
        """Retrieve all factories from the database."""
        connection = None
        try:
            cursor = FactoryCRUD.get_cursor()
            cursor.execute(SELECT_FACTORY_QUERY)
            connection = cursor.connection
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            message = "Factories retrieved successfully"
            return results, message

        except Exception as e:
            message = f"Failed to retrieve factories: {str(e)}"
            return [], message
        finally:
            if connection:
                connection.close()

    @staticmethod
    def get_factory_by_id(factory_id):
        """Retrieve a factory from the database by ID."""
        connection = None
        try:
            cursor = FactoryCRUD.get_cursor()
            cursor.execute(SELECT_FACTORY_BY_ID_QUERY, (factory_id,))
            connection = cursor.connection
            row = cursor.fetchone()
            if row is None:
                return None, "Factory not found"
            columns = [desc[0] for desc in cursor.description]
            factory_data = dict(zip(columns, row))
            message = "Factory retrieved successfully"
            return factory_data, message
        except Exception as e:
            message = f"Failed to retrieve factory by ID: {str(e)}"
            return None, message
        finally:
            if connection:
                connection.close()

    @staticmethod
    def add_factory(name):
        """Add a new factory to the database."""
        connection = None
        try:
            created_date = datetime.now()
            cursor = FactoryCRUD.get_cursor()
            cursor.execute(ADD_FACTORY_QUERY, (name, created_date))
            connection = cursor.connection
            connection.commit()
            factory_id = cursor.lastrowid
            new_factory = {"id": factory_id, "name": name, "created_date": created_date}
            message = "Factory added successfully"
            return new_factory, message
        except Exception as e:
            message = f"Failed to add factory: {str(e)}"
            return None, message
        finally:
            if connection:
                connection.close()

    @staticmethod
    def check_if_factory_name_exists(name):
        try:
            cursor = FactoryCRUD.get_cursor()
            cursor.execute(CHECK_IF_FACTORY_NAME_EXISTS, (name, ))
            result = cursor.fetchone()
            return result[0] == 1
        except Exception as e:
            return False
        finally:
            cursor.connection.close()

    @staticmethod
    def delete_factory(ids):
        """Delete factories and associated employees from the database by their IDs."""
        connection = None
        try:
            cursor = FactoryCRUD.get_cursor()
            for id in ids:
                cursor.execute(DELETE_FACTORY_QUERY, (id,))
                cursor.execute(DELETE_EMPLOYEE_WITH_FACTORY_QUERY, (id,))
                connection = cursor.connection
            connection.commit()
            message = "Factories and associated employees deleted successfully"
            return message
        except Exception as e:
            message = f"Failed to delete factories: {str(e)}"
            return message
        finally:
            if connection:
                connection.close()

    @staticmethod
    def get_employee_count(factory_id):
        """Get the count of employees for a specific factory."""
        connection = None
        try:
            cursor = FactoryCRUD.get_cursor()
            cursor.execute(SELECT_EMPLOYEE_COUNT, (factory_id,))
            connection = cursor.connection
            row = cursor.fetchone()
            employee_count = row[0] if row else 0
            message = "Employee count retrieved successfully"
            return employee_count, message
        except Exception as e:
            message = f"Failed to retrieve employee count: {str(e)}"
            return 0, message
        finally:
            if connection:
                connection.close()