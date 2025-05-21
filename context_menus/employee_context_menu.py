from .base_context import ContextMenu

from database.sqlite.crud_operations.employee_crud import EmployeeCRUD
from database.sqlite.crud_operations.workpack_crud import WorkpackCRUD

from forms.change_employee_number_form import ChangeEmployeeNumberForm

class EmployeeContextMenu(ContextMenu):
    def __init__(self, root, noti, middle_panel):
        super().__init__(root, noti, middle_panel)

        self.add_menu(label="delete", command=self.delete_employee, single_select_show=True, multiple_select_show=True)
        self.add_menu(label="change employee order", command=self.open_change_employee_number_form, single_select_show=True, multiple_select_show=False)
        self.add_menu(label="copy employee name", command=self.copy_to_clipboard_name, single_select_show=True, multiple_select_show=False)

    def delete_employee(self):
        confirm = self.confirm_action("Are you sure you want to delete the employee?")
        if confirm:
            message = EmployeeCRUD.delete_employee(self.selected)
            self.noti.show(message)

            self.delete_records_from_related_workpacks()

    def delete_records_from_related_workpacks(self):
        related_records, _ = WorkpackCRUD.get_records_by_employee_id(self.selected)

        if related_records:
            confirm = self.confirm_action("Employee(s) has/have records in some workpacks. Do you want to delete them as well?")
            if confirm:
                message = WorkpackCRUD.delete_record(ids=[record['id'] for record in related_records])
                self.noti.show(message)
            else:
                for record in related_records:
                    record['employee_name'] = f"{record['employee_name']} (deleted)"

                WorkpackCRUD.update_employee_name_in_record(records=related_records)

    def open_change_employee_number_form(self):
        selected_id = self.selected[0]

        ChangeEmployeeNumberForm(self.root, selected_id, self.noti)