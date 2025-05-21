from .base_context import ContextMenu
import tkinter as tk
from tkinter import ttk

from database.sqlite.crud_operations.design_crud import DesignCRUD
from database.sqlite.crud_operations.workpack_crud import WorkpackCRUD

from forms.add_or_edit_design_attribute_form import NewDesignAttributeForm
from forms.add_or_edit_design_form import NewDesignForm

from .design_attribute_context_menu import DesignAttributeContextMenu

from configs.show_columns import ShowColumns

class DesignContextMenu(ContextMenu):
    def __init__(self, root, noti, middle_panel):
        super().__init__(root, noti, middle_panel)

        self.add_menu(label="open", command=self.fill_second_frame, single_select_show=True, multiple_select_show=False)
        self.add_menu(label="edit", command=self.edit_design, single_select_show=True, multiple_select_show=False)
        self.add_menu(label="delete", command=self.delete_design, single_select_show=True, multiple_select_show=True)
        self.add_menu(label="copy design name", command=self.copy_to_clipboard_name, single_select_show=True, multiple_select_show=False)
        self.add_menu(label="add new attribute", command=self.open_new_attribute_form, single_select_show=True, multiple_select_show=False)

    def delete_design(self):
        confirm = self.confirm_action("Are you sure to proceed? This will delete all attributes under selected design(s).")
        if confirm:
            message = DesignCRUD.delete_design(self.selected)
            self.noti.show(message)

            self.delete_related_workpack()

    def edit_design(self):
        NewDesignForm(root=self.root, noti=self.noti, prefilled={"id": self.selected[0], "name": self.selected_item_data['name']})

    def open_new_attribute_form(self):
        #NewDesignAttributeForm(self.root, int(self.selected[0]), self.noti)
        NewDesignAttributeForm(root=self.root,noti=self.noti, design_id=int(self.selected[0]))

    def fill_second_frame(self):
        self.middle_panel.fill_second_frame(self.open_child_data)

    def open_child_data(self):
        data_list, _ = DesignCRUD.get_design_attribute(self.selected[0])
        frame = self.middle_panel.second_frame
        design_attribute_context_menu = DesignAttributeContextMenu(root=self.root, noti=self.noti, middle_panel=self.middle_panel)

        #columns = list(data_list[0].keys()) if data_list else []
        columns = ShowColumns.get_show_columns("DesignAttribute")

        tree = ttk.Treeview(frame, columns=columns, show="headings")
        tree.pack(side="left", fill="both", expand=True)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")

        tree.configure(yscrollcommand=scrollbar.set)

        tree.bind("<Button-3>", lambda event: design_attribute_context_menu.show_context_menu(event, tree))

        for data in data_list:
            row_values = [data.get(col, "") for col in columns]  # Retrieve each column's value, defaulting to empty string
            tree.insert("", "end", values=row_values, iid=data['id'])

    def delete_related_workpack(self):
        related_workpacks, _ = WorkpackCRUD.get_workpack_by_design_id(self.selected)

        if related_workpacks:
            confirm = self.confirm_action("There are workpacks created with this design. Do you want to delete them as well?")
            if confirm:
                message = WorkpackCRUD.delete_workpack(ids=[workpack['id'] for workpack in related_workpacks])
                self.noti.show(message)
            else:
                for workpack in related_workpacks:
                    workpack['design_name'] = f"{workpack['design_name']} (deleted)"

                WorkpackCRUD.update_design_name(workpacks=related_workpacks)

