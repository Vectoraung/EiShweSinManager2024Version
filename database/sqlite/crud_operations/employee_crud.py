from .crud_base import CRUDBase
from datetime import datetime

SELECT_EMPLOYEE_QUERY = "SELECT employee.*, factory.name AS factory_name FROM employee JOIN factory ON employee.factory_id = factory.id ORDER BY emp_number ASC"
SELECT_EMPLOYEE_BY_ID_QUERY = "SELECT employee.*, factory.name AS factory_name FROM employee JOIN factory ON employee.factory_id = factory.id WHERE employee.id = ?"
SELECT_EMPLOYEE_BY_FACTORY_ID_QUERY = "SELECT * FROM employee WHERE factory_id = ? ORDER BY emp_number ASC"
DELETE_EMPLOYEE_QUERY = "DELETE FROM employee WHERE id = ?"
ADD_NEW_EMPLOYEE_QUERY = "INSERT INTO employee (name, factory_id, created_date) VALUES (?, ?, ?)"
CHECK_IF_EMPLOYEE_NAME_EXISTS = "SELECT EXISTS (SELECT 1 FROM employee WHERE name = ? AND factory_id = ?)"

class EmployeeCRUD(CRUDBase):
    @staticmethod
    def get_employee():
        """Retrieve all employees from the database."""
        connection = None
        try:
            cursor = EmployeeCRUD.get_cursor()
            cursor.execute(SELECT_EMPLOYEE_QUERY)
            connection = cursor.connection
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            message = "Employees retrieved successfully"
            return results, message
        except Exception as e:
            message = f"Failed to retrieve employees: {str(e)}"
            return [], message
        finally:
            if connection:
                connection.close()

    @staticmethod
    def get_employee_by_id(id):
        """Retrieve an employee by ID from the database."""
        connection = None
        try:
            cursor = EmployeeCRUD.get_cursor()
            cursor.execute(SELECT_EMPLOYEE_BY_ID_QUERY, (id,))
            connection = cursor.connection
            row = cursor.fetchone()
            if row is None:
                return None, "Employee not found"
            columns = [desc[0] for desc in cursor.description]
            employee_data = dict(zip(columns, row))
            message = "Employee retrieved successfully"
            return employee_data, message
        except Exception as e:
            message = f"Failed to retrieve employee by ID: {str(e)}"
            return None, message
        finally:
            if connection:
                connection.close()

    @staticmethod
    def get_employee_by_factory_id(factory_id):
        """Retrieve employees by factory ID from the database."""
        connection = None
        try:
            cursor = EmployeeCRUD.get_cursor()
            cursor.execute(SELECT_EMPLOYEE_BY_FACTORY_ID_QUERY, (factory_id,))
            connection = cursor.connection
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            message = "Employees by factory ID retrieved successfully"
            return results, message
        except Exception as e:
            message = f"Failed to retrieve employees by factory ID: {str(e)}"
            return [], message
        finally:
            if connection:
                connection.close()

    @staticmethod
    def add_new_employee(name, factory_id):
        """Add a new employee to the database and assign the latest emp_number."""
        connection = None
        try:
            created_date = datetime.now()
            cursor = EmployeeCRUD.get_cursor()

            # 1. Add the new employee to the database
            cursor.execute("""
                INSERT INTO employee (name, factory_id, created_date)
                VALUES (?, ?, ?);
            """, (name, factory_id, created_date))

            # 2. Get the latest emp_number for the factory_id (ordered by created_date)
            cursor.execute("""
                SELECT MAX(emp_number) FROM employee WHERE factory_id = ?;
            """, (factory_id,))
            latest_emp_number = cursor.fetchone()[0]

            # 3. If there is no existing emp_number, start with 1
            if latest_emp_number is None:
                latest_emp_number = 0

            new_emp_number = latest_emp_number + 1

            # 4. Update the emp_number for the newly added employee
            new_employee_id = cursor.lastrowid
            cursor.execute("""
                UPDATE employee
                SET emp_number = ?
                WHERE id = ?;
            """, (new_emp_number, new_employee_id))

            # Commit changes
            connection = cursor.connection
            connection.commit()

            # Prepare the new employee data
            new_employee = {
                "id": new_employee_id,
                "name": name,
                "factory_id": factory_id,
                "created_date": created_date,
                "emp_number": new_emp_number
            }
            message = "Employee added successfully"
            return new_employee, message
        except Exception as e:
            message = f"Failed to add new employee: {str(e)}"
            return None, message
        finally:
            if connection:
                connection.close()

    @staticmethod
    def check_if_employee_name_exists(name, factory_id):
        try:
            cursor = EmployeeCRUD.get_cursor()
            cursor.execute(CHECK_IF_EMPLOYEE_NAME_EXISTS, (name, factory_id))
            result = cursor.fetchone()
            return result[0] == 1
        except Exception as e:
            return False
        finally:
            cursor.connection.close()

    @staticmethod
    def delete_employee(ids):
        """Delete employees from the database by their IDs and update emp_number."""
        connection = None
        try:
            cursor = EmployeeCRUD.get_cursor()

            # 1. Delete the employees by their IDs
            for id in ids:
                cursor.execute("DELETE FROM employee WHERE id = ?", (id,))
            
            # 2. Update emp_number for remaining employees based on factory_id and emp_number
            cursor.execute("""
                SELECT id, factory_id, emp_number FROM employee ORDER BY factory_id, emp_number;
            """)
            employees = cursor.fetchall()

            current_factory_id = None
            emp_number = 1

            # 3. Update emp_number for remaining employees after deletion
            for employee in employees:
                employee_id, factory_id, _ = employee

                if factory_id != current_factory_id:
                    current_factory_id = factory_id
                    emp_number = 1  # Reset emp_number for new factory_id

                cursor.execute("UPDATE employee SET emp_number = ? WHERE id = ?", (emp_number, employee_id))
                emp_number += 1

            # Commit the changes
            connection = cursor.connection
            connection.commit()
            message = "Employees deleted and emp_number updated successfully"
            return message
        except Exception as e:
            message = f"Failed to delete employees and update emp_number: {str(e)}"
            return message
        finally:
            if connection:
                connection.close()

    @staticmethod
    def change_employee_number(employee_number, new_employee_number, factory_id):
        try:
            cursor = EmployeeCRUD.get_cursor()

            temp_emp_number = -1
            cursor.execute("""
                UPDATE employee
                SET emp_number = ?
                WHERE emp_number = ? AND factory_id = ?
            """, (temp_emp_number, employee_number, factory_id))

            if employee_number < new_employee_number:
                cursor.execute("""
                    UPDATE employee
                    SET emp_number = emp_number - 1
                    WHERE emp_number > ? AND emp_number <= ? AND factory_id = ?
                """, (employee_number, new_employee_number, factory_id))
            else:
                cursor.execute("""
                    UPDATE employee
                    SET emp_number = emp_number + 1
                    WHERE emp_number >= ? AND emp_number < ? AND factory_id = ?
                """, (new_employee_number, employee_number, factory_id))

            cursor.execute("""
                UPDATE employee
                SET emp_number = ?
                WHERE emp_number = ? AND factory_id = ?
            """, (new_employee_number, temp_emp_number, factory_id))

            cursor.connection.commit()
            return "Employee number changed successfully."
        except Exception as e:
            return str(e)
        finally:
            cursor.connection.close()