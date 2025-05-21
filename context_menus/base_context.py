import tkinter as tk
import pyperclip

from tkinter import messagebox

class ContextMenu(tk.Menu):
    def __init__(self, root, noti, middle_panel=None):
        super().__init__(root, tearoff=0)
        self.root = root
        self.middle_panel = middle_panel
        self.noti = noti

        self.all_menus = {}

        self.selected = None
        self.selected_name = None

    def run_command(self, menu_name, event, tree):
        self.delete(0, "end")
        self.selected = tree.selection()

        if menu_name in self.all_menus:
            self.all_menus[menu_name][0]()

    def add_menu(self, label, command, single_select_show=False, multiple_select_show=False):
        #self.add_command(label=name, command=command)
        self.all_menus[label] = (command, single_select_show, multiple_select_show)

    def setup_single_select_menu(self, event):
        for name, (command, single_select_show, multiple_select_show) in self.all_menus.items():
            if single_select_show:
                self.add_command(label=name, command=command)

        self.post(event.x_root, event.y_root)

    def setup_multiple_select_menu(self, event):
        for name, (command, single_select_show, multiple_select_show) in self.all_menus.items():
            if multiple_select_show:
                self.add_command(label=name, command=command)

        self.post(event.x_root, event.y_root)

    def show_context_menu(self, event, tree):
        self.delete(0, "end")
        item = tree.identify_row(event.y)

        if not item:
            return
                
        self.selected = tree.selection()

        selected_item_values = []
        for selected in self.selected:
            values = tree.item(selected)['values']

            values_dict = {}
            for index, column in enumerate(tree["columns"]):
                values_dict[column] = values[index]

            selected_item_values.append(values_dict)

        if len(selected_item_values) > 1:
            self.selected_item_data = selected_item_values
        else:
            self.selected_item_data = selected_item_values[0]

        if len(self.selected) > 1:
            self.setup_multiple_select_menu(event)
        else:
            self.setup_single_select_menu(event)
        
    def copy_to_clipboard_name(self):
        pyperclip.copy(self.selected_item_data['name'])
        
    def show_message_box(self, title, message):
        messagebox.showinfo(title, message)

    def confirm_action(self, message="Are you sure to proceed?"):
        response = messagebox.askyesno("Confirmation", message)
        return response
