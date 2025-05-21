from tkinter import ttk

from .base_form import BaseForm

from tkinter import messagebox

from database.sqlite.crud_operations.factory_crud import FactoryCRUD

class NewFactoryForm(BaseForm):
    def __init__(self, root, noti):
        super().__init__(root, noti)

        self.form_base.title("Add new factory")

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

    def submit(self):
        """Handle form submission."""
        name = self.name_entry.get()

        already_existed = FactoryCRUD.check_if_factory_name_exists(name)

        if already_existed:
            messagebox.showwarning("Confirmation", "Factory name already exists.")
            return

        new_factory, message = FactoryCRUD.add_factory(name=str(name))

        if new_factory:
            self.noti.show(message)
            self.form_base.destroy()