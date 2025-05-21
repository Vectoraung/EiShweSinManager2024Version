import tkinter as tk
from tkinter import ttk

from .base_form import BaseForm

from tkinter import messagebox

from database.sqlite.crud_operations.factory_crud import FactoryCRUD
from database.sqlite.crud_operations.employee_crud import EmployeeCRUD

class NewEmployeeForm(BaseForm):
    def __init__(self, root, noti):
        super().__init__(root, noti)

        self.form_base.title("Add new employee")

        # Create main frame for the form
        self.frame = ttk.Frame(self.form_base, padding="10")
        self.frame.grid(row=0, column=0, sticky="nsew")

        # Label for the 'Name' field
        self.name_label = ttk.Label(self.frame, text="Name:")
        self.name_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")

        # Entry box for the 'Name' field
        self.name_entry = ttk.Entry(self.frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=10, pady=5)

        # Label and Combobox (Dropdown) for selection
        self.option_label = ttk.Label(self.frame, text="Factory:")
        self.option_label.grid(row=1, column=0, padx=(0, 10), pady=5, sticky="w")

        self.dropdown = ttk.Combobox(self.frame,values=self.get_show_options() , state=(["readonly"]))
        self.dropdown.grid(row=1, column=1, padx=10, pady=5)

        # Submit button
        self.submit_button = ttk.Button(self.frame, text="Submit", command=self.submit)
        self.submit_button.grid(row=2, column=0, columnspan=2, pady=10)

    def get_show_options(self):
        self.factory_data, _ = FactoryCRUD.get_factory()
        return [factory["name"] for factory in self.factory_data]

    def submit(self):
        name = self.name_entry.get()
        selected_factory = self.factory_data[self.dropdown.current()]

        already_exists = EmployeeCRUD.check_if_employee_name_exists(name=name, factory_id=selected_factory["id"])

        if already_exists:
            messagebox.showwarning("Confirmation", "Employee name already exists.")
            return
        
        new_employee, message = EmployeeCRUD.add_new_employee(name=str(name), factory_id=selected_factory["id"])

        if new_employee:
            self.noti.show(message)
            self.form_base.destroy()
