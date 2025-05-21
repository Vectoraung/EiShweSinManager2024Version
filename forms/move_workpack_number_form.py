import tkinter as tk
from tkinter import ttk

from .base_form import BaseForm

from database.sqlite.crud_operations.workpack_crud import WorkpackCRUD

class ChangeWorkpackNumberForm(BaseForm):
    def __init__(self, root, selected_pack_id, noti):
        super().__init__(root, noti)

        self.form_base.title("Change workpack number")

        self.selected_pack, _ = WorkpackCRUD.get_workpack_by_id(selected_pack_id)
        self.all_pack_number, _ = WorkpackCRUD.get_all_pack_number(factory_id= self.selected_pack['factory_id'],month=self.selected_pack['month'], year=self.selected_pack['year'])

        # Create main frame for the form
        frame = ttk.Frame(self.form_base, padding="10")
        frame.grid(row=0, column=0, sticky="nsew")

        self.listbox = tk.Listbox(frame, selectmode=tk.SINGLE, height=5)
        self.listbox.grid(row=1, column=0, pady=10)
        pack_numbers = [pack['pack_number'] for pack in self.all_pack_number]
        for pack_number in pack_numbers:
            self.listbox.insert(tk.END, pack_number)

        # Submit button
        self.submit_button = ttk.Button(frame, text="move now", command=self.submit)
        self.submit_button.grid(row=2, column=0, pady=10)

    def submit(self):
        target_pack_number = self.listbox.get(self.listbox.curselection())

        message = WorkpackCRUD.move_workpack(current_pack_number=self.selected_pack['pack_number'],
                                   new_pack_number=target_pack_number,
                                   month=self.selected_pack['month'],
                                   year=self.selected_pack['year'],
                                   factory_id=self.selected_pack['factory_id']
                                   )
        
        self.noti.show(message)
        
        self.form_base.destroy()