import tkinter as tk
from tkinter import ttk

class BaseForm:
    def __init__(self, root, noti):
        self.root = root
        self.noti = noti
        self.form_base = tk.Toplevel(self.root)

        # Make form_base appear centered relative to root
        self.center_form_base()

        self.form_base.transient(self.root)
        self.form_base.grab_set()

    def center_form_base(self):
        """Center the form_base window over the root window."""
        self.form_base.update_idletasks()  # Update geometry to get the proper dimensions

        # Get root window position and dimensions
        root_x = self.root.winfo_x()
        root_y = self.root.winfo_y()
        root_width = self.root.winfo_width()
        root_height = self.root.winfo_height()

        # Get form_base window dimensions
        form_base_width = self.form_base.winfo_width()
        form_base_height = self.form_base.winfo_height()

        # Calculate the center position
        x = root_x + (root_width // 2) - (form_base_width // 2)
        y = root_y + (root_height // 2) - (form_base_height // 2)

        # Set form_base position
        self.form_base.geometry(f"+{x}+{y}")