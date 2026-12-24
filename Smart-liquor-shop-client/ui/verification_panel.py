import tkinter as tk
from config import *

from ui.components.bill_table import BillTable
from ui.components.action_form import ActionForm

class VerificationPanel(tk.Frame):
    def __init__(self, parent, on_load, on_scan, on_clear):
        super().__init__(parent, bg=BG_COLOR)

        self.on_load = on_load
        self.on_scan = on_scan
        self.on_clear = on_clear
        
        self.build_ui()

    def build_ui(self):
        # ================= ROOT GRID =================
        self.grid_rowconfigure(0, weight=4)  # BILL AREA
        self.grid_rowconfigure(1, weight=2)  # ACTION FORM
        self.grid_columnconfigure(0, weight=1)

        # ================= BILL SECTION =================
        # We pass self.content_container to BillTable
        self.bill_table = BillTable(self)
        self.bill_table.frame.grid(row=0, column=0, sticky="nsew")

        # ================= ACTION SECTION =================
        action_frame = tk.Frame(self, bg=BG_COLOR)
        action_frame.grid(row=1, column=0, sticky="nsew")

        self.action_form = ActionForm(
            parent=action_frame,
            on_load=self.on_load,
            on_scan=self.on_scan,
            on_clear=self.on_clear
        )
        self.action_form.frame.pack(fill="both", expand=True)

    def show_empty_state(self):
        """Called when bill is cleared or not found."""
        self.bill_table.show_default()

    def show_bill_data(self, data):
        """Called when API returns bill information."""
        self.bill_table.render(data)