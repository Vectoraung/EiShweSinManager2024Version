from collections import defaultdict

from tkinter import messagebox
import tksheet

from database.sqlite.crud_operations.workpack_crud import WorkpackCRUD

class RecordsSheet:
    def __init__(self, frame, workpack_id, data_list):
        self.data_list = data_list
        self.frame = frame

        self.create_table(structured_data=self.prepare_data())

    def prepare_data(self):
        # Get unique column and row headers
        #columns = sorted(set(item['design_attribute_name'] for item in self.data_list))
        columns = []
        for item in self.data_list:
            if item['design_attribute_name'] not in columns:
                columns.append(item['design_attribute_name'])
        unique_employees = list(set((item['employee_name'], item['emp_number']) for item in self.data_list))
        rows = [x[0] for x in sorted(unique_employees, key=lambda x: x[1])]

        # Create a dictionary to hold the data and an ID map
        data_dict = defaultdict(lambda: defaultdict(int))
        self.cell_id_map = {}  # Maps cell (row, col) to ID

        # Populate the dictionary with the data and ID map
        for item in self.data_list:
            data_dict[item['employee_name']][item['design_attribute_name']] = item['quantity']
            # Store ID by (row name, column name) to map to tksheet cell location
            self.cell_id_map[(item['employee_name'], item['design_attribute_name'])] = item['id']

        # Prepare the 2D array for tksheet
        tksheet_data = [[''] + columns]  # Empty string in the first cell for the row header

        for row in rows:
            row_data = [data_dict[row].get(col, '') for col in columns]
            tksheet_data.append([row] + row_data)

        return tksheet_data

    def create_table(self, structured_data):
        self.sheet = tksheet.Sheet(self.frame, data=structured_data)
        self.sheet.set_options(font=("Arial", 10, "normal"))
        self.sheet.pack(fill="both", expand=True)

        self.sheet.extra_bindings("end_edit_cell", self.on_cell_updated)
        self.highlight_data_cells()

        self.set_sheet_settings()

        # Bind the "Enter" key to move to the next row
        self.sheet.bind("<Return>", self.enter_move_next_line)

        # Bind the "Tab" key to move to the next cell
        self.sheet.bind("<Tab>", self.tab_move_next_cell)

    def highlight_data_cells(self):
        # Loop through each cell in the sheet
        for row in range(self.sheet.total_rows()):
            for col in range(self.sheet.total_columns()):
                # Get the value of the cell
                cell_value = self.sheet.get_cell_data(row, col)
                
                # Check if the value is greater than 0
                try:
                    if float(cell_value) > 0:  # Convert to float to ensure numerical comparison
                        self.sheet.highlight_cells(row=row, column=col, bg="#44F031")
                except ValueError:
                    # If the cell value is not a number, skip it
                    continue

    def enter_move_next_line(self, event):
        # Get the currently selected cells
        selected_cells = self.sheet.get_selected_cells()
        
        if selected_cells:
            # Extract the first (and usually the only) selected cell
            current_row, current_col = next(iter(selected_cells))
            
            # Move to the next row
            next_row = current_row + 1
            if next_row < self.sheet.total_rows():  # Ensure we don't go out of bounds
                self.sheet.select_cell(next_row, current_col)
                self.sheet.focus_set()  # Keep focus on the sheet

    def tab_move_next_cell(self, event):
        # Get the currently selected cell
        selected_cells = self.sheet.get_selected_cells()
        if selected_cells:
            current_row, current_col = next(iter(selected_cells))  # Get the current row and column
            total_cols = self.sheet.total_columns()
            total_rows = self.sheet.total_rows()

            # Calculate the next cell position
            next_col = current_col + 1
            next_row = current_row
            if next_col >= total_cols:  # If at the last column, move to the next row
                next_col = 0  # Wrap around to the first column
                next_row += 1
                if next_row >= total_rows:  # If at the last row, wrap to the first row
                    next_row = 0

            # Set the focus and selection to the next cell
            self.sheet.select_cell(next_row, next_col)
            self.sheet.focus_set()  # Keep focus on the sheet

        # Prevent default behavior
        return "break"
        
    def set_sheet_settings(self):
        # Enable editing
        self.sheet.enable_bindings(
            ("single_select",             # Allows single cell selection
             "column_select",             # Allows column selection
             "row_select",                # Allows row selection
             #"column_drag_and_drop",      # Allows dragging columns
             "row_height_resize",         # Allows row height resize
             "column_width_resize",       # Allows column width resize
             "double_click_column_resize",# Resize column to fit content
             "right_click_popup_menu",    # Shows popup menu
             "rc_select",                 # Right-click selection
             "copy",                      # Allow copying
             "cut",                       # Allow cutting
             "paste",                     # Allow pasting
             #"delete",                    # Allow deleting content
             "edit_cell",                  # Allow cell editing
             "arrowkeys"                  # Enable arrow key navigation
             ))
        
        # Format the cells to be integers
        for row in range(1, self.sheet.get_total_rows()): 
            for column in range(1, self.sheet.get_total_columns()):
                self.sheet.format_cell(row, column, formatter_options = tksheet.int_formatter())
        
        # Set the first column (employee name) as read-only
        self.sheet.readonly_columns(columns = [0], readonly = True, redraw = True)

        # Set the first row (attribute name) as read-only
        self.sheet.readonly_rows(rows= [0], readonly = True, redraw = True)

    def on_cell_updated(self, event):
        # Get row and column
        row = event['row']
        col = event['column']
        cell_value = event['value']

        # Convert tksheet row and col to your data structure row/column labels
        if row == 0 or col == 0:  # Ignore header row/column
            return

        row_label = self.sheet.get_cell_data(row, 0)  # Row label from tksheet
        col_label = self.sheet.get_cell_data(0, col)  # Column label from tksheet

        # Find ID using cell_id_map
        cell_id = self.cell_id_map.get((row_label, col_label))

        for record in self.data_list:
            if record['id'] == cell_id:
                break

        if record['quantity'] == cell_value:
            return
        
        if cell_value == 0 or cell_value == '':
            self.update_quantity(cell_id, row, col, 0)
        else:
            try:
                self.update_quantity(cell_id, row, col, int(cell_value))
            except ValueError:
                messagebox.showerror("Error", "You cannot enter a non-integer value.")

    def update_quantity(self, id, row, col, quantity):
        # Update the quantity on the sheet
        self.sheet.set_cell_data(row, col, quantity)
        # Update the quantity in the self.all_data
        for record in self.data_list:
            if record['id'] == id:
                record['quantity'] = quantity
                break

        # update the quantity in the database
        message = WorkpackCRUD.update_quantity_in_workpack_record(id, quantity)
        if quantity > 0:
            self.sheet.highlight_cells(row=row, column=col, bg="#44F031")  # Set the background of cell at row 2, column 3 to gold
        else:
            self.sheet.highlight_cells(row=row, column=col, bg="#FFFFFF")