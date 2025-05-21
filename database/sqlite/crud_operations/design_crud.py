# database/crud_operations/factory_crud.py

from .crud_base import CRUDBase
from datetime import datetime
import json

SELECT_DESIGN_QUERY = "SELECT * FROM design ORDER BY created_date ASC"
SELECT_DESIGN_ATTRIBUTE_BY_DESIGN_ID_QUERY = "SELECT * FROM attribute WHERE design_id = ? ORDER BY created_date ASC"

ADD_NEW_DESIGN_QUERY = "INSERT INTO design (name, created_date) VALUES (?, ?)"
ADD_NEW_DESIGN_ATTRIBUTE_QUERY = "INSERT INTO attribute (name, price, design_id, created_date) VALUES (?, ?, ?, ?)"

UPDATE_DESIGN_QUERY = "UPDATE design SET name = ? WHERE id = ?"

DELETE_DESIGN_QUERY = "DELETE FROM design WHERE id = ?"
DELETE_DESIGN_ATTRIBUTE_QUERY = "DELETE FROM attribute WHERE id = ?"

CHECK_IF_DESIGN_NAME_EXISTS = "SELECT EXISTS (SELECT 1 FROM design WHERE name = ?)"

class DesignCRUD(CRUDBase):
    @staticmethod
    def get_design():
        """Retrieve all designs from the database."""
        try:
            cursor = DesignCRUD.get_cursor()
            cursor.execute(SELECT_DESIGN_QUERY)
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return results, "Designs retrieved successfully."

        except Exception as e:
            return None, f"Error retrieving designs: {str(e)}"
        finally:
            cursor.connection.close()


    @staticmethod
    def add_new_design(name):
        """Add a new design to the database."""
        try:
            created_date = datetime.now()
            cursor = DesignCRUD.get_cursor()
            cursor.execute(ADD_NEW_DESIGN_QUERY, (name, created_date,))
            design_id = cursor.lastrowid
            cursor.connection.commit()
            return {"id": design_id, "name": name, "created_date": created_date}, f"Design '{name}' added successfully."
        except Exception as e:
            return None, f"Error adding design: {str(e)}"
        finally:
            cursor.connection.close()

    @staticmethod
    def update_design(design_id, new_name):
        """Add a new design to the database."""
        try:
            cursor = DesignCRUD.get_cursor()
            cursor.execute(UPDATE_DESIGN_QUERY, (new_name, design_id,))
            cursor.connection.commit()
            return {"id": design_id, "name": new_name}, f"Design renamed to '{new_name}' successfully."
        except Exception as e:
            return None, f"Error renaming design: {str(e)}"
        finally:
            cursor.connection.close()

    @staticmethod
    def check_if_design_name_exists(name, id=None):
        try:
            cursor = DesignCRUD.get_cursor()
            if id is None:
                cursor.execute("SELECT EXISTS (SELECT 1 FROM design WHERE name = ?)", (name,))
            else:
                cursor.execute("SELECT EXISTS (SELECT 1 FROM design WHERE name = ? AND id != ?)", (name, id))
            return cursor.fetchone()[0] == 1
        except Exception as e:
            return False
        finally:
            cursor.connection.close()

    @staticmethod
    def delete_design(ids):
        """Delete specified designs and their attributes from the database."""
        try:
            cursor = DesignCRUD.get_cursor()
            for id in ids:
                cursor.execute(DELETE_DESIGN_QUERY, (id,))
                cursor.execute(DELETE_DESIGN_ATTRIBUTE_QUERY, (id,))
            cursor.connection.commit()
            return "Design(s) deleted successfully."
        except Exception as e:
            return f"Error deleting design(s): {str(e)}"
        finally:
            cursor.connection.close()

    @staticmethod
    def get_design_attribute(design_id):
        """Retrieve attributes for a specified design."""
        try:
            cursor = DesignCRUD.get_cursor()
            cursor.execute(SELECT_DESIGN_ATTRIBUTE_BY_DESIGN_ID_QUERY, (design_id,))
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return results, "Design attributes retrieved successfully."
        except Exception as e:
            return None, f"Error retrieving design attributes: {str(e)}"
        finally:
            cursor.connection.close()

    @staticmethod
    def add_new_attribute(design_id, name, price):
        """Add a new attribute to a specified design."""
        try:
            created_date = datetime.now()
            cursor = DesignCRUD.get_cursor()
            cursor.execute(ADD_NEW_DESIGN_ATTRIBUTE_QUERY, (name, price, design_id, created_date))
            attribute_id = cursor.lastrowid
            cursor.connection.commit()
            return {
                "id": attribute_id,
                "design_id": design_id,
                "name": name,
                "price": price,
                "created_date": created_date
            }, f"Attribute '{name}' added successfully."
        except Exception as e:
            return None, f"Error adding attribute: {str(e)}"
        finally:
            cursor.connection.close()

    @staticmethod
    def check_if_design_attribute_name_exists(name, design_id, id=None):
        try:
            cursor = DesignCRUD.get_cursor()
            if id is None:
                cursor.execute("SELECT EXISTS (SELECT 1 FROM attribute WHERE name = ? AND design_id = ?)", (name, design_id, ))
            else:
                cursor.execute("SELECT EXISTS (SELECT 1 FROM attribute WHERE name = ? AND id != ? AND design_id = ?)", (name, id, design_id, ))
            return cursor.fetchone()[0] == 1
        except Exception as e:
            return False
        finally:
            cursor.connection.close()

    @staticmethod
    def delete_attribute(ids):
        """Delete specified attributes from the database."""
        try:
            cursor = DesignCRUD.get_cursor()
            for id in ids:
                cursor.execute(DELETE_DESIGN_ATTRIBUTE_QUERY, (id,))
            cursor.connection.commit()
            return "Attribute(s) deleted successfully."
        except Exception as e:
            return f"Error deleting attribute(s): {str(e)}"
        finally:
            cursor.connection.close()

    @staticmethod
    def update_attribute(attribute_id, new_name, new_price):
        try:
            cursor = DesignCRUD.get_cursor()
            cursor.execute("UPDATE attribute SET name = ?, price = ? WHERE id = ?", (new_name, new_price, attribute_id))
            cursor.connection.commit()
            return {
                "id": attribute_id,
                "name": new_name,
                "price": new_price
            }, f"Attribute '{new_name}' updated successfully."
        except Exception as e:
            return None, f"Error updating attribute: {str(e)}"
        finally:
            cursor.connection.close()
