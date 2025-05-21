import tkinter as tk
from tkinter import ttk

from .base_form import BaseForm

from tkinter import messagebox

from database.sqlite.crud_operations.design_crud import DesignCRUD

class NewDesignForm(BaseForm):
    def __init__(self, root, noti, prefilled=None):
        super().__init__(root, noti)

        self.form_base.title("Add new design")

        self.prefilled = prefilled

        # Create main frame for the form
        self.frame = ttk.Frame(self.form_base, padding="10")
        self.frame.grid(row=0, column=0, sticky="nsew")

        # Label for the 'Name' field
        self.name_label = ttk.Label(self.frame, text="Name:")
        self.name_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")

        # Entry box for the 'Name' field
        self.name_entry = ttk.Entry(self.frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=10, pady=5)

        # Submit button
        self.submit_button = ttk.Button(self.frame, text="Submit", command=self.submit)
        self.submit_button.grid(row=1, column=0, columnspan=2, pady=10)

        if prefilled is not None:
            self.name_entry.insert(0, prefilled['name'])

    def submit(self):
        """Handle form submission."""
        name = self.name_entry.get()
        
        if not name:
            messagebox.showerror("Error", "Design name cannot be empty.")
            return
        
        if DesignCRUD.check_if_design_name_exists(name=name, id=self.prefilled['id'] if self.prefilled is not None else None):
            messagebox.showerror("Error", "Design name already exists.")
            return
        
        try:
            if self.prefilled is not None:
                if name == self.prefilled['name']:
                    self.form_base.destroy()
                    return
                new_design, message = DesignCRUD.update_design(design_id=self.prefilled['id'], new_name=name)
            else:
                new_design, message = DesignCRUD.add_new_design(name=str(name))

            if new_design:
                self.form_base.destroy()

            messagebox.showinfo("Success", message)
        except Exception as e:
            messagebox.showerror("Error", str(e))