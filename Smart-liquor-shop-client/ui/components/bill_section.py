import tkinter as tk
from tkinter import messagebox
from config import BG_COLOR  # Ensure BG_COLOR is imported
from ui.components.bill_search import BillSearch
from ui.components.bill_table import BillTable
from ui.components.action_form import ActionForm
from services.api_service import get_bill, validate_tag, assign_tag

class BillSection(tk.Frame):
    def __init__(self, parent, video_panel):
        # FIX 1: Change "white" to BG_COLOR
        super().__init__(parent, bg=BG_COLOR) 
        
        self.video_panel = video_panel
        
        # Grid Configuration
        self.grid_rowconfigure(0, weight=0) # Search
        self.grid_rowconfigure(1, weight=0) # Table
        self.grid_rowconfigure(2, weight=0) # Padding/Summary
        self.grid_rowconfigure(3, weight=1) # Action Form (Expand to fill bottom)
        self.grid_columnconfigure(0, weight=1)

        # 1. Top Search Bar
        self.search_bar = BillSearch(self, self.handle_load_bill, self.handle_clear)
        self.search_bar.frame.grid(row=0, column=0, sticky="ew")

        # 2. Middle Table
        self.bill_table = BillTable(self)
        self.bill_table.frame.grid(row=1, column=0, sticky="ew", pady=10)

        # 3. Action Form
        self.action_form = ActionForm(
            self, 
            video_panel=self.video_panel,
            validate_api_func=validate_tag,
            assign_tag_func=assign_tag,
            refresh_callback=self.handle_load_bill, 
            clear_callback=self.handle_clear
        )
        # FIX 2: sticky="nsew" so it fills the expanded weight of row 3
        self.action_form.frame.grid(row=3, column=0, sticky="nsew")

    def handle_load_bill(self, bill_no):
        if not bill_no: return
        res = get_bill(bill_no)
        
        if res.get("exists"):
            bill_data = res.get("bill", {})
            self.bill_table.render(bill_data)
            
            # Update and ensure it fills the space
            self.action_form.update_status(bill_no, bill_data.get("summary", {}))
            self.action_form.frame.grid(row=3, column=0, sticky="nsew") 
        else:
            messagebox.showwarning("Not Found", "Bill not found")
            self.handle_clear()

    def handle_clear(self):
        self.search_bar.clear()
        self.bill_table.show_default()
        self.action_form.hide_all() # Matches the function name in ActionForm