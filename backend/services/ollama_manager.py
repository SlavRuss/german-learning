import subprocess
import time
import socket
import sys
import os
import psutil

class OllamaManager:
    def __init__(self):
        self.process = None
        self.max_performance = True

    def is_ollama_installed(self):
        try:
            result = subprocess.run(["ollama", "--version"], capture_output=True, text=True)
            return result.returncode == 0
        except FileNotFoundError:
            return False

    def is_ollama_running(self):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', 11434))
            sock.close()
            return result == 0
        except Exception:
            return False

    def is_model_installed(self, model_name="jobautomation/OpenEuroLLM-German"):
        try:
            result = subprocess.run(["ollama", "list"], capture_output=True, text=True)
            return model_name in result.stdout
        except Exception:
            return False

    def install_model(self, model_name="jobautomation/OpenEuroLLM-German"):
        print(f"Installing model {model_name}... This may take several minutes.")
        try:
            process = subprocess.Popen(["ollama", "pull", model_name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in process.stdout:
                print(f"[OLLAMA] {line.strip()}")
            process.wait()
            return process.returncode == 0
        except Exception as e:
            print(f"Error installing model: {e}")
            return False

    def start_ollama(self):
        if self.is_ollama_running():
            print("[OK] Ollama is already running")
            return True

        if not self.is_ollama_installed():
            print("[ERROR] Ollama is not installed!")
            print("   Download from https://ollama.com/download")
            return False

        print("Starting Ollama...")
        
        env = os.environ.copy()
        env["OLLAMA_NUM_GPU"] = "1"
        env["OLLAMA_GPU_OVERHEAD"] = "256"
        env["OLLAMA_MAX_VRAM"] = "3584"
        env["OLLAMA_MMANAGER"] = "lowvram"
        env["OLLAMA_FLASH_ATTENTION"] = "true"
        env["OLLAMA_KEEP_ALIVE"] = "30m0s"
        
        if self.max_performance:
            env["OLLAMA_NUM_PARALLEL"] = "1"
            env["OLLAMA_MAX_LOADED_MODELS"] = "1"
            env["OLLAMA_LOAD_TIMEOUT"] = "30m0s"

        try:
            self.process = subprocess.Popen(
                ["ollama", "serve"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                env=env,
                bufsize=0
            )
            
            for _ in range(30):
                if self.is_ollama_running():
                    print("[OK] Ollama started")
                    return True
                time.sleep(1)
            
            print("[WARNING] Ollama is not responding")
            return False
            
        except Exception as e:
            print(f"[ERROR] Failed to start Ollama: {e}")
            return False

    def stop_ollama(self):
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=10)
                print("[OK] Ollama stopped")
            except Exception:
                self.process.kill()
                print("[OK] Ollama forcefully stopped")
            self.process = None

    def ensure_ollama_ready(self):
        print("="*60)
        print("CHECKING AND OPTIMIZING OLLAMA")
        print("="*60)
        
        if not self.is_ollama_installed():
            print("[ERROR] Ollama is not installed!")
            print("   Download from https://ollama.com/download")
            return False
        
        print("[OK] Ollama is installed")
        
        if not self.is_ollama_running():
            if not self.start_ollama():
                return False
        
        if not self.is_model_installed():
            print("[WARNING] Model jobautomation/OpenEuroLLM-German not found")
            if not self.install_model():
                print("[WARNING] Failed to install model")
                return False
            print("[OK] Model installed")
        else:
            print("[OK] Model jobautomation/OpenEuroLLM-German is installed")
        
        print("="*60)
        print("ALL SYSTEMS READY!")
        print("="*60)
        return True

    def set_max_performance(self, enabled):
        self.max_performance = enabled
        if enabled:
            print("[INFO] Max performance mode enabled")
        else:
            print("[INFO] Balanced mode enabled")

ollama_manager = OllamaManager()