from .crud_base import CRUDBase
from .design_crud import SELECT_DESIGN_ATTRIBUTE_BY_DESIGN_ID_QUERY
from .employee_crud import SELECT_EMPLOYEE_BY_FACTORY_ID_QUERY
from .factory_crud import SELECT_FACTORY_BY_ID_QUERY
from datetime import datetime

# SQL Queries
ADD_NEW_WORKPACK_QUERY = "INSERT INTO workpack (pack_number, design_id, design_name, factory_id, factory_name, day, month, year, created_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
SELECT_WORKPACK_QUERY = "SELECT * FROM workpack ORDER BY pack_number ASC"
SELECT_WORKPACK_BY_ID_QUERY = "SELECT * FROM workpack WHERE id = ? ORDER BY pack_number ASC"
SELECT_WORKPACK_BY_MONTH_AND_YEAR_AND_FACTORY_ID_QUERY = "SELECT * FROM workpack WHERE month = ? AND year = ? AND factory_id = ? ORDER BY pack_number ASC"
SELECT_DISTINCT_YEARS_QUERY = "SELECT DISTINCT year FROM workpack WHERE factory_name = ? ORDER BY year ASC"
SELECT_DISTINCT_MONTHS_QUERY = "SELECT DISTINCT month FROM workpack WHERE factory_name = ? AND year = ? ORDER BY month ASC"
SELECT_DISTINCT_FACTORY_QUERY = "SELECT DISTINCT factory_id, factory_name FROM workpack ORDER BY factory_name ASC"

DELETE_WORKPACK_QUERY = "DELETE FROM workpack WHERE id = ?"

SELECT_WORKPACK_RECORD_QUERY = "SELECT * FROM workpack_record WHERE workpack_id = ?"
ADD_NEW_RECORD_QUERY = "INSERT INTO workpack_record (workpack_id, employee_id, employee_name, emp_number, design_attribute_id, design_attribute_name, design_attribute_price, quantity, created_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
DELETE_RECORDS_BY_WORKPACK_ID_QUERY = "DELETE FROM workpack_record WHERE workpack_id = ?"
DELETE_RECORDS_BY_ID = "DELETE FROM workpack_record WHERE id = ?"

UPDATE_QUANTITY_QUERY = "UPDATE workpack_record SET quantity = ? WHERE id = ?"
UPDATE_DESIGN_NAME_QUERY = "UPDATE workpack SET design_name = ? WHERE id = ?"
UPDATE_FACTORY_NAME_QUERY = "UPDATE workpack SET factory_name = ? WHERE id = ?"

