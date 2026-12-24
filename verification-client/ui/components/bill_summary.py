import tkinter as tk

class BillSummary(tk.Frame):
    def __init__(self, parent):
        # Initialize as a tk.Frame directly
        super().__init__(parent, bg="white", pady=15, padx=20)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.stats = {}

        # --- ROW 1: Date (Left) & Total (Right) ---
        # Date
        self.date_lbl = tk.Label(self, text="Billed Date: --", bg="white", 
                                 fg="#666", font=("Arial", 10, "bold"), anchor="w")
        self.date_lbl.grid(row=0, column=0, sticky="w")

        # Total
        self.total_lbl = tk.Label(self, text="Total: Rs. 0.00", bg="white", 
                                  fg="#2196f3", font=("Arial", 14, "bold"), anchor="e")
        self.total_lbl.grid(row=0, column=1, sticky="e")

        # --- ROW 2: Bottle Stats Container ---
        self.stats_row = tk.Frame(self, bg="#fcfcfc", pady=10, bd=1, relief="flat")
        self.stats_row.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(15, 0))
        
        for i in range(3): self.stats_row.grid_columnconfigure(i, weight=1)

        self.stats["qty"] = self._create_count_box(self.stats_row, "Total Bottles", 0)
        self.stats["unlocked"] = self._create_count_box(self.stats_row, "Unlocked", 1)
        self.stats["remaining"] = self._create_count_box(self.stats_row, "Remaining", 2)

    def _create_count_box(self, parent, label_text, col):
        container = tk.Frame(parent, bg="#fcfcfc")
        container.grid(row=0, column=col, sticky="nsew")
        tk.Label(container, text=label_text, bg="#fcfcfc", fg="#888", font=("Arial", 9, "bold")).pack()
        val_lbl = tk.Label(container, text="0", bg="#fcfcfc", fg="black", font=("Arial", 12, "bold"))
        val_lbl.pack()
        return val_lbl

    def update_data(self, bill_data):
        """Maps specifically to your API structure"""
        summary = bill_data.get("summary", {})
        items = bill_data.get("items", [])
        total_val = sum(i.get('totalAmount', 0) for i in items)

        self.date_lbl.config(text=f"Billed Date: {bill_data.get('billDate', 'N/A')}")
        self.total_lbl.config(text=f"Total: Rs. {total_val:,.2f}")
        
        self.stats["qty"].config(text=str(summary.get("totalItems", "0")))
        self.stats["unlocked"].config(text=str(summary.get("unlockedItems", "0")))
        self.stats["remaining"].config(text=str(summary.get("lockedItems", "0")))

    def clear(self):
        self.date_lbl.config(text="Billed Date: --")
        self.total_lbl.config(text="Total: Rs. 0.00")
        self.stats["qty"].config(text="0")
        self.stats["unlocked"].config(text="0")
        self.stats["remaining"].config(text="0")