import json
import random
import time
import re
from datetime import datetime
from backend.services.ai.unified_client import unified_client
from backend.services.ai.fallbacks.word_fallbacks import get_fallback_word

def log_with_time(message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] [WORDGEN] {message}", flush=True)

def is_latin_transcription(transcription):
    latin_pattern = re.compile(r'[a-zA-Z]')
    cyrillic_pattern = re.compile(r'[а-яА-ЯёЁ]')
    if latin_pattern.search(transcription) and not cyrillic_pattern.search(transcription):
        return True
    return False

def fix_transcription(word_data, level):
    if is_latin_transcription(word_data.get("transcription", "")):
        fallback = get_fallback_word(level)
        word_data["transcription"] = fallback.get("transcription", "[?]")
        log_with_time(f"Исправлена транскрипция для {word_data['german']} на {word_data['transcription']}")
    return word_data

def translate_type_to_russian(word_type):
    type_map = {
        'noun': 'существительное',
        'verb': 'глагол',
        'adjective': 'прилагательное',
        'adverb': 'наречие',
        'preposition': 'предлог',
        'conjunction': 'союз',
        'pronoun': 'местоимение',
        'particle': 'частица',
        'interjection': 'междометие',
        'numeral': 'числительное'
    }
    return type_map.get(word_type.lower(), word_type)

class WordGenerator:
    def __init__(self):
        log_with_time("WordGenerator инициализирован")

    def generate_word(self, level="A1", learned_words_list=None, max_attempts=3):
        delay = random.randint(5, 10)
        log_with_time(f"Генерация слова (задержка {delay}с)...")
        
        start_time = time.time()
        
        learned_set = set()
        if learned_words_list:
            learned_set = {w["german"].lower() for w in learned_words_list}
        
        for attempt in range(max_attempts):
            random_topic = random.choice(['еда', 'дом', 'семья', 'работа', 'животные', 'одежда', 'погода', 'транспорт', 'цвета', 'мебель'])
            
            prompt = f'''Ты учитель немецкого языка. Сгенерируй ОДНО новое немецкое слово для уровня {level} на тему "{random_topic}".

ВАЖНО:
1. Транскрипция ДОЛЖНА быть написана КИРИЛЛИЦЕЙ (русскими буквами), НЕ латиницей!
2. Тип слова (type) ДОЛЖЕН быть на РУССКОМ языке: существительное, глагол, прилагательное, наречие, предлог, союз, местоимение, частица.

Пример для "der Tisch": транскрипция "[дэр тиш]" с русскими буквами, type "существительное"
Пример для "laufen": транскрипция "[лауфэн]" с русскими буквами, type "глагол"
Пример для "schön": транскрипция "[шён]" с русскими буквами, type "прилагательное"

Требования:
- Слово должно быть полезным для повседневного общения
- Пример предложения на немецком с переводом на русский в скобках

Верни ТОЛЬКО JSON, без пояснений:
{{"german": "слово с артиклем для существительных", "transcription": "[русская транскрипция в квадратных скобках]", "translation": "перевод на русский", "example": "Пример предложения на немецком. (Перевод на русский.)", "type": "существительное"}}'''

            try:
                response = unified_client.generate(prompt)
                content = response['response'].strip()
                
                if content.startswith('```json'):
                    content = content[7:]
                if content.startswith('```'):
                    content = content[3:]
                if content.endswith('```'):
                    content = content[:-3]
                content = content.strip()
                
                start_idx = content.find('{')
                end_idx = content.rfind('}')
                if start_idx != -1 and end_idx != -1:
                    content = content[start_idx:end_idx+1]
                
                word_data = json.loads(content)
                
                if word_data["german"].lower() in learned_set:
                    log_with_time(f"Слово '{word_data['german']}' уже изучено, попытка {attempt + 1}")
                    continue
                
                if word_data.get("type"):
                    word_data["type"] = translate_type_to_russian(word_data["type"])
                
                word_data = fix_transcription(word_data, level)
                
                if not word_data.get("transcription"):
                    word_data["transcription"] = "[?]"
                
                remaining_delay = delay - (time.time() - start_time)
                if remaining_delay > 0:
                    time.sleep(remaining_delay)
                
                total_time = time.time() - start_time
                log_with_time(f"СГЕНЕРИРОВАНО ИИ: {word_data['german']} - {word_data['translation']} за {total_time:.1f}с")
                return word_data
                
            except json.JSONDecodeError as e:
                log_with_time(f"Попытка {attempt + 1}: ошибка JSON - {e}")
                continue
            except Exception as e:
                log_with_time(f"Попытка {attempt + 1}: ошибка - {e}")
                continue
        
        remaining_delay = delay - (time.time() - start_time)
        if remaining_delay > 0:
            time.sleep(remaining_delay)
        
        total_time = time.time() - start_time
        log_with_time(f"ИСПОЛЬЗУЕМ FALLBACK за {total_time:.1f}с")
        fallback_word = get_fallback_word(level)
        if fallback_word.get("type"):
            fallback_word["type"] = translate_type_to_russian(fallback_word["type"])
        return fallback_word

word_generator = WordGenerator()