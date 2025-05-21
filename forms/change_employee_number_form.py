import tkinter as tk
from tkinter import ttk

from .base_form import BaseForm

from database.sqlite.crud_operations.employee_crud import EmployeeCRUD
from database.sqlite.crud_operations.workpack_crud import WorkpackCRUD

class ChangeEmployeeNumberForm(BaseForm):
    def __init__(self, root, selected_employee_id, noti):
        super().__init__(root, noti)

        self.form_base.title("Change employee number")

        self.selected_employee, _ = EmployeeCRUD.get_employee_by_id(selected_employee_id)
        self.all_employee, _ = EmployeeCRUD.get_employee_by_factory_id(factory_id= self.selected_employee['factory_id'])

        # Create main frame for the form
        frame = ttk.Frame(self.form_base, padding="10")
        frame.grid(row=0, column=0, sticky="nsew")

        self.listbox = tk.Listbox(frame, selectmode=tk.SINGLE, height=10, width=20)
        self.listbox.grid(row=1, column=0, pady=10)
        employee_names = [pack['name'] for pack in self.all_employee]
        for name in employee_names:
            self.listbox.insert(tk.END, name)

        # Submit button
        self.submit_button = ttk.Button(frame, text="move now", command=self.submit)
        self.submit_button.grid(row=2, column=0, pady=10)

    def submit(self):        
        target_employee_number = self.all_employee[self.listbox.curselection()[0]]['emp_number']
        message = EmployeeCRUD.change_employee_number(employee_number=self.selected_employee['emp_number'], new_employee_number=target_employee_number, factory_id=self.selected_employee['factory_id'])
        
        self.noti.show(message)
        
        self.form_base.destroy()