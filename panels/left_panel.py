import tkinter as tk
from tkinter import ttk

class LeftPanelContent:
    def __init__(self, parent, main_app):
        self.parent = parent
        self.main_app = main_app  # Reference to main app
        self.setup_treeview()

    def setup_treeview(self):
        # Create Treeview with one column and no header
        self.tree = ttk.Treeview(self.parent,show="tree")
        self.tree.pack(fill="y", expand=True)

        # Add items to the Treeview
        self.tree.insert("", "end", text="Factory")
        self.tree.insert("", "end", text="Employee")
        self.tree.insert("", "end", text="Design")
        self.tree.insert("", "end", text="Workpack")

        # Bind the selection event
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def on_tree_select(self, event):
        # Get selected item
        selected_item = self.tree.focus()
        item_key = self.tree.item(selected_item, "text")

        # Call the method in `MyApp` to update the middle panel content
        self.main_app.update_middle_panel_content(item_key)
