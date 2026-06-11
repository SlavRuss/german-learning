import json
import os
import sys
from dotenv import load_dotenv
from typing import Dict, Any
from backend.config.ai_config import should_use_online, should_use_offline

load_dotenv()

class UnifiedAIClient:
    def __init__(self):
        self.offline_model = "jobautomation/OpenEuroLLM-German"

    def generate(self, prompt: str, options: Dict[str, Any] = None, component: str = "words") -> Dict[str, Any]:
        if should_use_online(component):
            return self._generate_online(prompt, options)
        elif should_use_offline(component):
            return self._generate_offline(prompt, options)
        else:
            return {"response": ""}

    def _generate_online(self, prompt: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        return self._generate_offline(prompt, options)

    def _generate_offline(self, prompt: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        import ollama
        
        old_stdout = sys.stdout
        sys.stdout = open(os.devnull, 'w')
        
        try:
            gen_options: Dict[str, Any] = {
                'num_ctx': 2048,
                'num_predict': 1024,
                'temperature': 0.7,
                'top_k': 40,
                'top_p': 0.9
            }
            if options:
                gen_options.update(options)
            
            response = ollama.generate(
                model=self.offline_model,
                prompt=prompt,
                options=gen_options
            )
            return response
        finally:
            sys.stdout.close()
            sys.stdout = old_stdout

unified_client = UnifiedAIClient()