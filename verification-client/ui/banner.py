import tkinter as tk
from config import BG_COLOR
from PIL import Image, ImageTk

class Banner:
    def __init__(self, parent, image_path):
        # The frame that will contain the image
        self.frame = tk.Frame(parent, bg=BG_COLOR)
        self.frame.grid(row=0, column=0, sticky="nsew")

        # Force parent to let this frame fill the space
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)

        # Load the source image
        self.original_image = Image.open(image_path)

        # Label to display the image
        self.label = tk.Label(self.frame, bg=BG_COLOR)
        self.label.grid(row=0, column=0, sticky="nsew")

        # Ensure label fills the internal frame
        self.frame.grid_rowconfigure(0, weight=1)
        self.frame.grid_columnconfigure(0, weight=1)

        self.image = None
        self._resize_job = None
        
        # Bind the resize event
        self.frame.bind("<Configure>", self.on_resize)

    def on_resize(self, event):
        # Debounce: Cancel previous resize job if it exists
        if self._resize_job:
            self.frame.after_cancel(self._resize_job)

        # Capture dimensions now and process in 50ms
        self._resize_job = self.frame.after(50, lambda: self.resize_image(event.width, event.height))

    def resize_image(self, width, height):
        if width < 10 or height < 10:
            return

        # STRETCH FILL: Ignores aspect ratio to fit the narrow sidebar perfectly
        resized = self.original_image.resize(
            (width, height),
            Image.Resampling.LANCZOS
        )

        self.image = ImageTk.PhotoImage(resized)
        self.label.config(image=self.image)