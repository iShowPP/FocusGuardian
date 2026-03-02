import time

class FocusTracker:
    def __init__(self):
        self.state = "MONITORING STOPPED" # Options: MONITORING STOPPED, STUDYING, PHONE DETECTED, PUNISHMENT MODE
        self.current_focus_time = 0.0
        self.last_update_time = time.time()
        self.total_focus_time = 0.0
        self.longest_streak = 0.0
        self.total_distractions = 0
        self.is_monitoring = False
        
    def start_monitoring(self):
        self.is_monitoring = True
        self.state = "STUDYING"
        self.current_focus_time = 0.0
        self.last_update_time = time.time()
        
    def stop_monitoring(self):
        self.is_monitoring = False
        self.state = "MONITORING STOPPED"
        
    def reset_timer(self):
        self.current_focus_time = 0.0
        self.last_update_time = time.time()
        if self.is_monitoring:
            self.state = "STUDYING"

    def update(self, detection_result):
        now = time.time()
        dt = now - self.last_update_time
        self.last_update_time = now
        
        if not self.is_monitoring:
            return self.get_stats()
            
        # State machine logic
        if self.state == "PUNISHMENT MODE":
            if not detection_result["cell phone"]:
                # Phone removed, return to studying
                self.state = "STUDYING"
                self.current_focus_time = 0.0
        else:
            if detection_result["cell phone"]:
                self.state = "PUNISHMENT MODE"
                self.total_distractions += 1
                self.current_focus_time = 0.0
            else:
                self.state = "STUDYING"
                self.current_focus_time += dt
                self.total_focus_time += dt
                if self.current_focus_time > self.longest_streak:
                    self.longest_streak = self.current_focus_time
                    
        return self.get_stats()
        
    def get_stats(self):
        return {
            "state": self.state,
            "current_focus_time": self.current_focus_time,
            "total_focus_time": self.total_focus_time,
            "longest_streak": self.longest_streak,
            "total_distractions": self.total_distractions,
            "is_monitoring": self.is_monitoring
        }
