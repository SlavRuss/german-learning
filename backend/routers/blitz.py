from fastapi import APIRouter, Depends, HTTPException
from backend.routers.auth import get_current_user
from backend.services.ai.generator import generator
from backend.config.ai_config import should_use_fallback, should_use_offline, should_use_online
import random
import re
import time
from datetime import datetime

router = APIRouter(prefix="/api/blitz", tags=["blitz"])

USE_ONLY_FALLBACK = should_use_fallback("blitz")

def log_with_time(message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] [BLITZ] {message}", flush=True)

def normalize_text(text):
    text = text.lower().strip()
    replacements = {
        'ä': 'a', 'ö': 'o', 'ü': 'u', 'ß': 'ss',
        'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u'
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    text = re.sub(r'[^a-z0-9\s]', '', text)
    return text.strip()

@router.get("/task")
async def get_blitz_task(current_user=Depends(get_current_user)):
    level = current_user["current_level"]
    day = random.randint(1, 5)
    
    if USE_ONLY_FALLBACK:
        delay = random.randint(5, 10)
        log_with_time(f"Используем FALLBACK (ИИ отключён)")
        log_with_time(f"Задержка {delay}с перед выводом задания...")
        time.sleep(delay)
        
        from backend.services.ai.fallbacks import get_fallback_for_level
        lesson = get_fallback_for_level(level, day, 1)
        if lesson and lesson.get('tasks') and len(lesson['tasks']) > 0:
            task = lesson['tasks'][0]
            task['id'] = 1
            log_with_time(f"Задание из FALLBACK: {task['type']} - {task['question'][:50]}...")
            return {"task": task, "level": level, "ai_generated": False}
    else:
        log_with_time(f"Генерация задания через ИИ для уровня {level}")
        lesson = generator.generate_lesson(level, day, task_count=1)
        if lesson and lesson.get('tasks') and len(lesson['tasks']) > 0:
            task = lesson['tasks'][0]
            task['id'] = 1
            log_with_time(f"Задание сгенерировано ИИ: {task['type']} - {task['question'][:50]}...")
            return {"task": task, "level": level, "ai_generated": True}
    
    log_with_time(f"ОШИБКА: Не удалось получить задание")
    raise HTTPException(status_code=500, detail="Не удалось сгенерировать задание")

@router.post("/check")
async def check_blitz_answer(answer_data: dict, current_user=Depends(get_current_user)):
    task = answer_data.get("task")
    user_answer = answer_data.get("answer")
    
    if not task:
        raise HTTPException(status_code=400, detail="Нет задания")
    
    is_correct = False
    correct_answer_text = None
    
    if task["type"] in ["multiple_choice", "grammar"]:
        answer_idx = int(user_answer) if isinstance(user_answer, str) and user_answer.isdigit() else user_answer
        is_correct = answer_idx == task["correct_answer"]
        correct_answer_text = task["options"][task["correct_answer"]]
        log_with_time(f"Проверка ответа: {'✅ Правильно' if is_correct else '❌ Неправильно'}")
    elif task["type"] == "text_input":
        user_answer_norm = normalize_text(str(user_answer))
        correct_answer_norm = normalize_text(str(task["correct_answer"]))
        is_correct = user_answer_norm == correct_answer_norm
        correct_answer_text = task["correct_answer"]
        log_with_time(f"Проверка ответа: {'✅ Правильно' if is_correct else '❌ Неправильно'} (ответ: {user_answer})")
    
    return {
        "is_correct": is_correct,
        "explanation": task.get("explanation", "Правильный ответ!"),
        "correct_answer": correct_answer_text
    }