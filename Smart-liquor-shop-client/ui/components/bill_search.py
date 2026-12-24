import tkinter as tk
from config import BG_COLOR

class BillSearch:
    def __init__(self, parent, on_load, on_clear):
        # 1. Main Frame
        self.frame = tk.Frame(parent, bg=BG_COLOR, pady=10)
        
        # Column 1 (Entry) takes all extra space
        self.frame.grid_columnconfigure(1, weight=1)

        # 2. Label - BILL BARCODE
        tk.Label(self.frame, text="BILL BARCODE", fg="white", bg=BG_COLOR, 
                 font=("Arial", 10, "bold")).grid(row=0, column=0, padx=(15, 10), sticky="w")

        # 3. Text Box
        self.entry = tk.Entry(
            self.frame, 
            font=("Arial", 14), 
            bd=0, 
            bg="white",
            highlightthickness=10, 
            highlightbackground="white", 
            highlightcolor="white",
            insertbackground="black"
        )
        self.entry.grid(row=0, column=1, sticky="ew")

        # Bind the Enter key
        self.entry.bind("<Return>", lambda e: on_load(self.get_value()))

        # 4. The Search Icon (Column 2)
        # We keep the background white to match the entry box
        self.icon_search = tk.Label(
            self.frame, 
            text="🔍", 
            bg="white",         
            fg="#2196f3",       
            font=("Arial", 18), 
            cursor="hand2",     
            padx=10
        )
        self.icon_search.grid(row=0, column=2, sticky="nsew")

        # 5. The Clear Button (Column 3)
        # Background changed to light grey (#eeeeee)
        self.btn_clear = tk.Label(
            self.frame,
            text="CLEAR",
            bg="#eeeeee",
            fg="#2196f3", 
            font=("Arial", 9, "bold"),
            cursor="hand2",
            padx=15
        )
        self.btn_clear.grid(row=0, column=3, sticky="nsew", padx=(0, 15))

        # --- BINDINGS ---
        # Search Bindings
        self.icon_search.bind("<Button-1>", lambda e: on_load(self.get_value()))
        self.icon_search.bind("<Enter>", lambda e: self.icon_search.config(bg="#f0f0f0"))
        self.icon_search.bind("<Leave>", lambda e: self.icon_search.config(bg="white"))

        # Clear Bindings (Light Grey Theme)
        self.btn_clear.bind("<Button-1>", lambda e: on_clear())
        
        # Hover: Darken the grey slightly (#e0e0e0)
        self.btn_clear.bind("<Enter>", lambda e: self.btn_clear.config(bg="#e0e0e0", fg="#1976d2")) 
        
        # Leave: Back to light grey (#eeeeee)
        self.btn_clear.bind("<Leave>", lambda e: self.btn_clear.config(bg="#eeeeee", fg="#2196f3"))
    def get_value(self):
        return self.entry.get().strip()

    def clear(self):
        self.entry.delete(0, tk.END)
        self.entry.focus()