import customtkinter as ctk
import cv2
from PIL import Image

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class Dashboard(ctk.CTk):
    def __init__(self, start_cb, stop_cb, reset_cb):
        super().__init__()
        
        self.title("Focus Guardian - Anti-Distraction AI")
        self.geometry("900x600")
        
        self.start_cb = start_cb
        self.stop_cb = stop_cb
        self.reset_cb = reset_cb
        
        # UI Setup
        self._build_ui()
        
    def _build_ui(self):
        # Configure grid
        self.grid_columnconfigure(0, weight=3) # Camera view
        self.grid_columnconfigure(1, weight=1) # Panel
        self.grid_rowconfigure(0, weight=1)
        
        # Left frame: Video
        self.video_frame = ctk.CTkFrame(self, corner_radius=10)
        self.video_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        self.video_label = ctk.CTkLabel(self.video_frame, text="Starting Camera...")
        self.video_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Right frame: Stats & Controls
        self.panel = ctk.CTkFrame(self, corner_radius=10)
        self.panel.grid(row=0, column=1, padx=(0,10), pady=10, sticky="nsew")
        
        # Status
        self.status_label = ctk.CTkLabel(self.panel, text="STOPPED", font=("Roboto", 20, "bold"))
        self.status_label.pack(pady=(20, 10))
        
        # Timer
        self.timer_label = ctk.CTkLabel(self.panel, text="FOCUS TIME: 00:00", font=("Roboto", 24, "bold"), text_color="#00ff00")
        self.timer_label.pack(pady=10)
        
        # Distractions
        self.distractions_label = ctk.CTkLabel(self.panel, text="Distractions: 0", font=("Roboto", 14))
        self.distractions_label.pack(pady=5)
        
        # Buttons
        self.btn_frame = ctk.CTkFrame(self.panel, fg_color="transparent")
        self.btn_frame.pack(pady=20, fill="x")
        
        self.btn_start = ctk.CTkButton(self.btn_frame, text="Start (C+A+S)", command=self.start_cb, fg_color="#28a745", hover_color="#218838")
        self.btn_start.pack(pady=5, padx=20, fill="x")
        
        self.btn_stop = ctk.CTkButton(self.btn_frame, text="Stop (C+A+Q)", command=self.stop_cb, fg_color="#dc3545", hover_color="#c82333")
        self.btn_stop.pack(pady=5, padx=20, fill="x")
        
        self.btn_reset = ctk.CTkButton(self.btn_frame, text="Reset (C+A+R)", command=self.reset_cb)
        self.btn_reset.pack(pady=5, padx=20, fill="x")
        
        # Confidence
        self.conf_label = ctk.CTkLabel(self.panel, text="Phone Conf: 0.0%", font=("Roboto", 12))
        self.conf_label.pack(side="bottom", pady=20)
        
    def update_frame(self, cv_img):
        if cv_img is None:
            return
        # Convert BGR to RGB
        cv_img_rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        
        h, w, _ = cv_img_rgb.shape
        aspect = w / h
        new_w = 600
        new_h = int(new_w / aspect)
        cv_img_resized = cv2.resize(cv_img_rgb, (new_w, new_h))
        
        img = Image.fromarray(cv_img_resized)
        ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(new_w, new_h))
        self.video_label.configure(image=ctk_img, text="")
        
    def update_stats(self, stats, phone_conf):
        state = stats["state"]
        focus_time = int(stats["current_focus_time"])
        distractions = stats["total_distractions"]
        
        mins, secs = divmod(focus_time, 60)
        self.timer_label.configure(text=f"FOCUS TIME: {mins:02d}:{secs:02d}")
        
        self.status_label.configure(text=state)
        if state == "STUDYING":
            self.status_label.configure(text_color="#00ff00") # Green
        elif state == "PHONE DETECTED" or state == "PUNISHMENT MODE":
            self.status_label.configure(text_color="#ff0000") # Red
        else:
            self.status_label.configure(text_color="#ffffff") # White
            
        self.distractions_label.configure(text=f"Distractions: {distractions}")
        
        if "PUNISHMENT" in state or "PHONE" in state:
            self.conf_label.configure(text=f"Phone Conf: {phone_conf*100:.1f}%", text_color="#ff0000")
        else:
            self.conf_label.configure(text=f"Phone Conf: {phone_conf*100:.1f}%", text_color="#ffffff")
