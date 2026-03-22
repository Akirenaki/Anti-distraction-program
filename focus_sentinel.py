import json

def process_focus_data(packet: dict) -> str:
    """
    Processes an input data packet and returns a JSON string based on Focus Sentinel logic.
    
    Expected packet format:
    {
        "is_active": bool,
        "camera_metadata": {
            "object_detected": str,
            "confidence": float
        },
        "active_window_title": str,
        "running_processes": list,
        "youtube_allowed": bool
    }
    """
    # 1. State Check: Verify if is_active is TRUE
    if not packet.get("is_active", False):
        return json.dumps({
            "alert_level": "NONE",
            "trigger_source": "NONE",
            "nudge_type": "NONE",
            "message": "SYSTEM_IDLE",
            "action_code": "NULL"
        })
    
    # 2. Visual Analysis: Check for phone presence
    camera_data = packet.get("camera_metadata", {})
    obj_detected = camera_data.get("object_detected", "").lower()
    confidence = camera_data.get("confidence", 0.0)
    
    if obj_detected in ["phone", "mobile device"] and confidence > 0.7:
        return json.dumps({
            "alert_level": "HIGH",
            "trigger_source": "CAMERA",
            "nudge_type": "AUDIO", 
            "message": "Put the phone down! Focus mode is active.",
            "action_code": "PLAY_SOUND"
        })
        
    # 3. Browser & Process Analysis: Check against distractions
    window_title = packet.get("active_window_title", "")
    running_processes = packet.get("running_processes", [])
    youtube_allowed = packet.get("youtube_allowed", False)
    
    # Use dynamic distractions from packet, fallback to default if not provided
    distraction_list = packet.get("distractions", ["Instagram", "TikTok", "Pinterest", "YouTube"])
    
    for distraction in distraction_list:
        distraction_lower = distraction.lower()
        
        # A. Check active window title
        if distraction_lower in window_title.lower():
            # CRITICAL TOGGLE: Ignore YouTube if allowed
            if distraction_lower == "youtube" and youtube_allowed:
                continue 
            
            # Browser distraction found
            return json.dumps({
                "alert_level": "LOW",
                "trigger_source": "BROWSER",
                "nudge_type": "IMAGE", 
                "message": f"Caught you on {distraction}! Time to get back to work.",
                "action_code": "SHOW_MEME"
            })
            
        # B. Check running processes
        for process_name in running_processes:
            if distraction_lower in process_name.lower():
                if distraction_lower == "youtube" and youtube_allowed:
                    continue
                    
                return json.dumps({
                    "alert_level": "LOW",
                    "trigger_source": "PROCESS",
                    "nudge_type": "IMAGE", 
                    "message": f"Caught you running {distraction}! Time to get back to work.",
                    "action_code": "SHOW_MEME"
                })
            
    # Default to focused state if active but no distractions found
    return json.dumps({
        "alert_level": "NONE",
        "trigger_source": "NONE",
        "nudge_type": "NONE",
        "message": "Great job focusing!",
        "action_code": "NULL"
    })

if __name__ == "__main__":
    # Example 1: Idle
    print("Example 1 (Idle):")
    print(process_focus_data({"is_active": False}))
    
    # Example 2: Phone detected
    print("\nExample 2 (Phone detect):")
    print(process_focus_data({
        "is_active": True,
        "camera_metadata": {"object_detected": "phone", "confidence": 0.85},
        "active_window_title": "VS Code",
        "youtube_allowed": False
    }))
    
    # Example 3: YouTube watching (not allowed)
    print("\nExample 3 (YouTube - Not Allowed):")
    print(process_focus_data({
        "is_active": True,
        "camera_metadata": {"object_detected": "coffee mug", "confidence": 0.9},
        "active_window_title": "Funny Cats - YouTube",
        "youtube_allowed": False
    }))
    
    # Example 4: YouTube watching (allowed)
    print("\nExample 4 (YouTube - Allowed):")
    print(process_focus_data({
        "is_active": True,
        "camera_metadata": {"object_detected": "face", "confidence": 0.9},
        "active_window_title": "Coding Tutorial - YouTube",
        "youtube_allowed": True
    }))
