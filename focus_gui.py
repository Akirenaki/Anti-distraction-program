import customtkinter as ctk
import json
import os
import shutil
from tkinter import filedialog
from PIL import Image

# Setup default appearance and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

CONFIG_PATH = "config.json"
ASSETS_DIR = "assets"

def ensure_assets_dir():
    if not os.path.exists(ASSETS_DIR):
        os.makedirs(ASSETS_DIR)

def load_config():
    if not os.path.exists(CONFIG_PATH):
        # Default config if not exists
        return {
            "is_active": True,
            "youtube_allowed": False,
            "distractions": ["Instagram", "TikTok", "Pinterest", "YouTube"],
            "nudge_settings": {
                "current_type": "audio",
                "audio_path": "assets/nudge_audio.mp3",
                "image_path": "assets/nudge_meme.jpg",
                "voice_enabled": False
            }
        }
    try:
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading config: {e}")
        return {}

def save_config(config_data):
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(config_data, f, indent=4)
    except Exception as e:
        print(f"Error saving config: {e}")

class FocusSentinelGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Load Existing Configuration
        ensure_assets_dir()
        self.config_data = load_config()

        # Window settings
        self.title("Focus Sentinel Dashboard")
        self.geometry("600x650")
        self.resizable(False, False)

        # ---------------- GRID CONFIGURATION ----------------
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # ---------------- HEADER ----------------
        self.header_label = ctk.CTkLabel(self, text="Focus Sentinel", font=ctk.CTkFont(size=24, weight="bold"))
        self.header_label.grid(row=0, column=0, columnspan=2, pady=(20, 10))

        # ---------------- GLOBAL TOGGLE ----------------
        self.global_toggle_var = ctk.BooleanVar(value=self.config_data.get("is_active", True))
        self.global_switch = ctk.CTkSwitch(
            self, text="System Active", 
            variable=self.global_toggle_var, 
            command=self.update_global_toggle,
            font=ctk.CTkFont(weight="bold")
        )
        self.global_switch.grid(row=1, column=0, columnspan=2, pady=10)

        # ---------------- DISTRACTION MANAGER ----------------
        self.distraction_frame = ctk.CTkFrame(self)
        self.distraction_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")

        self.dist_label = ctk.CTkLabel(self.distraction_frame, text="Distraction List", font=ctk.CTkFont(size=14, weight="bold"))
        self.dist_label.pack(pady=10)

        # Input and Add
        self.add_dist_frame = ctk.CTkFrame(self.distraction_frame, fg_color="transparent")
        self.add_dist_frame.pack(fill="x", padx=10, pady=5)
        
        self.dist_entry = ctk.CTkEntry(self.add_dist_frame, placeholder_text="e.g. Facebook")
        self.dist_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.add_btn = ctk.CTkButton(self.add_dist_frame, text="Add", width=50, command=self.add_distraction)
        self.add_btn.pack(side="right")

        # Scrollable list of distractions
        self.dist_scroll_frame = ctk.CTkScrollableFrame(self.distraction_frame, height=200)
        self.dist_scroll_frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        # YouTube Exception Toggle
        self.yt_toggle_var = ctk.BooleanVar(value=self.config_data.get("youtube_allowed", False))
        self.yt_toggle = ctk.CTkCheckBox(self.distraction_frame, text="Allow YouTube", variable=self.yt_toggle_var, command=self.update_youtube_toggle)
        self.yt_toggle.pack(pady=(0, 10))

        # ---------------- NUDGE CUSTOMIZER ----------------
        self.nudge_frame = ctk.CTkFrame(self)
        self.nudge_frame.grid(row=2, column=1, padx=20, pady=10, sticky="nsew")

        self.nudge_label = ctk.CTkLabel(self.nudge_frame, text="Nudge Customizer", font=ctk.CTkFont(size=14, weight="bold"))
        self.nudge_label.pack(pady=10)

        # Dropdown for Type
        self.nudge_type_label = ctk.CTkLabel(self.nudge_frame, text="Current Nudge:")
        self.nudge_type_label.pack(anchor="w", padx=10)
        
        nudge_settings = self.config_data.get("nudge_settings", {})
        current_nudge_val = nudge_settings.get("current_type", "audio")
        
        self.nudge_dropdown = ctk.CTkOptionMenu(
            self.nudge_frame, 
            values=["audio", "image", "voice"],
            command=self.update_nudge_type
        )
        self.nudge_dropdown.set(current_nudge_val)
        self.nudge_dropdown.pack(fill="x", padx=10, pady=5)

        # File Selectors: Audio
        self.audio_lbl = ctk.CTkLabel(self.nudge_frame, text="Audio File:")
        self.audio_lbl.pack(anchor="w", padx=10, pady=(15, 0))
        self.audio_btn = ctk.CTkButton(self.nudge_frame, text="Browse Audio (.mp3/.wav)", command=lambda: self.browse_file("audio"))
        self.audio_btn.pack(fill="x", padx=10, pady=5)

        # File Selectors: Image
        self.img_lbl = ctk.CTkLabel(self.nudge_frame, text="Image File (Meme):")
        self.img_lbl.pack(anchor="w", padx=10, pady=(10, 0))
        self.img_btn = ctk.CTkButton(self.nudge_frame, text="Browse Image (.jpg/.png)", command=lambda: self.browse_file("image"))
        self.img_btn.pack(fill="x", padx=10, pady=5)

        # Voice Toggle (Bonus setup)
        self.voice_var = ctk.BooleanVar(value=nudge_settings.get("voice_enabled", False))
        self.voice_toggle = ctk.CTkSwitch(self.nudge_frame, text="Enable Voice TTS Nudges", variable=self.voice_var, command=self.update_voice_toggle)
        self.voice_toggle.pack(pady=20, padx=10, anchor="w")

        # ---------------- SAVE BUTTON ----------------
        self.save_btn = ctk.CTkButton(self, text="Save Config Manually", fg_color="green", hover_color="dark green", command=lambda: save_config(self.config_data))
        self.save_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Populate GUI completely
        self.refresh_distraction_list()

    def update_global_toggle(self):
        self.config_data["is_active"] = self.global_toggle_var.get()
        save_config(self.config_data)

    def update_youtube_toggle(self):
        self.config_data["youtube_allowed"] = self.yt_toggle_var.get()
        save_config(self.config_data)

    def update_nudge_type(self, choice):
        if "nudge_settings" not in self.config_data:
            self.config_data["nudge_settings"] = {}
        self.config_data["nudge_settings"]["current_type"] = choice
        save_config(self.config_data)

    def update_voice_toggle(self):
        if "nudge_settings" not in self.config_data:
            self.config_data["nudge_settings"] = {}
        self.config_data["nudge_settings"]["voice_enabled"] = self.voice_var.get()
        save_config(self.config_data)

    def add_distraction(self):
        new_dist = self.dist_entry.get().strip()
        if new_dist:
            dist_list = self.config_data.get("distractions", [])
            # Avoid dupes
            if new_dist.lower() not in [d.lower() for d in dist_list]:
                dist_list.append(new_dist)
                self.config_data["distractions"] = dist_list
                save_config(self.config_data)
                self.dist_entry.delete(0, 'end')
                self.refresh_distraction_list()

    def delete_distraction(self, distraction_name):
        dist_list = self.config_data.get("distractions", [])
        if distraction_name in dist_list:
            dist_list.remove(distraction_name)
            self.config_data["distractions"] = dist_list
            save_config(self.config_data)
            self.refresh_distraction_list()

    def refresh_distraction_list(self):
        # Clear existing widgets
        for widget in self.dist_scroll_frame.winfo_children():
            widget.destroy()

        distractions = self.config_data.get("distractions", [])
        for d in distractions:
            row_frame = ctk.CTkFrame(self.dist_scroll_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=2)
            
            lbl = ctk.CTkLabel(row_frame, text=d, anchor="w")
            lbl.pack(side="left", padx=5, expand=True, fill="x")
            
            # Use default capture pattern with lambda
            del_btn = ctk.CTkButton(row_frame, text="Del", width=40, hover_color="red", command=lambda name=d: self.delete_distraction(name))
            del_btn.pack(side="right", padx=5)

    def browse_file(self, file_type):
        if file_type == "audio":
            filetypes = [("Audio Files", "*.mp3 *.wav *.ogg")]
            dest_name = "nudge_audio"
            config_key = "audio_path"
        elif file_type == "image":
            filetypes = [("Image Files", "*.jpg *.jpeg *.png")]
            dest_name = "nudge_meme"
            config_key = "image_path"
            
        src_path = filedialog.askopenfilename(title=f"Select {file_type} file", filetypes=filetypes)
        
        if src_path:
            # Figure out extension
            ext = os.path.splitext(src_path)[1]
            dest_filename = f"{dest_name}{ext}"
            dest_path = os.path.join(ASSETS_DIR, dest_filename)
            
            try:
                shutil.copy2(src_path, dest_path)
                # Store relative path
                rel_path = f"{ASSETS_DIR}/{dest_filename}"
                
                if "nudge_settings" not in self.config_data:
                    self.config_data["nudge_settings"] = {}
                self.config_data["nudge_settings"][config_key] = rel_path
                save_config(self.config_data)
                
                # Feedback
                tk_msg = f"Saved {file_type} to {rel_path}!"
                print(tk_msg)
            except Exception as e:
                print(f"Failed to copy file: {e}")

if __name__ == "__main__":
    app = FocusSentinelGUI()
    app.mainloop()
