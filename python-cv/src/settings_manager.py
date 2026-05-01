"""
Settings Manager
Handles loading, saving and managing user settings
"""

import json
import os


class SettingsManager:
    def __init__(self, settings_file="settings.json"):
        """Initialize settings manager"""
        self.settings_file = settings_file
        self.default_settings = {
            "sensitivity": 1.0,      # Cursor speed multiplier (0.5 - 3.0)
            "smoothing_window": 5,   # Number of frames to average (3 - 15)
            "deadzone": 0.02,        # Minimum movement threshold (0.0 - 0.1)
            "click_threshold": 0.05, # Distance for click gesture (0.02 - 0.1)
            "auto_start": False,     # Start in live mode automatically
            "show_debug": True       # Show debug overlay
        }
        self.settings = self.load_settings()
    
    def load_settings(self):
        """Load settings from JSON file, or create with defaults"""
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    loaded = json.load(f)
                    # Merge with defaults (in case new settings were added)
                    settings = self.default_settings.copy()
                    settings.update(loaded)
                    print(f"Settings geladen: {self.settings_file}")
                    return settings
            except Exception as e:
                print(f"Fehler beim Laden der Settings: {e}")
                print("Verwende Standard-Einstellungen")
                return self.default_settings.copy()
        else:
            print("Keine Settings gefunden, erstelle Standard-Einstellungen")
            self.save_settings(self.default_settings)
            return self.default_settings.copy()
    
    def save_settings(self, settings=None):
        """Save settings to JSON file"""
        if settings is None:
            settings = self.settings
        
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f, indent=4)
            print(f"Settings gespeichert: {self.settings_file}")
            return True
        except Exception as e:
            print(f"Fehler beim Speichern der Settings: {e}")
            return False
    
    def get(self, key, default=None):
        """Get a setting value"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """Set a setting value"""
        self.settings[key] = value
    
    def update(self, new_settings):
        """Update multiple settings at once"""
        self.settings.update(new_settings)
        self.save_settings()
    
    def reset_to_defaults(self):
        """Reset all settings to default values"""
        self.settings = self.default_settings.copy()
        self.save_settings()
        print("Settings auf Standard zurueckgesetzt")



