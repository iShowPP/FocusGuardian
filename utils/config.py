import json
import os

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "detection_sensitivity": 0.60,
    "spam_speed_multiplier": 1.0,
    "camera_index": 0,
    "total_focus_time_seconds": 0,
    "total_distractions": 0,
    "longest_focus_streak_seconds": 0
}

def load_config():
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_FILE, "r") as f:
            config = json.load(f)
            # Ensure all default keys exist
            for k, v in DEFAULT_CONFIG.items():
                if k not in config:
                    config[k] = v
            return config
    except Exception as e:
        print(f"Error loading config: {e}. Using defaults.")
        return dict(DEFAULT_CONFIG)

def save_config(config_data):
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config_data, f, indent=4)
    except Exception as e:
        print(f"Error saving config: {e}")

def update_stat(key, value):
    config = load_config()
    config[key] = value
    save_config(config)
