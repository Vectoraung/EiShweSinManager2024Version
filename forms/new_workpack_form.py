import tkinter as tk
from tkinter import ttk
from tkcalendar import Calendar
from datetime import datetime

from .base_form import BaseForm

from database.sqlite.crud_operations.design_crud import DesignCRUD
from database.sqlite.crud_operations.workpack_crud import WorkpackCRUD
from database.sqlite.crud_operations.factory_crud import FactoryCRUD

class AddWorkpackForm(BaseForm):
    def __init__(self, root, noti):
        super().__init__(root, noti)

        self.form_base.title("Add new workpack")

        self.design_list, _ = DesignCRUD.get_design()
        self.factory_list, _ = FactoryCRUD.get_factory()

        self.design_names = [design['name'] for design in self.design_list]

        self.selected_design = None
        self.selected_date = None
        self.selected_factory = None
        self.is_filtered = False
        self.filterd_design_list = self.design_list
        
        self.information_frame = tk.Frame(self.form_base, bg="lightgray")
        self.design_list_frame = tk.Frame(self.form_base)
        self.factory_frame = tk.Frame(self.form_base)
        self.calender_frame = tk.Frame(self.form_base)
        self.buttons_fame = tk.Frame(self.form_base)

        # Add frames to the grid
        self.information_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.design_list_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10, rowspan=3)
        self.factory_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.calender_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)
        self.buttons_fame.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)

        # Configure row and column weights for expansion
        self.form_base.grid_rowconfigure(0, weight=1)
        self.form_base.grid_rowconfigure(1, weight=1)
        self.form_base.grid_rowconfigure(2, weight=1)
        self.form_base.grid_rowconfigure(3, weight=1)
        self.form_base.grid_columnconfigure(0, weight=1)
        self.form_base.grid_columnconfigure(1, weight=1)

        self.fill_design_list_frame()
        self.fill_calender_frame()
        self.fill_factory_frame()
        self.fill_buttons_frame()
        self.set_selected_information()

    def fill_buttons_frame(self):
        add_button = tk.Button(self.buttons_fame, text="Add", command=self.add_now)
        add_button.pack(side=tk.LEFT, padx=5)

        cancel_button = tk.Button(self.buttons_fame, text="Cancel", command=self.form_base.destroy)
        cancel_button.pack(side=tk.LEFT, padx=5)

    def fill_calender_frame(self):
        self.calendar = Calendar(self.calender_frame, selectmode="day", year=datetime.now().year, month=datetime.now().month, day=datetime.now().day)
        self.calendar.pack(side="top", anchor="w")
        self.calendar.config(font=("Arial", 9))  # Adjust font size

        self.calendar.bind("<<CalendarSelected>>", self.set_selected_date)

    def fill_factory_frame(self):
        factory_names = [factory['name'] for factory in self.factory_list]

        tk.Label(self.factory_frame, text="Select Factory:").pack(pady=10)
        self.factory_combobox = ttk.Combobox(self.factory_frame, values=factory_names, state="readonly")
        self.factory_combobox.bind("<<ComboboxSelected>>", self.set_selected_factory)
        self.factory_combobox.pack(fill="both", expand=True)
        
        self.factory_combobox.current(0)  # Select first factory as default

    def fill_design_list_frame(self):
        tk.Label(self.design_list_frame, text="Search design: ").pack(side="top", anchor="w", fill="x")
        self.search_entry = tk.Entry(self.design_list_frame)
        self.search_entry.pack(side="top", anchor="w", fill="x", pady=10)
        self.search_entry.bind('<KeyRelease>', self.filter_list)  # Bind search box key release

        self.design_listbox = tk.Listbox(self.design_list_frame, selectmode=tk.SINGLE)  # Change to tk.MULTIPLE for multiple selection
        #self.design_listbox = CustomListbox(self.design_list_frame,id="design_listbox", selectmode=tk.SINGLE)  # Change to tk.MULTIPLE for multiple selection
        self.design_listbox.pack(side=tk.LEFT, anchor="w", expand=True, fill="both")
        self.scrollbar = tk.Scrollbar(self.design_list_frame, orient=tk.VERTICAL, command=self.design_listbox.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.design_listbox.config(yscrollcommand=self.scrollbar.set)

        self.design_listbox.bind('<<ListboxSelect>>', self.get_selected_design_from_list)

        self.populate_design_listbox()

    def populate_design_listbox(self):
        # Clear the listbox
        self.design_listbox.delete(0, 'end')
        if self.is_filtered:
            for design in self.filterd_design_list:
                self.design_listbox.insert(tk.END, design['name'])
        else:
            for design in self.design_list:
                self.design_listbox.insert(tk.END, design['name'])

    def set_selected_information(self):
        [child.destroy() for child in self.information_frame.winfo_children()]

        selected_design_name = self.selected_design['name'] if self.selected_design is not None else "None"
        selected_factory_name = self.selected_factory['name'] if self.selected_factory is not None else "None"
        selected_date = self.selected_date if self.selected_date is not None else "None"

        design_name_label = tk.Label(self.information_frame, text="Design Name: "+selected_design_name, bg="red" if self.selected_design is None else "lightgray")
        design_name_label.pack(side="top", anchor="w", padx=5)

        factory_name_label = tk.Label(self.information_frame, text="Factory Name: "+selected_factory_name, bg="red" if self.selected_factory is None else "lightgray")
        factory_name_label.pack(side="top", anchor="w", padx=5)

        selected_date_label = tk.Label(self.information_frame, text="Date: "+selected_date, bg="red" if self.selected_date is None else "lightgray")
        selected_date_label.pack(side="top", anchor="w", padx=5)
        
    def filter_list(self, event):
        # Get the typed text from the search box
        typed_text = self.search_entry.get()

        # Filter the combobox values based on search text
        if typed_text == '':
            self.is_filtered = False
            self.populate_design_listbox()
        else:
            self.is_filtered = True
            self.filterd_design_list = [design for design in self.design_list if typed_text.lower() in design['name'].lower()]
            self.populate_design_listbox()

    def get_selected_design_from_list(self, event):
        #if event.widget.id == "design_listbox":
        
        selected_index = self.design_listbox.curselection()
        if selected_index:
            if self.is_filtered:
                self.set_selected_design(self.filterd_design_list[selected_index[0]])
            else:
                self.set_selected_design(self.design_list[selected_index[0]])

    def set_selected_date(self, event):
        self.selected_date = self.calendar.get_date()
        self.set_selected_information()

    def set_selected_design(self, design):
        self.selected_design = design
        self.set_selected_information()

    def set_selected_factory(self, event):
        selected_index = self.factory_combobox.current()  # Get index of selected factory
        self.selected_factory = self.factory_list[selected_index]  # Use index to get the ID from factory_list

        self.set_selected_information()

    def add_now(self):
        date_object = datetime.strptime(self.selected_date, '%m/%d/%y')

        # Extract day, month, and year
        day = date_object.day
        month = date_object.month
        year = date_object.year

        new_pack, message = WorkpackCRUD.add_workpack(
            design_id=self.selected_design['id'],
            design_name=self.selected_design['name'],
            factory_id=self.selected_factory['id'],
            factory_name=self.selected_factory['name'],
            day=day,
            month=month,
            year=year
        )

        if new_pack:
            self.noti.show(message)
            self.form_base.destroy()