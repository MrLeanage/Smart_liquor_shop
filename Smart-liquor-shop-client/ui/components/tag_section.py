import tkinter as tk
from services.api_service import validate_tag, assign_tag


class TagSection:

    def __init__(self, parent, main_window):
        self.main = main_window

        self.frame = tk.LabelFrame(parent, text="Scan Tag", padx=10, pady=10)
        self.frame.pack(fill="x", pady=10)

        self.entry = tk.Entry(self.frame, font=("Arial", 16))
        self.entry.pack(fill="x")

        self.button = tk.Button(self.frame, text="Scan Tag",
                                command=self.scan_tag)
        self.button.pack(pady=5)

        self.disable()

    def enable(self):
        self.entry.config(state="normal")
        self.button.config(state="normal")

    def disable(self):
        self.entry.config(state="disabled")
        self.button.config(state="disabled")

    def scan_tag(self):
        tag_id = self.entry.get()
        bill_no = self.main.get_bill_no()

        if not bill_no:
            self.main.show_status("Load bill first", "red")
            return

        val = validate_tag(bill_no, tag_id)

        if not val["success"]:
            self.main.show_status(val["message"], "red")
            return

        res = assign_tag(bill_no, tag_id)

        if res["success"]:
            self.main.show_status("Tag Assigned", "green")
        else:
            self.main.show_status(res["message"], "red")

        self.entry.delete(0, tk.END)
        self.main.update_progress_after_scan()

        self.entry.focus_set()