import json
import logging
import random
import os
from dotenv import load_dotenv
from backend.services.ai.unified_client import unified_client

load_dotenv()

logger = logging.getLogger(__name__)

USE_ONLINE_AI = bool(os.getenv("OPENROUTER_API_KEY", ""))

class UnifiedGenerator:
    def __init__(self):
        self.use_online = USE_ONLINE_AI

    def generate(self, prompt, options=None):
        return unified_client.generate(prompt, options)

    def _generate_online(self, prompt, options=None):
        return unified_client._generate_online(prompt, options)

    def _generate_offline(self, prompt, options=None):
        return unified_client._generate_offline(prompt, options)

unified_generator = UnifiedGenerator()

class WordGenerator:
    def __init__(self, token):
        self.token = token
        self.use_online = USE_ONLINE_AI

    def generate_german_word(self, level="A1"):
        if self.use_online:
            prompt = f"""
            Сгенерируй одно случайное немецкое слово для уровня {level} со следующей структурой:
            
            Требования:
            - Слово должно быть существительным, глаголом или прилагательным
            - Уровень сложности: {level}
            - Слово должно быть полезным для повседневного общения
            - Транскрипция в квадратных скобках русскими буквами
            - Пример предложения на немецком с переводом на русский в скобках
            
            Формат ответа только json:
            {{
                "german": "немецкое слово",
                "transcription": "[транскрипция русскими буквами]",
                "translation": "перевод на русский",
                "example": "пример на немецком. (перевод на русский.)",
                "level": "{level}"
            }}
            
            Только json ответ, без дополнительного текста.
            """
            
            try:
                response = unified_client.generate(prompt)
                content = response['response'].strip()
                
                cleaned_content = content.strip()
                
                if "```json" in cleaned_content:
                    json_str = cleaned_content.split("```json")[1].split("```")[0].strip()
                elif "```" in cleaned_content:
                    json_str = cleaned_content.split("```")[1].split("```")[0].strip()
                else:
                    json_str = cleaned_content
                
                word_data = json.loads(json_str)
                
                required_fields = ['german', 'transcription', 'translation', 'example']
                for field in required_fields:
                    if field not in word_data:
                        raise ValueError(f"Отсутствует поле: {field}")
                
                return word_data
                
            except Exception:
                return self._get_fallback_word()
        else:
            return self._get_fallback_word()
    
    def _get_fallback_word(self):
        from backend.services.ai.fallbacks.word_fallbacks import get_fallback_word
        return get_fallback_word("A1")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
word_generator = WordGenerator(OPENROUTER_API_KEY)