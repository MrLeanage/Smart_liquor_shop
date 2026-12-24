import tkinter as tk
from PIL import Image, ImageTk
import cv2
import os
from ultralytics import YOLO

# --- Conditional Import for Raspberry Pi ---
try:
    from picamera2 import Picamera2
    HAS_PICAMERA = True
except (ImportError, ModuleNotFoundError):
    HAS_PICAMERA = False

class VideoPanel:
    def __init__(self, parent):
        # 1. FIXED SIZE CONTAINER
        # Set a fixed width/height here to prevent the UI from jumping
        self.WIDTH = 520
        self.HEIGHT = 480
        
        self.frame = tk.Frame(parent, bg="black", width=self.WIDTH, height=self.HEIGHT)
        self.frame.grid_propagate(False) # Prevents child widgets from resizing this frame
        self.frame.pack_propagate(False) # Prevents child widgets from resizing this frame
        
        self.action_form = None 
        
        # --- YOLO Setup ---
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.MODEL_PATH = os.path.join(current_dir, "..", "..", "assets", "models", "yolo11n.pt")
        
        try:
            self.model = YOLO(self.MODEL_PATH)
        except Exception as e:
            print(f"⚠️ YOLO Load Error: {e}")
            self.model = None

        # --- UI Elements ---
        # Anchor="center" ensures the text/video stays in the middle of the black box
        self.video_label = tk.Label(self.frame, text="CAMERA STANDBY", fg="white", 
                                   bg="black", font=("Arial", 12), anchor="center")
        self.video_label.pack(fill="both", expand=True)

        self.picam2 = None  
        self.cap = None     
        self.is_running = False

    def start_camera(self):
        if self.is_running:
            return

        self.video_label.config(text="STARTING CAMERA...", fg="white")
        self.frame.update() 

        if HAS_PICAMERA:
            try:
                if self.picam2:
                    self.picam2.stop()
                
                self.picam2 = Picamera2()
                # Use a standard config but we will resize in update_video if needed
                config = self.picam2.create_preview_configuration(main={"size": (self.WIDTH, self.HEIGHT), "format": "RGB888"})
                self.picam2.configure(config)
                self.picam2.start()
                
                self.is_running = True
                self.update_video()
            except Exception as e:
                self.video_label.config(text=f"Camera Error: {e}")
        else:
            self.cap = cv2.VideoCapture(0)
            # Set hardware resolution if possible to match our UI
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.HEIGHT)
            
            if self.cap.isOpened():
                self.is_running = True
                self.update_video()
            else:
                self.video_label.config(text="Webcam Not Found")

    def stop_camera(self):
        self.is_running = False
        if HAS_PICAMERA and self.picam2:
            self.picam2.stop()
            self.picam2 = None
        if self.cap:
            self.cap.release()
            self.cap = None
        
        if self.action_form:
            self.action_form.set_blocked(False)
            
        self.video_label.config(image="", text="CAMERA PAUSED")

    def update_video(self):
        if not self.is_running:
            return

        try:
            frame = None
            if HAS_PICAMERA and self.picam2:
                frame = self.picam2.capture_array()
            elif self.cap:
                ret, frame = self.cap.read()
                if ret:
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            if frame is None:
                return

            # 2. RUN DETECTION
            bottle_count = 0
            if self.model:
                results = self.model(frame, imgsz=320, conf=0.4, verbose=False)
                for r in results:
                    for box in r.boxes:
                        if int(box.cls[0]) == 39:
                            bottle_count += 1
                            b = box.xyxy[0].to('cpu').detach().numpy().copy()
                            x1, y1, x2, y2 = map(int, b)
                            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                            cv2.putText(frame, f"BOTTLE {bottle_count}", (x1, y1 - 10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            if self.action_form:
                self.action_form.set_blocked(bottle_count > 1)

            # 3. FIT IMAGE TO UI SIZE
            # This prevents the frame from expanding the UI
            img = Image.fromarray(frame)
            # Use Resampling.LANCZOS for high quality or NEAREST for speed on Pi
            img = img.resize((self.WIDTH, self.HEIGHT), Image.Resampling.LANCZOS)
            
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)

            self.video_label.after(10, self.update_video)

        except Exception as e:
            print(f"❌ Detection Loop Error: {e}")
            self.video_label.after(100, self.update_video)