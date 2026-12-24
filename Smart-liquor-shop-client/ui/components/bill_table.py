import tkinter as tk
import os
from PIL import Image, ImageTk

class BillTable:
    def __init__(self, parent):
        # ================= ROOT FRAME =================
        # Height 500 to ensure enough room for the table + the new 2-row summary
        self.frame = tk.Frame(parent, bg="white", height=380)
        self.frame.grid(row=0, column=0, sticky="nsew")
        
        self.frame.grid_propagate(False)

        # Row 0: Table (Expands) | Row 1: Integrated Summary (Fixed)
        self.frame.grid_rowconfigure(0, weight=1)
        self.frame.grid_rowconfigure(1, weight=0)
        self.frame.grid_columnconfigure(0, weight=1)

        # ================= 1. IMAGE VIEW (EMPTY STATE) =================
        self.image_label = tk.Label(self.frame, bg="white", anchor="nw")
        self.original_img = None
        self.tk_img = None

        # ================= 2. TABLE VIEW (DATA STATE) =================
        self.table_container = tk.Frame(self.frame, bg="white")
        self.canvas = tk.Canvas(self.table_container, bg="white", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.table_container, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg="white")

        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width))

        # ================= 3. INTEGRATED SUMMARY FOOTER =================
        self.footer = tk.Frame(self.frame, bg="white", pady=10, padx=15, bd=1, relief="flat")
        # Row 1 is the footer area
        self.footer.grid_columnconfigure(0, weight=1)
        self.footer.grid_columnconfigure(1, weight=1)

        # --- Footer Row 1: Date (Left) & Total (Right) ---
        self.date_lbl = tk.Label(self.footer, text="Billed Date: --", bg="white", 
                                 fg="#666", font=("Arial", 9, "bold"))
        self.date_lbl.grid(row=0, column=0, sticky="w")

        self.total_lbl = tk.Label(self.footer, text="Total: Rs. 0.00", bg="white", 
                                  fg="#2196f3", font=("Arial", 12, "bold"))
        self.total_lbl.grid(row=0, column=1, sticky="e")

        # --- Footer Row 2: Bottle Counts ---
        self.counts_frame = tk.Frame(self.footer, bg="#f8f9fa", pady=8)
        self.counts_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        
        for i in range(3): self.counts_frame.grid_columnconfigure(i, weight=1)

        self.summary_labels = {}
        self.summary_labels["qty"] = self._create_stat_box(self.counts_frame, "Total Bottles", 0)
        self.summary_labels["unlocked"] = self._create_stat_box(self.counts_frame, "Unlocked", 1)
        self.summary_labels["remaining"] = self._create_stat_box(self.counts_frame, "Remaining", 2)

        self.frame.bind("<Configure>", self._on_resize)
        self.show_default()

    def _create_stat_box(self, parent, label_text, col):
        container = tk.Frame(parent, bg="#f8f9fa")
        container.grid(row=0, column=col, sticky="nsew")
        tk.Label(container, text=label_text, bg="#f8f9fa", fg="#888", font=("Arial", 12, "bold")).pack()
        val_lbl = tk.Label(container, text="0", bg="#f8f9fa", fg="black", font=("Arial", 16, "bold"))
        val_lbl.pack()
        return val_lbl

    def _on_resize(self, event=None):
        if self.original_img and self.image_label.winfo_exists():
            w, h = self.frame.winfo_width(), self.frame.winfo_height()
            if w <= 10 or h <= 10: w, h = 400, 400 
            img_w, img_h = self.original_img.size
            ratio = min(w / img_w, h / img_h)
            resized = self.original_img.resize((int(img_w * ratio), int(img_h * ratio)), Image.Resampling.LANCZOS)
            self.tk_img = ImageTk.PhotoImage(resized)
            self.image_label.config(image=self.tk_img)

    def show_default(self):
        self.table_container.grid_forget()
        self.footer.grid_forget()
        self.image_label.grid(row=0, column=0, rowspan=2, sticky="nw")
        
        path = os.path.join("assets", "scan_me.jpg") 
        if os.path.exists(path):
            self.original_img = Image.open(path)
            self._on_resize()

    def render(self, bill_data):
        """Hides image, shows table and updated summary."""
        self.image_label.grid_forget()
        
        # 1. Show the containers
        self.table_container.grid(row=0, column=0, sticky="nsew")
        self.footer.grid(row=1, column=0, sticky="ew")

        # 2. Pack the canvas if it isn't already
        if not self.canvas.winfo_ismapped():
            self.canvas.pack(side="left", fill="both", expand=True)
            self.scrollbar.pack(side="right", fill="y")

        # 3. Clear old data
        for child in self.scroll_frame.winfo_children():
            child.destroy()

        # 4. Define column weights for the scrollable frame
        self.scroll_frame.grid_columnconfigure(0, weight=4) # Name
        self.scroll_frame.grid_columnconfigure(1, weight=1) # Qty
        self.scroll_frame.grid_columnconfigure(2, weight=2) # Price
        self.scroll_frame.grid_columnconfigure(3, weight=2) # Total

        # 5. Render Headers (Row 0)
        header_bg = "#f8f8f8"
        headers = [("Item Name", 0, "w"), ("Qty", 1, "center"), ("Price", 2, "center"), ("Total", 3, "center")]
        for text, col, anchor in headers:
            tk.Label(self.scroll_frame, text=text, font=("Arial", 10, "bold"), 
                     bg=header_bg, anchor=anchor, padx=15, pady=10).grid(row=0, column=col, sticky="ew")

        # 6. Render Data Rows
        items = bill_data.get("items", [])
        curr = 1
        for item in items:
            # Data cells
            self._create_cell(curr, 0, item.get('name', 'N/A'), "w")
            self._create_cell(curr, 1, item.get('quantity', '0'), "center")
            
            # Formatting numbers
            u_price = item.get('unitPrice', 0)
            t_price = item.get('totalAmount', 0)
            self._create_cell(curr, 2, f"{u_price:,.2f}", "center")
            self._create_cell(curr, 3, f"{t_price:,.2f}", "center")
            
            curr += 1
            # Separator Line
            tk.Frame(self.scroll_frame, bg="#f0f0f0", height=1).grid(row=curr, column=0, columnspan=4, sticky="ew", padx=10)
            curr += 1

        # --- CRITICAL FIX: Update Scroll Region ---
        # We wait a split second for Tkinter to draw the rows, then tell the canvas how big it is.
        self.scroll_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

        # 7. Update Summary Section
        summary = bill_data.get("summary", {})
        total_price = sum(i.get('totalAmount', 0) for i in items)
        
        self.date_lbl.config(text=f"Billed Date: {bill_data.get('billDate', 'N/A')}")
        self.total_lbl.config(text=f"Total: Rs. {total_price:,.2f}")
        
        self.summary_labels["qty"].config(text=str(summary.get("totalItems", "0")))
        self.summary_labels["unlocked"].config(text=str(summary.get("unlockedItems", "0")))
        self.summary_labels["remaining"].config(text=str(summary.get("lockedItems", "0")))

    def _create_cell(self, row, col, text, anchor):
        tk.Label(self.scroll_frame, text=str(text), bg="white", anchor=anchor, 
                 font=("Arial", 10), padx=15, pady=8).grid(row=row, column=col, sticky="ew")