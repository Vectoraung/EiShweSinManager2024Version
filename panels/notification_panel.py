import tkinter as tk

import time
import requests
import threading

class NotificationPanelContent:
    def __init__(self, parent):
        self.parent = parent

        self.notification_frame = tk.Frame(self.parent, bg="lightgray")
        self.notification_frame.pack(side=tk.LEFT)

        self.internet_connection_status_frame = tk.Frame(self.parent, bg="lightgray")
        self.internet_connection_status_frame.pack(side=tk.RIGHT)

        '''internet_thread = threading.Thread(target=self.set_internet_connection_status)
        # Set daemon to True so it terminates when the main program exits
        internet_thread.daemon = True
        # Start the thread
        internet_thread.start()'''

    def show(self, message_text):
        temp_label = tk.Label(self.notification_frame, text=message_text, bg="lightgray")
        temp_label.pack()

        # Destroy the label after 3 seconds (3000 milliseconds)
        self.notification_frame.after(5000, temp_label.destroy)

    def set_internet_connection_status(self, interval=3):
        last_status = None
        current_status = 'no internet access'

        while True:
            try:
                # Try to make a request to a reliable website
                response = requests.get("https://www.google.com", timeout=5)
                # If the response is successful, the internet is available
                if response.status_code == 200:
                    current_status = 'internet access'
            except requests.ConnectionError:
                # If there is a ConnectionError, set status to 'internet not available'
                current_status = 'no internet access'

            # Update the status only if it has changed
            if current_status != last_status:
                # Clear previous widgets in the status frame
                for widget in self.internet_connection_status_frame.winfo_children():
                    widget.destroy()

                # Display the new status with color indication
                if current_status == 'internet access':
                    tk.Label(self.internet_connection_status_frame, text=current_status, bg="green").pack()
                else:
                    tk.Label(self.internet_connection_status_frame, text=current_status, bg="red").pack()

                last_status = current_status

            # Wait for the specified interval before checking again
            time.sleep(interval)