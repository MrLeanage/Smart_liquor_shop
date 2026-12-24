import tkinter as tk
from tkinter import messagebox
from config import BG_COLOR

# Import the specific hardware services
from services.gpio_service import trigger_lock
from services.lcd_service import update_lcd

class ActionForm:
    def __init__(self, parent, video_panel, validate_api_func, assign_tag_func, refresh_callback, clear_callback):
        # Main container with theme background
        self.frame = tk.Frame(parent, bg=BG_COLOR, pady=20)
        
        self.video_panel = video_panel
        self.validate_api_func = validate_api_func
        self.assign_tag_func = assign_tag_func
        self.refresh_callback = refresh_callback
        self.clear_callback = clear_callback
        
        self.current_bill_no = None
        self.unblock_timer_id = None 
        self.is_counting_down = False 

        # --- 1. MAIN START BUTTON ---
        self.main_btn_canvas = self.create_rounded_button(
            self.frame, "START UNLOCKING", "#1976d2", self._handle_main_click, 240, 50, radius=10
        )

        # --- 2. VALIDATION UI ---
        self.val_frame = tk.Frame(self.frame, bg=BG_COLOR)
        self.row1 = tk.Frame(self.val_frame, bg=BG_COLOR)
        self.row1.pack(pady=10)
        
        tk.Label(self.row1, text="CAP BARCODE:", fg="white", bg=BG_COLOR, 
                 font=("Arial", 11, "bold")).pack(side="left", padx=10)
        
        self.cap_entry = tk.Entry(self.row1, font=("Arial", 14), width=18, 
                                  relief="flat", highlightthickness=2, 
                                  highlightbackground="#ffffff", highlightcolor="#1976d2")
        self.cap_entry.pack(side="left", padx=10)
        self.cap_entry.bind("<Return>", lambda e: self._handle_validate())

        self.row2 = tk.Frame(self.val_frame, bg=BG_COLOR)
        self.row2.pack(pady=15)
        
        self.validate_btn = self.create_rounded_button(
            self.row2, "VALIDATE", "#2e7d32", self._handle_validate, 150, 45, radius=10
        )
        self.validate_btn.pack(side="left", padx=10)
        
        self.pause_btn = self.create_rounded_button(
            self.row2, "PAUSE", "#d32f2f", self._handle_pause, 120, 45, radius=10
        )
        self.pause_btn.pack(side="left", padx=10)

        # --- 3. SECURITY OVERLAY ---
        self.overlay = tk.Frame(self.frame, bg="#1a1a1a")
        self.msg_container = tk.Frame(self.overlay, bg="#1a1a1a")
        self.msg_container.place(relx=0.5, rely=0.5, anchor="center")

        self.warning_lbl = tk.Label(self.msg_container, text="⚠️ SECURITY LOCK", 
                                    fg="#ff5252", bg="#1a1a1a", font=("Arial", 12, "bold"), 
                                    wraplength=400, justify="center")
        self.warning_lbl.pack(pady=5)
        
        self.countdown_lbl = tk.Label(self.msg_container, text="", 
                                      fg="white", bg="#1a1a1a", font=("Arial", 10))
        self.countdown_lbl.pack()

    def create_rounded_button(self, parent, text, color, command, width, height, radius=10):
        canvas = tk.Canvas(parent, width=width, height=height, bg=BG_COLOR, 
                           highlightthickness=0, cursor="hand2")
        canvas.create_oval(0, 0, radius*2, radius*2, fill=color, outline=color)
        canvas.create_oval(width-radius*2, 0, width, radius*2, fill=color, outline=color)
        canvas.create_oval(0, height-radius*2, radius*2, height, fill=color, outline=color)
        canvas.create_oval(width-radius*2, height-radius*2, width, height, fill=color, outline=color)
        canvas.create_rectangle(radius, 0, width-radius, height, fill=color, outline=color)
        canvas.create_rectangle(0, radius, width, height-radius, fill=color, outline=color)
        canvas.create_text(width/2, height/2, text=text, fill="white", 
                           font=("Arial", 10, "bold"), tags="btn_text")
        canvas.bind("<Button-1>", lambda e: command())
        return canvas

    def set_blocked(self, is_blocked):
        if is_blocked:
            if self.unblock_timer_id:
                self.frame.after_cancel(self.unblock_timer_id)
                self.unblock_timer_id = None
            self.is_counting_down = False
            self.overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.overlay.lift()
            
            msg, sub = "MULTIPLE BOTTLES DETECTED", "USE 1 AT A TIME"
            update_lcd(msg, sub)
            self.warning_lbl.config(text=f"⚠️ {msg}\n{sub}", fg="#ff5252")
            self.countdown_lbl.config(text="Security Lock Active")
        else:
            if self.overlay.winfo_ismapped() and not self.is_counting_down:
                self._run_unblock_countdown(10)

    def _run_unblock_countdown(self, seconds):
        self.is_counting_down = True
        if seconds > 0:
            update_lcd("SECURITY LOCK", f"RESUME IN {seconds}s")
            self.countdown_lbl.config(text=f"Resuming in {seconds}s...")
            self.unblock_timer_id = self.frame.after(1000, lambda: self._run_unblock_countdown(seconds - 1))
        else:
            self.overlay.place_forget()
            self.unblock_timer_id = None
            self.is_counting_down = False
            update_lcd("READY TO SCAN", "CENTER BOTTLE")

    def _handle_main_click(self):
        self.show_validation_ui()
        update_lcd("CAMERA STARTING", "SCAN CAP BARCODE")
        if self.video_panel:
            self.video_panel.start_camera()

    def _handle_validate(self):
        tag_id = self.cap_entry.get().strip()
        if not tag_id or not self.current_bill_no: return
        
        update_lcd("VALIDATING...", tag_id)
        
        val_res = self.validate_api_func(self.current_bill_no, tag_id)
        
        if val_res.get("success") and val_res.get("valid"):
            assign_res = self.assign_tag_func(self.current_bill_no, tag_id)
            if assign_res.get("success"):
                update_lcd("VALID TAG", "ASSIGNED OK")
                # Popup for confirmation on PC screen
                messagebox.showinfo("Success", "Bottle Unlocked Successfully!")
                self.cap_entry.delete(0, tk.END)
                self.refresh_callback(self.current_bill_no)
            else:
                update_lcd("ASSIGN ERROR", "CONTACT STAFF")
                messagebox.showerror("Error", assign_res.get("message"))
        else:
            update_lcd("INVALID TAG", "TRY AGAIN")
            messagebox.showerror("Validation Failed", "The scanned tag is invalid or already used.")

    def _handle_pause(self):
        self.val_frame.pack_forget()
        self.main_btn_canvas.pack(pady=20)
        update_lcd("PROCESS PAUSED", "RESUME LATER")
        if self.video_panel: 
            self.video_panel.stop_camera()

    def show_validation_ui(self):
        self.main_btn_canvas.pack_forget()
        self.val_frame.pack(expand=True)
        
        # 1. Ensure the widget is active
        self.cap_entry.config(state="normal")
        
        # 2. Lift it to the top of the stacking order
        self.cap_entry.lift()
        
        # 3. CRITICAL: Wait 100ms for the UI to draw, then FORCE focus
        # On Raspberry Pi, immediate focus() often fails because the widget isn't "mapped" yet
        self.frame.after(100, lambda: self.cap_entry.focus_force())
        
        # 4. Clear any ghost text
        self.cap_entry.delete(0, tk.END)

    def update_status(self, bill_no, summary):
        self.current_bill_no = bill_no
        total = summary.get("totalItems", 0)
        remaining = summary.get("lockedItems", 0)
        unlocked = summary.get("unlockedItems", 0)

        # ALL ITEMS DONE
        if bill_no and total > 0 and remaining == 0:
            update_lcd("GATE OPENING", "PLEASE PASS")
            
            def gate_finished():
                update_lcd("GATE CLOSED", "THANK YOU")
            
            trigger_lock(duration=5, on_complete=gate_finished)
            
            # Show final success popup before hiding UI
            self.hide_all()
            messagebox.showinfo("Complete", "All items processed. Gate is open!") 
            return
        
        if not bill_no or (total > 0 and remaining == 0):
            self.hide_all()
            return

        self.frame.grid(row=3, column=0, sticky="nsew")
        txt = "START UNLOCKING" if unlocked == 0 else "RESUME UNLOCKING"
        self.main_btn_canvas.itemconfig("btn_text", text=txt)
        
        if not self.val_frame.winfo_ismapped():
            self.main_btn_canvas.pack(pady=20)

    def hide_all(self):
        if self.video_panel: 
            self.video_panel.stop_camera()
        self.overlay.place_forget()
        self.val_frame.pack_forget()
        self.main_btn_canvas.pack_forget()
        self.frame.grid_forget()
        self.frame.update_idletasks()