class WorkpackCRUD(CRUDBase):
    @staticmethod
    def get_workpack():
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute(SELECT_WORKPACK_QUERY)
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return results, "Workpacks retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_distinct_years(factory_name):
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute(SELECT_DISTINCT_YEARS_QUERY, (factory_name,))
            years = [row[0] for row in cursor.fetchall()]
            return years, "Distinct years retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_distinct_months(factory_name, year):
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute(SELECT_DISTINCT_MONTHS_QUERY, (factory_name, year, ))
            months = [row[0] for row in cursor.fetchall()]
            return months, "Distinct months retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_distinct_factory_name():
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute(SELECT_DISTINCT_FACTORY_QUERY)
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return results, "Distinct factory id(s) retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_workpack_for_excel(factory_id, year, month):
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute(SELECT_WORKPACK_BY_MONTH_AND_YEAR_AND_FACTORY_ID_QUERY, (month, year, factory_id))
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return results, "Workpacks retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_workpack_by_design_id(design_ids):
        try:
            cursor = WorkpackCRUD.get_cursor()

            if design_ids:
                # Dynamically generate placeholders for the IN clause
                placeholders = ",".join("?" for _ in design_ids)
                query = f"SELECT * FROM workpack WHERE design_id IN ({placeholders}) ORDER BY created_date ASC"

                # Execute the query with the design_ids
                cursor.execute(query, design_ids)
            else:
                # Return an empty result set if no IDs are provided
                query = "SELECT * FROM workpack WHERE 0"
                cursor.execute(query)

            # Fetch results and convert to list of dictionaries
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]

            return results, "Workpacks retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_workpack_by_factory_id(factory_ids):
        try:
            cursor = WorkpackCRUD.get_cursor()

            if factory_ids:
                # Dynamically generate placeholders for the IN clause
                placeholders = ",".join("?" for _ in factory_ids)
                query = f"SELECT * FROM workpack WHERE factory_id IN ({placeholders}) ORDER BY created_date ASC"

                # Execute the query with the factory_ids
                cursor.execute(query, factory_ids)
            else:
                # Return an empty result set if no IDs are provided
                query = "SELECT * FROM workpack WHERE 0"
                cursor.execute(query)

            # Fetch results and convert to list of dictionaries
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]

            return results, "Workpacks retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def update_design_name(workpacks):
        try:
            if workpacks:
                cursor = WorkpackCRUD.get_cursor()
                for workpack in workpacks:
                    cursor.execute(UPDATE_DESIGN_NAME_QUERY, (workpack['design_name'], workpack['id']))
                cursor.connection.commit()
                return "Design name updated successfully."
        except Exception as e:
            return str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def update_factory_name(workpacks):
        try:
            if workpacks:
                cursor = WorkpackCRUD.get_cursor()
                for workpack in workpacks:
                    cursor.execute(UPDATE_FACTORY_NAME_QUERY, (workpack['factory_name'], workpack['id']))
                cursor.connection.commit()
                return "Factory name updated successfully."
        except Exception as e:
            return str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def add_workpack(design_id, design_name, factory_id, factory_name, day, month, year):
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute(SELECT_WORKPACK_BY_MONTH_AND_YEAR_AND_FACTORY_ID_QUERY, (month, year, factory_id))
            related_packs = [dict(zip([desc[0] for desc in cursor.description], row)) for row in cursor.fetchall()]
            latest_pack_number = max((pack['pack_number'] for pack in related_packs), default=0) + 1
            created_date = datetime.now()

            cursor.execute(ADD_NEW_WORKPACK_QUERY, (latest_pack_number, design_id, design_name, factory_id, factory_name, day, month, year, created_date))
            workpack_id = cursor.lastrowid

            cursor.execute(SELECT_DESIGN_ATTRIBUTE_BY_DESIGN_ID_QUERY, (design_id,))
            design_attributes = [dict(zip([desc[0] for desc in cursor.description], row)) for row in cursor.fetchall()]

            cursor.execute(SELECT_EMPLOYEE_BY_FACTORY_ID_QUERY, (factory_id,))
            employees = [dict(zip([desc[0] for desc in cursor.description], row)) for row in cursor.fetchall()]

            for attribute in design_attributes:
                for employee in employees:
                    cursor.execute(ADD_NEW_RECORD_QUERY, (workpack_id, employee['id'], employee['name'], employee['emp_number'], attribute['id'], attribute['name'], attribute['price'], 0, created_date))

            cursor.connection.commit()
            return {"id": workpack_id, "design_id": design_id, "design_name": design_name, "factory_id": factory_id, "factory_name": factory_name, "day": day, "month": month, "year": year, "created_date": created_date}, "Workpack added successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_workpack_record(workpack_id):
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute(SELECT_WORKPACK_RECORD_QUERY, (workpack_id,))
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return results, "Records retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_records_by_employee_id(employee_ids):
        try:
            cursor = WorkpackCRUD.get_cursor()

            if employee_ids:
                # Dynamically generate placeholders for the IN clause
                placeholders = ",".join("?" for _ in employee_ids)
                query = f"SELECT * FROM workpack_record WHERE employee_id IN ({placeholders}) ORDER BY created_date ASC"

                # Execute the query with the employee_ids
                cursor.execute(query, employee_ids)
            else:
                # Return an empty result set if no IDs are provided
                query = "SELECT * FROM workpack_record WHERE 0"
                cursor.execute(query)

            # Fetch results and convert to list of dictionaries
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]

            return results, "Records retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def update_quantity_in_workpack_record(record_id, quantity):
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute(UPDATE_QUANTITY_QUERY, (quantity, record_id))
            cursor.connection.commit()
            return "Quantity updated successfully."
        except Exception as e:
            return str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def delete_record(ids):
        try:
            cursor = WorkpackCRUD.get_cursor()
            for id in ids:
                cursor.execute(DELETE_RECORDS_BY_ID, (id,))
            cursor.connection.commit()
            return "Workpacks records deleted successfully."
        except Exception as e:
            return str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def delete_workpack(ids):
        try:
            cursor = WorkpackCRUD.get_cursor()

            query = "SELECT DISTINCT month, year, factory_id FROM workpack WHERE id IN ({})".format(','.join('?' * len(ids)))
            cursor.execute(query, ids)

            distinct_month_year_factory_id = [dict(zip([desc[0] for desc in cursor.description], row)) for row in cursor.fetchall()]

            for id in ids:
                cursor.execute(DELETE_WORKPACK_QUERY, (id,))
                cursor.execute(DELETE_RECORDS_BY_WORKPACK_ID_QUERY, (id,))

            for month_year_factoryid in distinct_month_year_factory_id:
                cursor.execute(SELECT_WORKPACK_BY_MONTH_AND_YEAR_AND_FACTORY_ID_QUERY, (month_year_factoryid['month'], month_year_factoryid['year'], month_year_factoryid['factory_id']))
                related_packs = [dict(zip([desc[0] for desc in cursor.description], row)) for row in cursor.fetchall()]

                if related_packs:
                    for index, pack in enumerate(related_packs):
                        pack_number = index + 1
                        cursor.execute("UPDATE workpack SET pack_number = ? WHERE id = ? AND pack_number <> ?", (pack_number, pack['id'], pack_number))
            
            cursor.connection.commit()

            return "Workpacks and records deleted and pack numbers rearranged successfully."
        except Exception as e:
            return str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def update_employee_name_in_record(records):
        try:
            cursor = WorkpackCRUD.get_cursor()
            if records:
                for record in records:
                    cursor.execute("UPDATE workpack_record SET employee_name = ? WHERE id = ?", (record['employee_name'], record['id']))
            cursor.connection.commit()
            return "Employee name updated successfully."
        except Exception as e:
            return str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_workpack_by_id(id):
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute(SELECT_WORKPACK_BY_ID_QUERY, (id,))
            row = cursor.fetchone()
            if row:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, row)), "Workpack retrieved successfully."
            return None, "No workpack found with the specified ID."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def get_all_pack_number(factory_id, month, year):
        try:
            cursor = WorkpackCRUD.get_cursor()
            cursor.execute("SELECT id, pack_number FROM workpack WHERE factory_id = ? AND month = ? AND year = ? ORDER BY pack_number ASC", (factory_id, month, year))
            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return results, "Pack numbers retrieved successfully."
        except Exception as e:
            return None, str(e)
        finally:
            cursor.connection.close()

    @staticmethod
    def move_workpack(current_pack_number, new_pack_number, month, year, factory_id):
        try:
            cursor = WorkpackCRUD.get_cursor()

            temp_pack_number = -1
            cursor.execute("""
                UPDATE workpack
                SET pack_number = ?
                WHERE pack_number = ? AND month = ? AND year = ? AND factory_id = ?
            """, (temp_pack_number, current_pack_number, month, year, factory_id))

            if current_pack_number < new_pack_number:
                cursor.execute("""
                    UPDATE workpack
                    SET pack_number = pack_number - 1
                    WHERE pack_number > ? AND pack_number <= ? AND month = ? AND year = ? AND factory_id = ?
                """, (current_pack_number, new_pack_number, month, year, factory_id))
            else:
                cursor.execute("""
                    UPDATE workpack
                    SET pack_number = pack_number + 1
                    WHERE pack_number >= ? AND pack_number < ? AND month = ? AND year = ? AND factory_id = ?
                """, (new_pack_number, current_pack_number, month, year, factory_id))

            cursor.execute("""
                UPDATE workpack
                SET pack_number = ?
                WHERE pack_number = ? AND month = ? AND year = ? AND factory_id = ?
            """, (new_pack_number, temp_pack_number, month, year, factory_id))

            cursor.connection.commit()
            return "Workpack moved successfully."
        except Exception as e:
            return str(e)
        finally:
            cursor.connection.close()
