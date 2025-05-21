from tkinter import ttk

from .base_form import BaseForm

from tkinter import messagebox

from database.sqlite.crud_operations.design_crud import DesignCRUD

class NewDesignAttributeForm(BaseForm):
    def __init__(self, root, noti, design_id=None, prefilled=None):
        super().__init__(root, noti)
        self.design_id = design_id
        self.prefilled = prefilled
        self.form_base.title("Add new attribute")

        # Create main frame for the form
        self.frame = ttk.Frame(self.form_base, padding="10")
        self.frame.grid(row=0, column=0, sticky="nsew")

        # Label for the 'Name' field
        self.name_label = ttk.Label(self.frame, text="Name:")
        self.name_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")

        # Entry box for the 'Name' field
        self.name_entry = ttk.Entry(self.frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=10, pady=5)

        # Label for the 'Name' field
        self.price_label = ttk.Label(self.frame, text="Price:")
        self.price_label.grid(row=1, column=0, padx=(0, 10), pady=5, sticky="w")

        # Entry box for the 'Name' field
        self.price_entry = ttk.Entry(self.frame, width=30)
        self.price_entry.grid(row=1, column=1, padx=10, pady=5)

        # Submit button
        self.submit_button = ttk.Button(self.frame, text="Submit", command=self.submit)
        self.submit_button.grid(row=2, column=0, columnspan=2, pady=10)

        if prefilled is not None:
            self.name_entry.insert(0, prefilled['name'])
            self.price_entry.insert(0, prefilled['price'])

    def submit(self):
        """Handle form submission."""
        name = self.name_entry.get()
        price = self.price_entry.get()

        if not name or not price:
            messagebox.showerror("Error", "Name or price cannot be empty.")
            return
        
        if DesignCRUD.check_if_design_attribute_name_exists(name=name, design_id=self.design_id, id=self.prefilled['id'] if self.prefilled is not None else None):
            messagebox.showerror("Error", "Attribute name already exists.")
            return

        try:
            price = float(price)
        except ValueError:
            messagebox.showerror("Error", "Price must be a number.")
            return
        
        try:
            if self.prefilled is not None:
                if name == self.prefilled['name'] and price == self.prefilled['price']:
                    self.form_base.destroy()
                    return
                new_attribute, message = DesignCRUD.update_attribute(attribute_id=self.prefilled['id'], new_name=name, new_price=price)
            else:
                new_attribute, message = DesignCRUD.add_new_attribute(name=str(name), price=price, design_id=self.design_id)

            if new_attribute:
                self.form_base.destroy()

            self.noti.show(message)
        except Exception as e:
            messagebox.showerror("Error", str(e))
                
        '''new_attribute, message = DesignCRUD.add_new_attribute(name=name, price=price, design_id=self.design_id)
        self.noti.show(message)
        
        if new_attribute:
            self.form_base.destroy()'''