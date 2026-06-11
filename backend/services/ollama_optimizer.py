import subprocess
import sys
import os
import platform
import psutil

class OllamaOptimizer:
    def __init__(self):
        self.system = platform.system()
        self.ram_gb = psutil.virtual_memory().total / (1024**3)
        self.cpu_cores = psutil.cpu_count(logical=True)
        self.gpu_info = None

    def get_gpu_info(self):
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout:
                parts = result.stdout.strip().split(',')
                if len(parts) >= 3:
                    self.gpu_info = {
                        'name': parts[0].strip(),
                        'memory_total_mb': int(parts[1].strip()),
                        'memory_free_mb': int(parts[2].strip())
                    }
                    return True
        except:
            pass
        return False

    def set_environment_variables(self, max_performance=False):
        print("\n[OLLAMA] Setting environment variables:")
        print("-" * 50)

        env_vars = {
            'OLLAMA_HOST': '127.0.0.1:11434',
            'OLLAMA_ORIGINS': '*',
            'OLLAMA_NUM_GPU': '1',
            'OLLAMA_GPU_OVERHEAD': '512',
            'OLLAMA_KEEP_ALIVE': '30m0s' if max_performance else '10m0s',
            'OLLAMA_MAX_LOADED_MODELS': '1',
            'OLLAMA_NUM_PARALLEL': '1',
            'OLLAMA_LOAD_TIMEOUT': '30m0s' if max_performance else '10m0s',
            'OLLAMA_FLASH_ATTENTION': 'true'
        }

        self.get_gpu_info()

        if self.gpu_info:
            vram_gb = self.gpu_info['memory_total_mb'] / 1024
            if vram_gb < 8:
                env_vars['OLLAMA_MMANAGER'] = 'lowvram'
                if max_performance:
                    env_vars['OLLAMA_MAX_VRAM'] = str(int(self.gpu_info['memory_total_mb'] * 0.95))
                else:
                    env_vars['OLLAMA_MAX_VRAM'] = str(int(self.gpu_info['memory_total_mb'] * 0.9))
                print(f"   [OK] LOW VRAM mode: {vram_gb:.1f}GB VRAM")
                print(f"   [OK] VRAM usage: {env_vars['OLLAMA_MAX_VRAM']}MB")

        for key, value in env_vars.items():
            os.environ[key] = str(value)
            print(f"   [OK] {key}={value}")

        return env_vars

    def check_ollama_performance(self):
        print("\n[OLLAMA] Performance check:")
        print("-" * 50)

        if self.gpu_info:
            print(f"   [GPU] {self.gpu_info['name']}")
            print(f"   [VRAM] {self.gpu_info['memory_total_mb']/1024:.1f}GB (free: {self.gpu_info['memory_free_mb']/1024:.1f}GB)")

        print(f"   [CPU] {self.cpu_cores} cores")
        print(f"   [RAM] {self.ram_gb:.1f}GB")
        print(f"   [Python] {sys.version.split()[0]}")
        print(f"   [OS] {platform.system()} {platform.release()}")

    def optimize_model_config(self, model_name, max_performance=False):
        print(f"\n[OLLAMA] Optimizing config for model {model_name}:")
        print("-" * 50)

        if max_performance:
            config = {
                'num_ctx': 4096,
                'num_predict': 2048,
                'temperature': 0.8,
                'top_k': 50,
                'top_p': 0.95,
                'repeat_penalty': 1.15,
                'seed': 42,
                'tfs_z': 1.0,
                'typical_p': 0.95,
                'repeat_last_n': 64,
                'frequency_penalty': 0.1,
                'presence_penalty': 0.1,
                'mirostat': 2,
                'mirostat_tau': 5.0,
                'mirostat_eta': 0.1,
                'penalize_newline': False,
                'stop': ['</s>', 'User:', 'Assistant:', '\nUser:', '\nAssistant:']
            }
            print(f"   [OK] MAX PERFORMANCE mode")
        else:
            config = {
                'num_ctx': 2048,
                'num_predict': 512,
                'temperature': 0.7,
                'top_k': 40,
                'top_p': 0.9,
                'repeat_penalty': 1.1,
                'stop': ['</s>', 'User:', 'Assistant:']
            }
            print(f"   [OK] BALANCED mode")

        if self.gpu_info and self.gpu_info['memory_total_mb'] < 4096:
            config['num_ctx'] = 1024 if not max_performance else 2048
            config['num_predict'] = 256 if not max_performance else 512
            print(f"   [OK] Reduced context to {config['num_ctx']} (VRAM saving)")

        print(f"   [OK] Context: {config['num_ctx']} tokens")
        print(f"   [OK] Max response: {config['num_predict']} tokens")
        print(f"   [OK] Temperature: {config['temperature']}")
        print(f"   [OK] Top K: {config['top_k']}")
        print(f"   [OK] Top P: {config['top_p']}")

        return config

    def test_model_speed(self, model_name):
        print(f"\n[OLLAMA] Testing speed of model {model_name}:")
        print("-" * 50)

        import time
        import requests

        test_prompts = [
            "Say 'Hallo Welt' in German",
            "Generate a simple German sentence"
        ]

        times = []
        for i, prompt in enumerate(test_prompts, 1):
            try:
                start = time.time()
                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": model_name,
                        "prompt": prompt,
                        "stream": False,
                        "options": {"num_predict": 50}
                    },
                    timeout=30
                )
                elapsed = time.time() - start
                times.append(elapsed)

                if response.status_code == 200:
                    result = response.json()
                    tokens = len(result.get('response', '').split())
                    speed = tokens / elapsed if elapsed > 0 else 0
                    print(f"   [TEST {i}] {elapsed:.2f} sec ({tokens} tokens, {speed:.1f} tok/sec)")
                else:
                    print(f"   [ERROR] Test {i}: Status {response.status_code}")

            except Exception as e:
                print(f"   [ERROR] Test {i}: {str(e)[:50]}")

        if times:
            avg_time = sum(times) / len(times)
            print(f"\n   [RESULT] Average response time: {avg_time:.2f} sec")

            if avg_time < 2:
                print("   [RESULT] Excellent performance!")
            elif avg_time < 4:
                print("   [RESULT] Good performance")
            elif avg_time < 7:
                print("   [RESULT] Acceptable performance")
            else:
                print("   [RESULT] Consider using a lighter model")

    def generate_startup_report(self, model_name, max_performance=False):
        print("\n" + "="*60)
        print("OLLAMA STARTUP PROFILE")
        print("="*60)

        self.set_environment_variables(max_performance)
        self.check_ollama_performance()
        config = self.optimize_model_config(model_name, max_performance)

        print("\n" + "="*60)
        print("USAGE RECOMMENDATIONS")
        print("="*60)

        if self.gpu_info and self.gpu_info['memory_total_mb'] < 4096:
            print("   [INFO] LOW VRAM mode enabled")
            print("   [TIP] Use Q4_K_M format models to save memory")

        if self.ram_gb >= 32:
            print("   [INFO] 32GB RAM allows caching models")
            print("   [TIP] Increase OLLAMA_KEEP_ALIVE to 30m")

        if max_performance:
            print("   [INFO] Max performance mode enabled")
            print("   [TIP] Monitor GPU temperature (recommended below 85C)")

        print("\n" + "="*60)
        print("Ollama optimized for your hardware!")
        print("="*60 + "\n")

        return config

ollama_optimizer = OllamaOptimizer()