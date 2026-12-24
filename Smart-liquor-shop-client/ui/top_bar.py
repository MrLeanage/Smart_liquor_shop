import tkinter as tk
from config import BG_COLOR, SYSTEM_NAME

class TopBar:
    def __init__(self, parent, logo):
        # Increased height slightly if needed, or keep at 70
        self.frame = tk.Frame(parent, bg="#001f02", height=70)
        self.frame.pack(fill="x")
        self.frame.pack_propagate(False)

        # CHANGE: We anchor this frame to the West ('w') to align left
        # We also add some padding (padx) so the logo isn't touching the very edge
        left_container = tk.Frame(self.frame, bg="#001f02")
        left_container.pack(side="left", anchor="w", padx=20)

        if logo:
            logo_label = tk.Label(left_container, image=logo, bg="#001f02")
            logo_label.image = logo
            logo_label.pack(side="left", padx=(0, 10)) # Padding only on the right of logo

        title = tk.Label(
            left_container,
            text=SYSTEM_NAME,
            fg="white",
            bg="#001f02",
            font=("Arial", 18, "bold")
        )
        title.pack(side="left")