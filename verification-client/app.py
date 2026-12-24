# app.py

import tkinter as tk
from ui.main_window import MainWindow

# Import the new separate hardware services
from services.gpio_service import init_gpio, cleanup_gpio
from services.lcd_service import update_lcd, clear_lcd

def main():
    # 1. Initialize Hardware Services
    # Initialize the Relay/Lock pins
    init_gpio()
    
    # Show a startup message on the physical LCD
    update_lcd("SYSTEM STARTING", "WAITING FOR BILL")
    
    root = tk.Tk()
    
    # Configure root window properties if needed (e.g., title)
    root.title("Automated Unlock System")
    
    app = MainWindow(root)
    
    try:
        # 2. Start the Tkinter loop
        root.mainloop()
    except Exception as e:
        print(f"❌ Application Error: {e}")
    finally:
        # 3. CRITICAL Cleanup: Runs when the window is closed
        print("🚀 Shutting down hardware services...")
        
        # Turn off the LCD backlight/clear text
        clear_lcd()
        
        # Release GPIO pins (turns off relay)
        cleanup_gpio()
        
        print("👋 Application exited safely.")

if __name__ == "__main__":
    print("🚀 Starting application...")
    main()