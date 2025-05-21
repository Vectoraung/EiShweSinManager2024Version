import tkinter as tk
from tkinter import ttk

from configs.filter_variables import FilterVariables
from configs.show_columns import ShowColumns

from helper_methods.manage_cache import save_scroll_position, load_scroll_position

class MiddlePanelContent:
    def __init__(self, parent, noti):
        self.parent = parent
        self.noti = noti

        self.main_data_list = None
        self.columns = None
        self.content_name = None
        self.main_tree = None

        self.filter_frame = tk.Frame(self.parent, bg="lightgrey")
        self.filter_frame.pack(fill="x", expand=False)

        self.main_frame = tk.Frame(self.parent, border=3)
        self.main_frame.pack(fill="both", expand=True, side="left")

        self.second_frame = tk.Frame(self.parent)

    def update_filter_frame(self, content_key, data_list):
        if self.content_name != content_key:
            for widget in self.filter_frame.winfo_children():
                widget.destroy()

            filter_variables = FilterVariables.get_filter_variables(content_name=content_key)

            for var in filter_variables:
                distinct_vars = [var+' - no filter']
                distinct_vars = distinct_vars + list({f'{var} - {d[var]}' for d in data_list})

                dropdown = ttk.Combobox(self.filter_frame, values=distinct_vars , state=(["readonly"]), height=40)
                dropdown.pack(side="left", expand=False, fill="y", padx=4, pady=4)

                dropdown.bind("<<ComboboxSelected>>", lambda event, filter_key=var, dropdown=dropdown: self.apply_filter(event))

                dropdown.current(0)

        else:
            self.apply_filter(event=None)

    def apply_filter(self, event):
        data_list = self.main_data_list

        for widget in self.filter_frame.winfo_children():
            selected = widget.get()

            filter_key = selected.split(' - ', 1)[0]
            value = selected.split(' - ', 1)[1]

            if value == 'no filter':
                pass
            else:
                data_list = [item for item in data_list if str(item.get(filter_key)) == value]

        for item in self.main_tree.get_children():
            self.main_tree.delete(item)

        for data in data_list:
            row_values = [data.get(col, "") for col in self.columns]  # Retrieve each column's value, defaulting to empty string
            self.main_tree.insert("", "end", values=row_values, iid=data['id'])

    def update_main_frame(self, data_list, content_name, context_menu):
        self.main_data_list = data_list

        for widget in self.main_frame.winfo_children():
            widget.destroy()

        #self.columns = list(data_list[0].keys())
        self.columns = ShowColumns.get_show_columns(content_name)

        self.main_tree = ttk.Treeview(self.main_frame, columns=self.columns, show="headings")
        self.main_tree.pack(side="left", fill="both", expand=True)

        for col in self.columns:
            self.main_tree.heading(col, text=col, command=lambda col=col: self.sort_treeview(col, False))
            self.main_tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(self.main_frame, orient="vertical", command=self.main_tree.yview)
        scrollbar.pack(side="right", fill="y")

        self.main_tree.configure(yscrollcommand=scrollbar.set)

        for data in data_list:
            row_values = [data.get(col, "") for col in self.columns]  # Retrieve each column's value, defaulting to empty string
            self.main_tree.insert("", "end", values=row_values, iid=data['id'])

        #self.main_tree.bind("<Double-1>", lambda event: self.on_item_double_click(event, child_data_context_menu))
        self.main_tree.bind("<Double-1>", lambda event: self.on_item_double_click(event, context_menu))
        self.main_tree.bind("<Button-3>", lambda event: context_menu.show_context_menu(event, self.main_tree) if context_menu is not None else None)
        
        self.main_tree.bind("<ButtonRelease-1>", lambda event, content_name=content_name, tree=self.main_tree: save_scroll_position(event=event,name=content_name, tree=tree))
        self.main_tree.bind("<MouseWheel>", lambda event, content_name=content_name, tree=self.main_tree: save_scroll_position(event=event,name=content_name, tree=tree))

        scrollbar.bind("<B1-Motion>", lambda event, content_name=content_name, tree=self.main_tree: save_scroll_position(event=event,name=content_name, tree=tree))

        if self.content_name != content_name:
            self.clear_and_close_second_frame()

        self.update_filter_frame(content_key=content_name, data_list=data_list)
        self.content_name = content_name

        load_scroll_position(tree=self.main_tree,name=content_name)

        return self.main_tree

    def on_item_double_click(self, event, context_menu):        
        item = self.main_tree.identify_row(event.y)

        if item:
            context_menu.run_command("open", event, self.main_tree)

    def setup_second_frame(self):
        for widget in self.second_frame.winfo_children():
            widget.destroy()

        button_frame = ttk.Frame(self.second_frame)
        button_frame.pack(fill="x", expand=False)

        close_button = ttk.Button(button_frame, text="close")
        close_button.pack(pady=5, padx=5, anchor="e")

        return close_button

    #def fill_second_frame(self, data_list, parent_item_id, parent_tree, context_menu):
    def fill_second_frame(self, widget_method):
        close_button = self.setup_second_frame()
        close_button.config(command=lambda :self.clear_and_close_second_frame())

        widget_method()

        '''#add_tree(self.second_frame, data_list, parent_item_id, parent_tree, context_menu)
        if self.content_name == "Design":
            TreeForSecondFrame.add_tree(self.second_frame, data_list, parent_item_id, parent_tree, context_menu)
        else:
            RecordsSheet(frame=self.second_frame, data_list=data_list, workpack_id=parent_item_id)'''

        '''columns = list(data_list[0].keys())

        tree = ttk.Treeview(self.second_frame, columns=columns, show="headings")
        tree.pack(side="left", fill="both", expand=True)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(self.second_frame, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")

        tree.configure(yscrollcommand=scrollbar.set)

        tree.bind("<Button-3>", lambda event: context_menu.show_context_menu(event, tree) if context_menu is not None else None)

        for data in data_list:
            row_values = [data.get(col, "") for col in columns]  # Retrieve each column's value, defaulting to empty string
            tree.insert("", "end", values=row_values, iid=data['id'])'''

        self.contract_main_frame()

    def contract_main_frame(self):
        self.main_tree["displaycolumns"] = ShowColumns.get_main_columns(self.content_name)
        self.main_frame.pack(expand=False)
        self.second_frame.pack(fill="both", expand=True, side="right")

    def expand_main_frame(self, tree):
        tree["displaycolumns"] = self.columns
        self.main_frame.pack(expand=True)
        self.second_frame.pack_forget()

    def clear_and_close_second_frame(self):
        for widget in self.second_frame.winfo_children():
            widget.destroy()

        self.expand_main_frame(self.main_tree)

    def sort_treeview(self, column, reverse):
        # Get the list of all items in the tree
        data = [(self.main_tree.set(item, column), item) for item in self.main_tree.get_children('')]

        # Sort the data
        data.sort(reverse=reverse, key=lambda x: x[0])

        # Rearrange items in sorted positions
        for index, (val, item) in enumerate(data):
            self.main_tree.move(item, '', index)

        # Toggle the sorting order for next time
        self.main_tree.heading(column, command=lambda: self.sort_treeview(column, not reverse))