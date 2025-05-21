import tkinter as tk
from tkinter import Menu
from tkinter import messagebox

from forms.new_factory_form import NewFactoryForm
from forms.new_employee_form import NewEmployeeForm
from forms.add_or_edit_design_form import NewDesignForm
from forms.new_workpack_form import AddWorkpackForm
from forms.export_excel_form import ExportExcelForm

from database.supabase_env.sqlite_file_crud import SqliteFileCRUD

from forms.upload_sqlitedb_to_mongodb import UploadSqlitedb

class MenuBar:
    def __init__(self, root, noti):
        self.root = root
        self.noti = noti
        self.create_menu()

    def create_menu(self):
        menu_bar = Menu(self.root)

        new_menu = Menu(menu_bar, tearoff=0)
        new_menu.add_command(label="Add new factory", command=self.open_new_factory_form)
        new_menu.add_command(label="Add new employee", command=self.open_new_employee_form)
        new_menu.add_command(label="Add new design", command=self.open_new_design_form)
        new_menu.add_command(label="Add new workpack", command=self.open_new_workpack_form)

        online_menu = Menu(menu_bar, tearoff=0)
        online_menu.add_command(label="save to online", command=lambda:self.save_or_download("upload"))
        online_menu.add_command(label="download from online", command=lambda:self.save_or_download("download"))

        excel_menu = Menu(menu_bar, tearoff=0)
        excel_menu.add_command(label="export excel file", command=self.open_export_excel_form)

        menu_bar.add_cascade(label="New", menu=new_menu)
        menu_bar.add_cascade(label="Online", menu=online_menu)
        menu_bar.add_cascade(label="Excel", menu=excel_menu)
        
        # Set the menu bar
        self.root.config(menu=menu_bar)

    def save_or_download(self, condition):
        UploadSqlitedb(self.root, condition, self.noti)

    def open_new_factory_form(self):
        NewFactoryForm(self.root, self.noti)

    def open_new_employee_form(self):
        NewEmployeeForm(self.root, self.noti)

    def open_new_design_form(self):
        NewDesignForm(self.root, self.noti)

    def open_new_workpack_form(self):
        AddWorkpackForm(self.root, self.noti)

    def open_export_excel_form(self):
        ExportExcelForm(self.root, self.noti)
