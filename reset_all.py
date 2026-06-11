import sqlite3
import os
import json
import shutil

def print_menu():
    print("\n" + "=" * 60)
    print("СБРОС ДАННЫХ - DEUTSCHER FREUND")
    print("=" * 60)
    print("\nВыберите действие:")
    print("  1. Удалить ВСЕ уроки + историю слов + кэш переводов + сбросить прогресс пользователя")
    print("  2. Удалить ВСЕХ пользователей (полная очистка БД)")
    print("  0. Выход")
    print("-" * 60)

def delete_lessons_and_history():
    print("\n" + "=" * 60)
    print("УДАЛЕНИЕ УРОКОВ И ИСТОРИИ")
    print("=" * 60)
    
    confirm = input("\nУдалить все уроки, историю слов и кэш переводов?\nВведите 'ДА' для подтверждения: ")
    
    if confirm != "ДА":
        print("Операция отменена")
        return
    
    levels = ['A1', 'A2', 'B1', 'B2', 'C1']
    deleted = 0
    
    for level in levels:
        level_path = f"backend/data/levels/{level}"
        
        if os.path.exists(level_path):
            files = os.listdir(level_path)
            print(f"\n[ПАПКА] {level_path}")
            
            for file in files:
                if file.endswith(".json"):
                    file_path = os.path.join(level_path, file)
                    os.remove(file_path)
                    deleted += 1
                    print(f"   УДАЛЁН: {file}")
            
            remaining = [f for f in os.listdir(level_path) if f.endswith(".json")]
            if not remaining:
                print(f"   Папка {level} очищена")
        else:
            print(f"\n[ПАПКА] Не найдена: {level_path}")
            os.makedirs(level_path, exist_ok=True)
            print(f"   Папка создана")
    
    print(f"\nУДАЛЕНО {deleted} ФАЙЛОВ УРОКОВ")
    
    try:
        conn = sqlite3.connect("german_learning.db")
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM user_word_history")
        cursor.execute("DELETE FROM learned_words")
        cursor.execute("DELETE FROM user_translations")
        cursor.execute("DELETE FROM translator_cache")
        cursor.execute("DELETE FROM user_progress")
        
        cursor.execute("UPDATE users SET current_day = 1, completed_tasks = 0")
        
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='user_word_history'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='learned_words'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='user_translations'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='translator_cache'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='user_progress'")
        
        conn.commit()
        conn.close()
        
        print("\nИСТОРИЯ ОЧИЩЕНА:")
        print("   - история слов")
        print("   - выученные слова")
        print("   - история переводов")
        print("   - кэш переводов")
        print("   - прогресс пользователей")
        print("   - текущий день сброшен на 1")
        print("   - выполненные задания сброшены на 0")
        
    except Exception as e:
        print(f"\nОшибка при очистке истории: {e}")
    
    print("\n" + "=" * 60)
    print("ГОТОВО! Уроки и история удалены")
    print("=" * 60)

def delete_all_users():
    print("\n" + "=" * 60)
    print("УДАЛЕНИЕ ВСЕХ ПОЛЬЗОВАТЕЛЕЙ")
    print("=" * 60)
    
    confirm = input("\nВНИМАНИЕ! Будут удалены ВСЕ пользователи!\nВведите 'ДА' для подтверждения: ")
    
    if confirm != "ДА":
        print("Операция отменена")
        return
    
    try:
        conn = sqlite3.connect("german_learning.db")
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM user_word_history")
        cursor.execute("DELETE FROM learned_words")
        cursor.execute("DELETE FROM user_translations")
        cursor.execute("DELETE FROM translator_cache")
        cursor.execute("DELETE FROM user_progress")
        cursor.execute("DELETE FROM users")
        
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='users'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='user_word_history'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='learned_words'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='user_translations'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='translator_cache'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='user_progress'")
        
        conn.commit()
        conn.close()
        
        print("\n" + "=" * 60)
        print("ВСЕ ПОЛЬЗОВАТЕЛИ УДАЛЕНЫ")
        print("=" * 60)
        print("\nОчищено:")
        print("   - таблица users")
        print("   - история слов")
        print("   - выученные слова")
        print("   - прогресс уроков")
        print("   - история переводов")
        print("   - кэш переводов")
        
    except Exception as e:
        print(f"\nОшибка: {e}")

if __name__ == "__main__":
    while True:
        print_menu()
        choice = input("\nВаш выбор (0-2): ")
        
        if choice == "1":
            delete_lessons_and_history()
        elif choice == "2":
            delete_all_users()
        elif choice == "0":
            print("\nВыход...")
            break
        else:
            print("\nНеверный выбор, попробуйте снова")
        
        input("\nНажмите Enter для продолжения...")