import json
import random
import time
import re
from datetime import datetime
from backend.services.ai.unified_client import unified_client
from backend.services.ai.fallbacks.word_fallbacks import get_fallback_word
from backend.utils.topic_manager import get_topic_for_word
from backend.config.ai_config import should_use_online, should_use_offline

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

def normalize_word_type(word_type):
    type_normalization = {
        'noun': 'существительное',
        'nouns': 'существительное',
        'существительное': 'существительное',
        'verb': 'глагол',
        'verbs': 'глагол',
        'глагол': 'глагол',
        'adjective': 'прилагательное',
        'adjectives': 'прилагательное',
        'прилагательное': 'прилагательное',
        'adverb': 'наречие',
        'adverbs': 'наречие',
        'наречие': 'наречие',
        'preposition': 'предлог',
        'prepositions': 'предлог',
        'предлог': 'предлог',
        'conjunction': 'союз',
        'conjunctions': 'союз',
        'союз': 'союз',
        'pronoun': 'местоимение',
        'pronouns': 'местоимение',
        'местоимение': 'местоимение',
        'particle': 'частица',
        'particles': 'частица',
        'частица': 'частица',
        'interjection': 'междометие',
        'interjections': 'междометие',
        'междометие': 'междометие',
        'numeral': 'числительное',
        'numerals': 'числительное',
        'числительное': 'числительное'
    }
    word_type_lower = str(word_type).lower().strip()
    return type_normalization.get(word_type_lower, 'существительное')

class WordGenerator:
    def __init__(self):
        log_with_time("WordGenerator инициализирован")

    def generate_word(self, level="A1", learned_words_list=None, max_attempts=3):
        delay = random.randint(5, 10)
        
        start_time = time.time()
        
        learned_set = set()
        if learned_words_list:
            learned_set = {w["german"].lower() for w in learned_words_list}
        
        random_topic = get_topic_for_word(level)
        log_with_time(f"Выбрана тема: {random_topic}")
        
        use_online = should_use_online("words")
        use_offline = should_use_offline("words")
        
        if not use_online and not use_offline:
            log_with_time("Используем FALLBACK (ИИ отключён)")
            remaining_delay = delay - (time.time() - start_time)
            if remaining_delay > 0:
                log_with_time(f"Задержка {remaining_delay:.1f}с перед выводом слова...")
                time.sleep(remaining_delay)
            fallback_word = get_fallback_word(level, random_topic)
            fallback_word["type"] = normalize_word_type(fallback_word.get("type", "существительное"))
            total_time = time.time() - start_time
            log_with_time(f"Слово из FALLBACK: {fallback_word['german']} - {fallback_word['translation']} за {total_time:.1f}с")
            return fallback_word
        
        for attempt in range(max_attempts):
            prompt = f'''Ты учитель немецкого языка. Сгенерируй ОДНО новое немецкое слово для уровня {level} на тему "{random_topic}".

ВАЖНО:
1. Транскрипция ДОЛЖНА быть написана КИРИЛЛИЦЕЙ (русскими буквами)
2. Поле "type" ДОЛЖНО быть на РУССКОМ языке

Пример:
{{"german": "der Tisch", "transcription": "[дэр тиш]", "translation": "стол", "example": "Der Tisch ist braun. (Стол коричневый.)", "type": "существительное"}}

Верни ТОЛЬКО JSON, без пояснений:'''

            try:
                response = unified_client.generate(prompt, component="words")
                content = response['response'].strip()
                
                if not content:
                    continue
                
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
                
                word_data["type"] = normalize_word_type(word_data.get("type", "существительное"))
                word_data = fix_transcription(word_data, level)
                
                if not word_data.get("transcription"):
                    word_data["transcription"] = "[?]"
                
                remaining_delay = delay - (time.time() - start_time)
                if remaining_delay > 0:
                    time.sleep(remaining_delay)
                
                total_time = time.time() - start_time
                log_with_time(f"Сгенерировано ИИ: {word_data['german']} - {word_data['translation']} за {total_time:.1f}с")
                return word_data
                
            except json.JSONDecodeError as e:
                log_with_time(f"Попытка {attempt + 1}: ошибка JSON - {e}")
                continue
            except Exception as e:
                log_with_time(f"Попытка {attempt + 1}: ошибка - {e}")
                continue
        
        log_with_time(f"ИСПОЛЬЗУЕМ FALLBACK для уровня {level}")
        remaining_delay = delay - (time.time() - start_time)
        if remaining_delay > 0:
            log_with_time(f"Задержка {remaining_delay:.1f}с перед выводом слова...")
            time.sleep(remaining_delay)
        fallback_word = get_fallback_word(level, random_topic)
        fallback_word["type"] = normalize_word_type(fallback_word.get("type", "существительное"))
        total_time = time.time() - start_time
        log_with_time(f"Слово из FALLBACK: {fallback_word['german']} - {fallback_word['translation']} за {total_time:.1f}с")
        return fallback_word

word_generator = WordGenerator()