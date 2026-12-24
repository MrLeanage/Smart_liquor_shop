import tkinter as tk
from config import *
from utils.image_loader import load_image

# Component Imports
from ui.top_bar import TopBar
from ui.banner import Banner
from ui.components.bill_section import BillSection
from ui.components.video_panel import VideoPanel
#from services.gpio_service import init_hardware, cleanup_hardware

class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Liquor System")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.configure(bg=BG_COLOR)

        self.create_border()
        self.build_ui()

    def create_border(self):
        self.border_frame = tk.Frame(self.root, bg=BORDER_COLOR, padx=2, pady=2)
        self.border_frame.grid(row=0, column=0, sticky="nsew")

        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.main_frame = tk.Frame(self.border_frame, bg=BG_COLOR)
        self.main_frame.grid(row=0, column=0, sticky="nsew")

        self.border_frame.grid_rowconfigure(0, weight=1)
        self.border_frame.grid_columnconfigure(0, weight=1)

    def build_ui(self):
        # Top Bar fixed (weight 0), Content flexible (weight 1)
        self.main_frame.grid_rowconfigure(0, weight=0)
        self.main_frame.grid_rowconfigure(1, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        # 1. TOP BAR
        top_frame = tk.Frame(self.main_frame, bg=BG_COLOR)
        top_frame.grid(row=0, column=0, sticky="ew")
        TopBar(top_frame, load_image("assets/logo.png", LOGO_SIZE))

        # 2. CONTENT AREA
        content = tk.Frame(self.main_frame, bg=BG_COLOR)
        content.grid(row=1, column=0, sticky="nsew")

        # Column Config: Banner (Fixed) | Bill (Expand) | Video (Expand)
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=0, minsize=180) 
        content.grid_columnconfigure(1, weight=1)              
        content.grid_columnconfigure(2, weight=1)              

        # --- LEFT: Banner ---
        left_frame = tk.Frame(content, bg=BG_COLOR)
        left_frame.grid(row=0, column=0, sticky="nsew")
        left_frame.grid_propagate(False) 
        Banner(left_frame, "assets/banner.png")

        # --- MIDDLE: Bill Section ---
        middle_frame = tk.Frame(content, bg=BG_COLOR) 
        middle_frame.grid(row=0, column=1, sticky="nsew", padx=5)
        
        middle_frame.grid_rowconfigure(0, weight=1)
        middle_frame.grid_columnconfigure(0, weight=1)

        # --- RIGHT: Video Panel ---
        right_frame = tk.Frame(content, bg=BG_COLOR)
        right_frame.grid(row=0, column=2, sticky="nsew")
        
        right_frame.grid_rowconfigure(0, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        # Initialize Video Panel
        self.video_panel = VideoPanel(right_frame)
        video_target = getattr(self.video_panel, 'frame', self.video_panel)
        video_target.grid(row=0, column=0, sticky="nsew")

        # Initialize Bill Section
        # This will contain the ActionForm which we want to fill the bottom space
        self.bill_section = BillSection(middle_frame, video_panel=self.video_panel)
        # CHANGED: sticky="nsew" to fill the entire column height
        self.bill_section.grid(row=0, column=0, sticky="nsew")

        # --- CRITICAL HANDSHAKE ---
        # Linking components for security logic
        if hasattr(self.bill_section, 'action_form'):
            self.video_panel.action_form = self.bill_section.action_form

    def run(self):
        self.root.mainloop()