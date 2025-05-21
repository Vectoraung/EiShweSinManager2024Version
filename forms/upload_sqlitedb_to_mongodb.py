import tkinter as tk
from tkinter import ttk
import threading
import concurrent.futures

from .base_form import BaseForm

from datetime import datetime

from database.mongodb.mongodb_crud import MongoDBCRUD

class UploadSqlitedb(BaseForm):
    def __init__(self, root, condition, noti):
        super().__init__(root, noti)

        self.form_base.title("Confirmation")

        #self.sqlite_file_crud = sqlite_file_crud
        self.mongodb_crud = MongoDBCRUD()
        status = self.mongodb_crud.setup_mongodb()

        self.frame = ttk.Frame(self.form_base)
        self.frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self.buttons_frame = tk.Frame(self.frame)
        self.buttons_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10, columnspan=2)

        if not status:
            self.db_connection_fail_ui()
            return

        if condition == "upload":
            self.setup_ui_for_upload()
        else:
            self.setup_ui_for_download()

    def db_connection_fail_ui(self):
        message_label = ttk.Label(self.frame, text="Database connection failed.")
        message_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")

        close_button = ttk.Button(self.buttons_frame, text="Close", command=self.form_base.destroy)
        close_button.grid(row=0, column=0, pady=10)

    def setup_ui_for_upload(self):
        message_label = ttk.Label(self.frame, text=f"Are you sure you want to upload the local database to the online database?")
        message_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w", columnspan=2)

        name_label = ttk.Label(self.frame, text="Give a name (optional):")
        name_label.grid(row=1, column=0, padx=(0, 10), pady=5, sticky="e")

        style = ttk.Style()
        style.configure("TEntry", foreground="grey")
        self.name_entry = ttk.Entry(self.frame, style="TEntry", width=40)
        self.name_entry.insert(0, "Name will be automatically set if not given")  # insert placeholder text
        self.name_entry.bind("<FocusIn>", lambda event: self.focus_in(event=event, style=style))
        self.name_entry.bind("<FocusOut>", lambda event: self.focus_out(event=event, style=style))
        self.name_entry.grid(row=1, column=1, padx=10, pady=5)

        upload_button = ttk.Button(self.buttons_frame, text="Upload now")
        upload_button.grid(row=0, column=0, pady=10)
        upload_button.config(command=lambda btn=upload_button: self.thread_upload_now(btn))

        cancel_button = ttk.Button(self.buttons_frame, text="Cancel", command=self.form_base.destroy)
        cancel_button.grid(row=0, column=1, pady=10)

    def setup_ui_for_download(self):
        files_on_mongodb, message = self.mongodb_crud.get_file_details()

        if files_on_mongodb is False:
            message_label = ttk.Label(self.frame, text=message)
            message_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")

            close_button = ttk.Button(self.buttons_frame, text="Close", command=self.form_base.destroy)
            close_button.grid(row=0, column=1, pady=10)
        else:
            message_label = ttk.Label(self.frame, text=f"Downloading the online database will overwrite the local database with the online database.\n\nUploaded online data:")
            message_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")

            information_frame = tk.Frame(self.frame, relief="groove")
            information_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

            # Create a Treeview widget
            self.tree = ttk.Treeview(information_frame, selectmode="browse")

            # Define our columns
            self.tree["columns"] = ("ID", "File Name", "Size", "Uploaded Date")

            # Format our columns
            self.tree.column("#0", width=0, stretch=tk.NO)
            self.tree.column("ID", anchor=tk.W, width=50)
            self.tree.column("File Name", anchor=tk.W, width=100)
            self.tree.column("Size", anchor=tk.W, width=70)
            self.tree.column("Uploaded Date", anchor=tk.W, width=120)

            # Create headings
            self.tree.heading("#0", text="", anchor=tk.W)
            self.tree.heading("ID", text="ID", anchor=tk.W)
            self.tree.heading("File Name", text="File Name", anchor=tk.W)
            self.tree.heading("Size", text="Size", anchor=tk.W)
            self.tree.heading("Uploaded Date", text="Uploaded Date", anchor=tk.W)

            for i, row in enumerate(files_on_mongodb):
                self.tree.insert("", tk.END, values=(row["id"], row["filename"], row["size"], row["uploadDate"]), iid=row['id'])

            # Pack the treeview
            self.tree.pack(expand=True, fill='x',side='left')

            scrollbar = ttk.Scrollbar(information_frame, orient="vertical", command=self.tree.yview)
            scrollbar.pack(side="right", fill="y")
            self.tree.configure(yscrollcommand=scrollbar.set)

            download_button = ttk.Button(self.buttons_frame, text="Download now", state="normal" if files_on_mongodb else "disabled")
            download_button.grid(row=0, column=0, pady=10)
            download_button.config(command=lambda btn=download_button: self.thread_download_now(btn))

            cancel_button = ttk.Button(self.buttons_frame, text="Cancel", command=self.form_base.destroy)
            cancel_button.grid(row=0, column=1, pady=10)

    def thread_upload_now(self, button):
        name = self.name_entry.get()
        file_name = None
        if name != '' or name != "Name will be automatically set if not given":
            file_name = name
        # Show loading label before starting the upload
        self.show_loading(button)

        # Submit the task to executor without blocking for result
        self.executor = concurrent.futures.ThreadPoolExecutor()
        self.future = self.executor.submit(self.mongodb_crud.upload_file, file_name)

        # Check periodically if the task is done
        self.root.after(100, self.check_upload_download_complete)

    def thread_download_now(self, button):
        selected = self.tree.selection()
        if len(selected) == 0:
            self.show_red_notice(message="Please select a file to download")
            return
        
        file_id = self.tree.selection()[0]
        # Show loading label before starting the upload
        self.show_loading(button)

        # Submit the task to executor without blocking for result
        self.executor = concurrent.futures.ThreadPoolExecutor()
        self.future = self.executor.submit(lambda : self.mongodb_crud.download_file(id=file_id))

        # Check periodically if the task is done
        self.root.after(100, self.check_upload_download_complete)

    def show_loading(self, button):
        loading_label = ttk.Label(self.buttons_frame, text="loading, don't close the window...")
        loading_label.grid(row=0, column=2, padx=(0, 10), pady=5, sticky="w")

        button.config(state="disabled")

    def check_upload_download_complete(self):
        result = self.future.result()
        if result:
            self.form_base.destroy()

            self.noti.show(result)

    def focus_in(self, event, style):
        if self.name_entry.get() == "Name will be automatically set if not given":
            self.name_entry.delete(0, tk.END)  # remove placeholder text
            style.configure("TEntry", foreground="black")  # Default text color is black

    def focus_out(self, event, style):
        if self.name_entry.get() == "":
            self.name_entry.insert(0, "Name will be automatically set if not given")  # re-insert placeholder text
            style.configure("TEntry", foreground="grey")  # Default text color is black

    def show_red_notice(self, message):
        style = ttk.Style()
        style.configure("Custom.TLabel", foreground="red", font=("Arial", 12))

        # Create a label
        label = ttk.Label(self.buttons_frame, text="This is a styled Label", style="Custom.TLabel")
        label.pack(pady=20)
        
        # Schedule the label to be destroyed after 3000 milliseconds (3 seconds)
        label.after(3000, label.destroy)