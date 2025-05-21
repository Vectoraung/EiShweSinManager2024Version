from collections import defaultdict
import tkinter as tk
from tkinter import ttk, filedialog

from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Border, Side


from .base_form import BaseForm

from database.sqlite.crud_operations.workpack_crud import WorkpackCRUD
from database.sqlite.crud_operations.factory_crud import FactoryCRUD

from helper_methods.manage_cache import load_extra_pays, save_extra_pays

class ExportExcelForm(BaseForm):
    def __init__(self, root, noti):
        super().__init__(root, noti)

        self.form_base.title("Exporting excel file")

        self.extra_pays = [
            {'name':'ထောက်ပံ့​ကြေး','amount':0},
            {'name':'အချိန်ပို​ကြေး','amount':0},
            {'name':'ရက်မှန်​ကြေး','amount':0},
            {'name':'4 Sunday','amount':0}
        ] if load_extra_pays() is None else load_extra_pays()

        self.distinct_factory, _ = WorkpackCRUD.get_distinct_factory_name()
        factory_names = [factory['factory_name'] for factory in self.distinct_factory]

        self.frame = ttk.Frame(self.form_base, padding="10")
        self.frame.grid(row=0, column=0, sticky="nsew")

        self.factory_label = ttk.Label(self.frame, text="Factory:")
        self.factory_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")

        self.factory_dropdown = ttk.Combobox(self.frame, values=factory_names , state=(["readonly"]))
        self.factory_dropdown.grid(row=0, column=1, padx=10, pady=5)
        self.factory_dropdown.bind("<<ComboboxSelected>>", self.show_years)

        self.year_label = ttk.Label(self.frame, text="Year:")
        self.year_label.grid(row=1, column=0, padx=(0, 10), pady=5, sticky="w")

        self.year_dropdown = ttk.Combobox(self.frame, values=[] , state=(["readonly"]))
        self.year_dropdown.grid(row=1, column=1, padx=10, pady=5)
        self.year_dropdown.bind("<<ComboboxSelected>>", self.show_months)

        self.month_label = ttk.Label(self.frame, text="Month:")
        self.month_label.grid(row=2, column=0, padx=(0, 10), pady=5, sticky="w")

        self.month_dropdown = ttk.Combobox(self.frame, values=[] , state=(["readonly"]))
        self.month_dropdown.grid(row=2, column=1, padx=10, pady=5)

        for i, pay in enumerate(self.extra_pays, start=3):
            label = ttk.Label(self.frame, text=pay['name'])
            label.grid(row=i, column=0, padx=(0, 10), pady=5, sticky="w")

            entry_var = tk.StringVar(value=str(pay['amount']))  # Use StringVar for each entry
            entry = ttk.Entry(self.frame, textvariable=entry_var, width=30)
            entry.grid(row=i, column=1, padx=10, pady=5)

            # Bind the event with the correct `pay` reference for each entry
            entry.bind("<KeyRelease>", lambda event, name=pay['name'], entry_var=entry_var: self.on_entry_change(name=name, entry_var=entry_var))

        self.submit_button = ttk.Button(self.frame, text="Export now", command=self.export_now)
        self.submit_button.grid(row=i+1, column=0, columnspan=2, pady=10, sticky="e")

    def show_years(self, event):
        selected = self.factory_dropdown.get()

        self.year_dropdown.delete(0, tk.END)
        self.year_dropdown.set("")
        self.month_dropdown.delete(0, tk.END)
        self.month_dropdown.set("")

        self.years, _ = WorkpackCRUD.get_distinct_years(factory_name=selected)
        self.year_dropdown['values'] = self.years        

    def show_months(self, event):
        selected_factory_name = self.factory_dropdown.get()
        selected_year_index = self.year_dropdown.current()

        selected_year = self.years[selected_year_index]

        self.month_dropdown.delete(0, tk.END)
        self.month_dropdown.set("")

        months, _ = WorkpackCRUD.get_distinct_months(factory_name=selected_factory_name, year=selected_year)
        self.month_dropdown['values'] = months        

    def on_entry_change(self, name, entry_var):
        try:
            amount = int(entry_var.get())
        except ValueError:
            return
        
        # Update the corresponding dictionary in `self.extra_pays`
        for pay in self.extra_pays:
            if pay['name'] == name:
                pay['amount'] = amount
                break

        save_extra_pays(extra_pays=self.extra_pays)

    def export_now(self):
        factory_index = self.factory_dropdown.current()
        factory_id = self.distinct_factory[factory_index]['factory_id'] if factory_index >= 0 else None
        year = self.year_dropdown.get()
        month = self.month_dropdown.get()

        if not factory_id or not year or not month:
            return
        
        workpacks, _ = WorkpackCRUD.get_workpack_for_excel(factory_id=factory_id, year=year, month=month)

        if not workpacks:
            return
        
        datas = []
        headers_for_detail = ["Date","Pack Number"] # Add the first two columns

        for pack in workpacks: # Iterate over the workpacks for total for each employee
            total_per_employee = self.get_total_for_the_pack(pack=pack)

            for employee_name, total in total_per_employee.items():
                if employee_name not in headers_for_detail:
                    headers_for_detail.append(employee_name)

            date_pack_number_totals = {
                'pack_number': pack['pack_number'],
                'day': pack['day'],
                'totals': total_per_employee}
            datas.append(date_pack_number_totals)

        headers_for_detail.append("Total")
        sheet_data = [headers_for_detail] # Add the header row

        for data in datas: # create sheet structure data
            day = data['day']
            pack_number = data['pack_number']
            totals = data['totals']

            values = [day,pack_number] # create the first two columns for the row
            total_for_the_row = 0

            for header in headers_for_detail[2:-1]:
                found_total = totals[header] if header in totals else 0
                values.append(found_total)
                total_for_the_row += found_total

            values.append(total_for_the_row)

            sheet_data.append(values)

        file_name = f"{self.distinct_factory[factory_index]['factory_name'] if factory_index >= 0 else None}_{year}_{month}.xlsx"

        file_path_plus_name = self.save_file(file_name=file_name)

        if file_path_plus_name is None:
            return
        
        try:
            detail_sheet = self.write_detail_data_to_excel(data=sheet_data, filename=file_path_plus_name)
            data_for_voucher, summary_sheet = self.write_summary_data_to_excel(data=sheet_data, filename=file_path_plus_name)
            voucher_sheet = self.write_vouncher_data_to_excel(data=data_for_voucher, filename=file_path_plus_name)
            self.apply_borders_to_all_sheets(file_name=file_path_plus_name)

            self.form_base.destroy()
            self.noti.show(f"File saved to: {file_path_plus_name}")
        except Exception as e:
            self.noti.show(e)

    def save_file(self, file_name):
        file_path = filedialog.asksaveasfilename(
        title="Save File As",
        defaultextension=".xlsx",  # Default file extension
        filetypes=[("Microsoft Excel Workbook", "*.xlsx")],  # File types filter
        initialfile=file_name  # Prefix the file name
        )
        if file_path:
            wb = Workbook()
            ws = wb.active
            ws.title = "Details"
            wb.create_sheet("Summary")
            wb.create_sheet("Voucher")
            wb.save(file_path)
            
            print(f"File saved to: {file_path}")

            return file_path
        else:
            print("Save operation canceled.")

            return None

    def get_total_for_the_pack(self, pack):
        records, _ = WorkpackCRUD.get_workpack_record(workpack_id=pack['id'])

        if not records:
            return

        records.sort(key=lambda x: x['employee_id'])

        workpack_totals = {}

        employee_name = None
        total = 0
        for record in records:
            if record['employee_name'] == employee_name:
                total += record['quantity'] * record['design_attribute_price']
            else:
                total = record['quantity'] * record['design_attribute_price']
                employee_name = record['employee_name']

            workpack_totals[employee_name] = total

        return workpack_totals
    
    def write_detail_data_to_excel(self, data, filename="output.xlsx"):
        # Create a new workbook and select the active worksheet
        wb = Workbook()
        ws = wb.active
        ws.title = "Details"

        # Write data to the worksheet, each row in the data list gets appended as a row in Excel
        for row in data:
            ws.append(row)

        # Save the workbook to a file
        wb.save(filename)

        print(f"Data successfully written to {filename}")
        return ws
    
    def write_summary_data_to_excel(self, data, filename="output.xlsx"):
        try:
            wb = load_workbook(filename)
        except FileNotFoundError:
            wb = Workbook()
        
        ws = wb.create_sheet("Summary")

        # Initialize a dictionary to accumulate sums for each date
        summed_data = defaultdict(lambda: defaultdict(int))

        # Sum data by date
        for row in data[1:]:  # Skip the header row
            date = row[0]  # Date in the first column
            for i, value in enumerate(row[2:-1], start=2):  # Start from the third column up to 'Total' column
                employee_name = data[0][i]
                summed_data[date][employee_name] += value

        # Write headers to the summary sheet
        headers = ['Date'] + data[0][2:-1]
        for col_idx, header in enumerate(headers, start=1):
            ws.cell(row=1, column=col_idx, value=header)

        # Write summed data to the summary sheet
        row_idx = 2
        for date, employee_totals in summed_data.items():
            ws.cell(row=row_idx, column=1, value=date)  # Write date in the first column
            for col_idx, employee_name in enumerate(headers[1:], start=2):
                ws.cell(row=row_idx, column=col_idx, value=employee_totals[employee_name])
            row_idx += 1

        # Add a "Total" row for each employee
        total_row_idx = row_idx
        ws.cell(row=total_row_idx, column=1, value='Total')  # Write 'Total' in the first column
        for col_idx, employee_name in enumerate(headers[1:], start=2):
            total_sum = sum(summed_data[date][employee_name] for date in summed_data)  # Sum for each employee
            ws.cell(row=total_row_idx, column=col_idx, value=total_sum)  # Write total sum for each employee

        # Add extra pay data below the total row
        last_row = total_row_idx + 1  # The extra pay data starts after the total row
        for pay_idx, pay in enumerate(self.extra_pays, start=last_row):
            ws.cell(row=pay_idx, column=1, value=pay['name'])  # Write pay name in the first column
            for col_idx, employee_name in enumerate(headers[1:], start=2):
                ws.cell(row=pay_idx, column=col_idx, value=pay['amount'])

        # Add a final total row after extra pays
        final_total_row_idx = last_row + len(self.extra_pays)
        ws.cell(row=final_total_row_idx, column=1, value="Grand Total")  # Write 'Grand Total' in the first column
        for col_idx, employee_name in enumerate(headers[1:], start=2):
            total_sum = ws.cell(row=total_row_idx, column=col_idx).value  # Value from the 'Total' row
            extra_sum = sum(ws.cell(row=row_idx, column=col_idx).value for row_idx in range(last_row, final_total_row_idx))
            ws.cell(row=final_total_row_idx, column=col_idx, value=total_sum + extra_sum)  # Write the grand total

        # Create employee_pays_data dictionary
        employee_pays_data = {}
        for col_idx, employee_name in enumerate(headers[1:], start=2):
            employee_pays = {
                'total': ws.cell(row=total_row_idx, column=col_idx).value,
                #'grand_total': ws.cell(row=final_total_row_idx, column=col_idx).value
            }
            for pay in self.extra_pays:
                employee_pays[pay['name']] = pay['amount']

            employee_pays['grand_total'] = ws.cell(row=final_total_row_idx, column=col_idx).value
            
            employee_pays_data[employee_name] = employee_pays

        wb.save(filename)
        print(f"Data successfully written to {filename}")
        return employee_pays_data, ws
    
    def write_vouncher_data_to_excel(self, data, filename="output.xlsx"):
        try:
            wb = load_workbook(filename)
        except FileNotFoundError:
            wb = Workbook()

        ws = wb.create_sheet("Voucher")

        employee_names = []
        for employee_name, employee_data in data.items():
            if employee_name not in employee_names:
                employee_names.append(employee_name)

        cell_pattern = []
        row_start = 1  # Start row
        row_increment = 8  # Gap between rows
        col_values = [1, 4]  # Fixed column values

        for i in range(len(employee_names)):
            row = row_start + (i // len(col_values)) * row_increment
            col = col_values[i % len(col_values)]
            cell_pattern.append((row, col))

        # putting data into the excel sheet
        for i in range(len(employee_names)):
            employee_name = employee_names[i]
            cell = cell_pattern[i]

            ws.cell(row=cell[0], column=cell[1], value=employee_name)

            increment = 1
            for pay_name, amount in data[employee_name].items():
                ws.cell(row=cell[0] + increment, column=cell[1], value=pay_name)
                ws.cell(row=cell[0] + increment, column=cell[1] + 1, value=amount)
                increment += 1

        wb.save(filename)
        print(f"Data successfully written to {filename}")

        return ws
    

    def apply_borders_to_all_sheets(self, file_name):
        # Load the workbook
        wb = load_workbook(file_name)
        
        # Define the border style
        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )
        
        # Iterate over all sheets in the workbook
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            
            # Get the range of cells with data
            min_row, min_col, max_row, max_col = ws.min_row, ws.min_column, ws.max_row, ws.max_column
            
            # Apply borders to each cell in the range
            for row in ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col):
                for cell in row:
                    cell.border = thin_border

        # Save the workbook with borders applied
        wb.save(file_name)
        print("Borders applied to all sheets and saved as 'output_with_borders_all_sheets.xlsx'.")