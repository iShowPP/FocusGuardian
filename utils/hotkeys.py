import keyboard

class HotkeyManager:
    def __init__(self, start_callback, stop_callback, reset_callback):
        self.start_callback = start_callback
        self.stop_callback = stop_callback
        self.reset_callback = reset_callback
        self._running = False
        
    def start_listening(self):
        if self._running:
            return
        
        self._running = True
        # Register hotkeys
        try:
            keyboard.add_hotkey('ctrl+alt+s', self.start_callback)
            keyboard.add_hotkey('ctrl+alt+q', self.stop_callback)
            keyboard.add_hotkey('ctrl+alt+r', self.reset_callback)
            print("Hotkeys registered: CTRL+ALT+S (Start), CTRL+ALT+Q (Stop), CTRL+ALT+R (Reset)")
        except Exception as e:
            print(f"Failed to register hotkeys. Make sure you run with adequate permissions. Error: {e}")

    def stop_listening(self):
        if not self._running:
            return
        self._running = False
        try:
            keyboard.unhook_all()
            print("Hotkeys unregistered.")
        except Exception as e:
            print(f"Error unhooking hotkeys: {e}")
