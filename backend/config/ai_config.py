import os
from dotenv import load_dotenv

load_dotenv()

AI_CONFIG = {
    "lessons": {
        "mode": "fallback",
        "use_fallback": True,
        "use_online": False,
        "use_offline": False
    },
    "words": {
        "mode": "offline",
        "use_fallback": True,
        "use_online": False,
        "use_offline": False
    },
    "translator": {
        "mode": "offline",
        "use_fallback": False,
        "use_online": False,
        "use_offline": True
    },
    "blitz": {
        "mode": "fallback",
        "use_fallback": True,
        "use_online": False,
        "use_offline": False
    }
}

def get_ai_mode(component):
    return AI_CONFIG.get(component, {}).get("mode", "fallback")

def set_ai_mode(component, mode):
    if component in AI_CONFIG:
        AI_CONFIG[component]["mode"] = mode
        AI_CONFIG[component]["use_fallback"] = (mode == "fallback")
        AI_CONFIG[component]["use_online"] = (mode == "online")
        AI_CONFIG[component]["use_offline"] = (mode == "offline")
        return True
    return False

def should_use_fallback(component):
    return AI_CONFIG.get(component, {}).get("use_fallback", True)

def should_use_online(component):
    return AI_CONFIG.get(component, {}).get("use_online", False)

def should_use_offline(component):
    return AI_CONFIG.get(component, {}).get("use_offline", False)

def get_all_configs():
    return AI_CONFIG