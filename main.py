import threading
import multiprocessing
import cv2
import time
import os
import sys

# Ensure proper paths for PyInstaller executable
if getattr(sys, 'frozen', False):
    os.chdir(sys._MEIPASS)

from utils.config import load_config, save_config
from utils.hotkeys import HotkeyManager
from vision.detector import VisionDetector
from vision.focus_tracker import FocusTracker
from ui.dashboard import Dashboard

def start_punishment_process():
    from ui.punishment_engine import run_punishment_mode
    run_punishment_mode()

class FocusGuardianApp:
    def __init__(self):
        print("Initializing Focus Guardian...")
        self.config = load_config()
        self.detector = VisionDetector()
        self.tracker = FocusTracker()
        
        self.ui = Dashboard(
            start_cb=self.start_monitoring,
            stop_cb=self.stop_monitoring,
            reset_cb=self.reset_timer
        )
        
        self.hotkeys = HotkeyManager(
            start_callback=self.start_monitoring,
            stop_callback=self.stop_monitoring,
            reset_callback=self.reset_timer
        )
        
        self.cap = None
        self.running = True
        self.punishment_process = None
        
        # Ensure cleanup on window close
        self.ui.protocol("WM_DELETE_WINDOW", self.shutdown)

    def start_monitoring(self):
        print("Starting monitoring... (Ctrl+Alt+S)")
        self.tracker.start_monitoring()
        
    def stop_monitoring(self):
        print("Stopping monitoring... (Ctrl+Alt+Q)")
        self.tracker.stop_monitoring()
        self._kill_punishment()
        
    def reset_timer(self):
        print("Resetting timer... (Ctrl+Alt+R)")
        self.tracker.reset_timer()
        
    def _kill_punishment(self):
        if self.punishment_process and self.punishment_process.is_alive():
            self.punishment_process.terminate()
            self.punishment_process.join()
            self.punishment_process = None

    def process_camera_loop(self):
        self.cap = cv2.VideoCapture(self.config["camera_index"])
        self.hotkeys.start_listening()
        
        def update():
            if not self.running:
                return
                
            ret, frame = self.cap.read()
            if not ret:
                self.ui.after(30, update) # Retry in 30ms
                return
                
            # Mirror frame for natural UI interaction
            frame = cv2.flip(frame, 1)

            if self.tracker.is_monitoring:
                det_result = self.detector.process_frame(frame, threshold=self.config["detection_sensitivity"])
                stats = self.tracker.update(det_result)
                
                self.ui.update_frame(det_result["annotated_frame"])
                self.ui.update_stats(stats, det_result["phone_conf"])
                
                if stats["state"] == "PUNISHMENT MODE":
                    if self.punishment_process is None or not self.punishment_process.is_alive():
                        self.punishment_process = multiprocessing.Process(target=start_punishment_process)
                        self.punishment_process.start()
                else:
                    self._kill_punishment()
            else:
                self.ui.update_frame(frame)
                stats = self.tracker.get_stats()
                # Update UI with 0 conf when not monitoring
                self.ui.update_stats(stats, 0.0)
                
            self.ui.after(30, update)

        # Kick off the camera processing loop
        self.ui.after(30, update)
        self.ui.mainloop()

    def shutdown(self):
        print("Shutting down Focus Guardian...")
        self.running = False
        self.hotkeys.stop_listening()
        if self.cap:
            self.cap.release()
        self._kill_punishment()
        
        final_stats = self.tracker.get_stats()
        self.config["total_focus_time_seconds"] += final_stats["total_focus_time"]
        self.config["total_distractions"] += final_stats["total_distractions"]
        
        if final_stats["longest_streak"] > self.config["longest_focus_streak_seconds"]:
            self.config["longest_focus_streak_seconds"] = final_stats["longest_streak"]
            
        save_config(self.config)
        self.ui.destroy()
        sys.exit(0)

if __name__ == "__main__":
    multiprocessing.freeze_support() # Important for executable builds
    app = FocusGuardianApp()
    app.process_camera_loop()
