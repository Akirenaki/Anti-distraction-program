import cv2
import json
import os
import psutil
import pygetwindow as gw
from ultralytics import YOLO
import pygame
import time
from focus_sentinel import process_focus_data

def load_config():
    """Reads the configuration with a toggle state."""
    try:
        with open("config.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        # Default fallback if config is missing
        return {"youtube_allowed": False, "is_active": True}

def execute_nudge(decision_json, config):
    """Executes the nudge payload based on the decision output from the sentiel."""
    data = json.loads(decision_json)
    nudge_settings = config.get("nudge_settings", {})
    
    if data["action_code"] == "PLAY_SOUND":
        try:
            audio_path = nudge_settings.get("audio_path", "trumpet.mp3")
            if not os.path.exists(audio_path):
                print(f"Audio file not found at {audio_path}, make sure you set it in the GUI.")
                return
            pygame.mixer.init()
            pygame.mixer.music.load(audio_path) 
            pygame.mixer.music.play()
            
            # Wait for sound to play logic (depends on sound length)
            while pygame.mixer.music.get_busy(): 
                pygame.time.Clock().tick(10)
        except Exception as e:
            print(f"Error playing sound: {e}")
            
    elif data["action_code"] == "SHOW_MEME":
        try:
            image_path = nudge_settings.get("image_path", "stop_distraction.jpg")
            # Pops up an image window
            img = cv2.imread(image_path)
            if img is not None:
                cv2.imshow("WAKE UP!", img)
                cv2.waitKey(3000) # Show for 3 seconds
                cv2.destroyWindow("WAKE UP!")
            else:
                print(f"Meme image '{image_path}' not found. Set it in the GUI.")
        except Exception as e:
            print(f"Error showing meme: {e}")

def main():
    print("Loading YOLOv8 Model...")
    # Using 'yolov8n.pt' which is the nano model - fastest for real-time inference
    model = YOLO("yolov8n.pt") 
    
    # Initialize webcam (0 is typically the default laptop camera)
    cap = cv2.VideoCapture(0)
    
    frame_count = 0
    # Process every 15th frame (which means 2 times a second if running at 30 FPS)
    process_interval = 15 
    
    print("\n[+] Focus Sentinel Bridge Started. Press 'q' to quit.")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab camera frame")
            break
            
        frame_count += 1
        
        # We only run the heavy AI inference every X frames
        if frame_count % process_interval == 0:
            config = load_config()
            is_active = config.get("is_active", True)
            youtube_allowed = config.get("youtube_allowed", False)
            distractions = config.get("distractions", ["Instagram", "TikTok", "Pinterest", "YouTube"])
            
            detected_object = ""
            best_confidence = 0.0
            
            # 1. Vision Input: OpenCV & YOLOv8
            if is_active:
                # Run YOLO on the current frame
                results = model(frame, verbose=False)
                
                # Check detections for a phone or mobile device
                for r in results:
                    for box in r.boxes:
                        class_id = int(box.cls[0])
                        class_name = model.names[class_id]
                        confidence = float(box.conf[0])
                        
                        if class_name == "cell phone" and confidence > best_confidence:
                            detected_object = "phone"
                            best_confidence = confidence

            # 2. Browser Monitoring: pygetwindow
            active_window_title = ""
            try:
                active_window = gw.getActiveWindow()
                if active_window is not None:
                    active_window_title = active_window.title
            except Exception:
                pass
                
            # 2.5. Process Monitoring: psutil
            running_processes = []
            try:
                # We fetch a list of all currently running process names
                for proc in psutil.process_iter(['name']):
                    try:
                        name = proc.info.get('name')
                        if name:
                            running_processes.append(name)
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        pass
            except Exception as e:
                pass
                
            # 3. Create the data packet and process logic
            packet = {
                "is_active": is_active,
                "camera_metadata": {
                    "object_detected": detected_object,
                    "confidence": best_confidence
                },
                "active_window_title": active_window_title,
                "running_processes": running_processes,
                "youtube_allowed": youtube_allowed,
                "distractions": distractions
            }
            
            # Use the logic component we created previously
            decision_json = process_focus_data(packet)
            decision = json.loads(decision_json)
            
            # Output the debug trace
            status = f"[{time.strftime('%H:%M:%S')}] Window: {active_window_title[:25]:<25} | "
            status += f"Phone Conf: {best_confidence:.2f} | Alert: {decision['alert_level']}"
            print(status)
            
            # 4. Execute the Nudge if necessary
            if decision["action_code"] != "NULL":
                print(f" -> Nudge Triggered: {decision['message']}")
                execute_nudge(decision_json, config)

        # Show the preview window directly from the raw camera frame so it runs smoothly
        cv2.imshow("Focus Sentinel Preview (Press 'q' to quit)", frame)
        
        # Keep window updated and watch for quit sequence
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Cleanup sequence
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
