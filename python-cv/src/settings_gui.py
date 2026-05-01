"""
Settings GUI
Tkinter-based settings window for adjusting cursor control parameters
"""

import tkinter as tk
from tkinter import ttk, messagebox
from settings_manager import SettingsManager


class SettingsGUI:
    def __init__(self):
        """Initialize settings GUI"""
        self.settings_manager = SettingsManager()
        self.window = None
        self.variables = {}
    
    def show(self):
        """Show settings window"""
        if self.window is not None and self.window.winfo_exists():
            self.window.lift()
            return
        
        # Create window
        self.window = tk.Toplevel() if tk._default_root else tk.Tk()
        self.window.title("Aura Presence - Einstellungen")
        self.window.geometry("500x600")
        self.window.resizable(False, False)
        
        # Main frame with padding
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title = ttk.Label(main_frame, text="Cursor-Steuerung Einstellungen", 
                         font=("Arial", 16, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        row = 1
        
        # Sensitivity Slider
        self._create_slider(main_frame, row, 
                           "Sensitivity (Geschwindigkeit):",
                           "sensitivity", 0.5, 3.0, 0.1,
                           "Wie schnell der Cursor reagiert (0.5x - 3x)")
        row += 3
        
        # Smoothing Slider
        self._create_slider(main_frame, row,
                           "Smoothing (Glaettung):",
                           "smoothing_window", 3, 15, 1,
                           "Anzahl Frames fuer Glaettung (3-15)")
        row += 3
        
        # Deadzone Slider
        self._create_slider(main_frame, row,
                           "Deadzone (Totzone):",
                           "deadzone", 0.0, 0.1, 0.01,
                           "Minimale Bewegung fuer Cursor-Update (0-10%)")
        row += 3
        
        # Click Threshold Slider
        self._create_slider(main_frame, row,
                           "Click-Schwellwert:",
                           "click_threshold", 0.02, 0.1, 0.01,
                           "Distanz fuer Click-Geste (2-10%)")
        row += 3
        
        # Separator
        sep = ttk.Separator(main_frame, orient='horizontal')
        sep.grid(row=row, column=0, columnspan=2, sticky='ew', pady=20)
        row += 1
        
        # Checkboxes
        self._create_checkbox(main_frame, row,
                             "Auto-Start (Live-Modus beim Start)",
                             "auto_start")
        row += 1
        
        self._create_checkbox(main_frame, row,
                             "Debug-Overlay anzeigen",
                             "show_debug")
        row += 1
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        # Save button
        save_btn = ttk.Button(button_frame, text="Speichern", 
                             command=self._save_settings, width=15)
        save_btn.grid(row=0, column=0, padx=5)
        
        # Reset button
        reset_btn = ttk.Button(button_frame, text="Zuruecksetzen", 
                              command=self._reset_settings, width=15)
        reset_btn.grid(row=0, column=1, padx=5)
        
        # Close button
        close_btn = ttk.Button(button_frame, text="Schliessen", 
                              command=self.window.destroy, width=15)
        close_btn.grid(row=0, column=2, padx=5)
        
        # Info text
        info_text = ("Hinweis: Aenderungen werden sofort uebernommen,\n"
                    "aber erst beim naechsten Start der App aktiv.")
        info_label = ttk.Label(main_frame, text=info_text, 
                              font=("Arial", 9), foreground="gray")
        info_label.grid(row=row+1, column=0, columnspan=2, pady=(0, 10))
    
    def _create_slider(self, parent, row, label_text, setting_key, 
                      min_val, max_val, resolution, description):
        """Create a slider with label and value display"""
        # Label
        label = ttk.Label(parent, text=label_text, font=("Arial", 10, "bold"))
        label.grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        
        # Description
        desc = ttk.Label(parent, text=description, font=("Arial", 8), 
                        foreground="gray")
        desc.grid(row=row+1, column=0, columnspan=2, sticky=tk.W)
        
        # Slider frame
        slider_frame = ttk.Frame(parent)
        slider_frame.grid(row=row+2, column=0, columnspan=2, sticky='ew', pady=5)
        
        # Get current value
        current_value = self.settings_manager.get(setting_key)
        
        # Value variable
        var = tk.DoubleVar(value=current_value)
        self.variables[setting_key] = var
        
        # Slider
        slider = ttk.Scale(slider_frame, from_=min_val, to=max_val, 
                          orient='horizontal', variable=var,
                          command=lambda v: value_label.config(text=f"{float(v):.2f}"))
        slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        # Value label
        value_label = ttk.Label(slider_frame, text=f"{current_value:.2f}", 
                               width=8, font=("Arial", 10))
        value_label.pack(side=tk.RIGHT)
    
    def _create_checkbox(self, parent, row, label_text, setting_key):
        """Create a checkbox"""
        current_value = self.settings_manager.get(setting_key)
        var = tk.BooleanVar(value=current_value)
        self.variables[setting_key] = var
        
        checkbox = ttk.Checkbutton(parent, text=label_text, variable=var)
        checkbox.grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=5)
    
    def _save_settings(self):
        """Save all settings"""
        new_settings = {}
        for key, var in self.variables.items():
            new_settings[key] = var.get()
        
        self.settings_manager.update(new_settings)
        messagebox.showinfo("Gespeichert", 
                          "Einstellungen wurden gespeichert!\n\n"
                          "Die Aenderungen werden beim naechsten\n"
                          "Start der App aktiv.")
    
    def _reset_settings(self):
        """Reset to default settings"""
        if messagebox.askyesno("Zuruecksetzen", 
                              "Moechtest du alle Einstellungen\n"
                              "auf Standard zuruecksetzen?"):
            self.settings_manager.reset_to_defaults()
            
            # Update UI
            for key, var in self.variables.items():
                var.set(self.settings_manager.get(key))
            
            messagebox.showinfo("Zurueckgesetzt", 
                              "Einstellungen wurden zurueckgesetzt!")


def main():
    """Test the settings GUI"""
    root = tk.Tk()
    root.withdraw()  # Hide root window
    
    gui = SettingsGUI()
    gui.show()
    
    root.mainloop()


if __name__ == "__main__":
    main()



