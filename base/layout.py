import tkinter as tk

class Layout:
    def __init__(self, root):
        self.root = root
        self.create_layout()

    def create_layout(self):
        # Create main frame to hold the layout sections
        self.main_frame = tk.Frame(self.root, bg="lightgrey")
        self.main_frame.pack(fill="both", expand=True)
        
        # Left, Middle, and Right Frames
        self.left_box = tk.Frame(self.main_frame, bg="white", width=100)
        self.middle_box = tk.Frame(self.main_frame, bg="white", width=400)
        self.right_box = tk.Frame(self.main_frame, bg="lightgray", width=200)
        self.notification_box = tk.Frame(self.main_frame, bg="lightgray", height=50)
        
        # Pack frames with specified settings
        self.notification_box.pack(side="bottom", fill="x")
        self.left_box.pack(side="left", fill="y")
        self.middle_box.pack(side="left", fill="both", expand=True)
        self.right_box.pack(side="left", fill="y")
        
        # Add labels as placeholders for content
        tk.Label(self.left_box, text="Content", bg="white", height=1).pack(padx=10, pady=5)
        tk.Label(self.middle_box, text="Data", bg="white", height=1).pack(padx=10, pady=5)
        tk.Label(self.right_box, text="Information", bg="lightgray",height=1).pack(padx=10, pady=5)