import tkinter as tk


class StatusBar:

    def __init__(self, parent):
        self.label = tk.Label(parent, text="Ready",
                              font=("Arial", 14, "bold"))
        self.label.pack(pady=10)

    def update(self, text, color):
        self.label.config(text=text, fg=color)