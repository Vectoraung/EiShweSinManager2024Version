import tkinter as tk
from tkinter import ttk

from configs.show_columns import ShowColumns
from helper_methods.manage_cache import save_scroll_position

class RightPanelContent:
    def __init__(self, parent):
        self.parent = parent

        self.data_list_for_search = []
        self.tree = None
        self.content_name = None

        self.search_frame = tk.Frame(self.parent, bg="lightgrey")
        self.search_frame.pack(fill="x", expand=False, padx=10)

    def update_search_frame(self, data_list, content_name, tree):
        for widget in self.search_frame.winfo_children():
            widget.destroy()

        self.data_list_for_search = data_list
        self.tree = tree
        self.content_name = content_name

        message_label = ttk.Label(self.search_frame, text="Search:", font=("Arial", 12, "bold"))
        message_label.pack(side="top", anchor="w")

        # Entry widget for search
        self.search_entry = tk.Entry(self.search_frame, width=40)
        self.search_entry.pack(pady=10)
        self.search_entry.bind("<KeyRelease>", self.update_suggestions)  # Update suggestions dynamically

        # Listbox for suggestions
        self.suggestions_list = tk.Listbox(self.search_frame, height=10, width=40)
        self.suggestions_list.pack(pady=5)
        self.suggestions_list.bind("<Double-1>", self.on_suggestion_click)  # Scroll to the selected item

    def update_suggestions(self, event):
        """Update the suggestion list based on the entry text."""
        query = self.search_entry.get().lower()
        self.suggestions_list.delete(0, tk.END)  # Clear previous suggestions

        main_field = ShowColumns.get_main_columns(self.content_name)[0]

        if query:
            for item in self.data_list_for_search:
                if query in item[main_field].lower():  # Search by first column
                    self.suggestions_list.insert(tk.END, item[main_field])  # Add matching items

    def on_suggestion_click(self, event):
        """Scroll Treeview to the selected item."""
        selected = self.suggestions_list.get(self.suggestions_list.curselection())
        main_field = ShowColumns.get_main_columns(self.content_name)[0]
        main_column_index = self.tree["columns"].index(main_field)

        for child in self.tree.get_children():
            if self.tree.item(child, "values")[main_column_index] == selected:
                self.tree.see(child)  # Scroll to the item
                self.tree.selection_set(child)  # Highlight the item

                save_scroll_position(name=self.content_name, tree=self.tree)
                break
