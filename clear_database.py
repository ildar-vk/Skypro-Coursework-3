#!/usr/bin/env python3
"""
Очистка базы данных для перезапуска
"""
import sys
from pathlib import Path

# Добавляем путь к src
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from utils.config import config
import psycopg2


def clear_database():
    """Очищает все таблицы в базе данных"""
    print("Очистка базы данных...")

    try:
        conn = psycopg2.connect(**config)
        cursor = conn.cursor()

        # Очищаем в правильном порядке (сначала vacancies из-за foreign key)
        cursor.execute("DELETE FROM vacancies")
        cursor.execute("DELETE FROM employers")

        # Также можно удалить таблицы полностью если нужно
        # cursor.execute("DROP TABLE IF EXISTS vacancies")
        # cursor.execute("DROP TABLE IF EXISTS employers")

        conn.commit()

        # Проверяем что таблицы пустые
        cursor.execute("SELECT COUNT(*) FROM employers")
        emp_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM vacancies")
        vac_count = cursor.fetchone()[0]

        cursor.close()
        conn.close()

        print(f"✓ База данных очищена!")
        print(f"  employers: {emp_count} записей")
        print(f"  vacancies: {vac_count} записей")

    except Exception as e:
        print(f"✗ Ошибка при очистке базы данных: {e}")


def check_tables():
    """Проверяет какие таблицы есть в БД"""
    print("\nПроверка структуры базы данных...")

    try:
        conn = psycopg2.connect(**config)
        cursor = conn.cursor()

        # Проверяем существование таблиц
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)

        tables = cursor.fetchall()

        if tables:
            print("✓ Найдены таблицы:")
            for table in tables:
                # Проверяем количество записей в каждой таблице
                cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                count = cursor.fetchone()[0]
                print(f"  • {table[0]}: {count} записей")
        else:
            print("ℹ️ Таблиц не найдено")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"✗ Ошибка при проверке таблиц: {e}")


def main():
    print("=" * 60)
    print("УТИЛИТА ДЛЯ УПРАВЛЕНИЯ БАЗОЙ ДАННЫХ")
    print("=" * 60)

    while True:
        print("\nВыберите действие:")
        print("1. Проверить текущее состояние базы данных")
        print("2. Очистить все данные (удалить записи)")
        print("3. Удалить таблицы (полная очистка)")
        print("4. Запустить основной скрипт")
        print("0. Выход")

        choice = input("\nВаш выбор: ").strip()

        if choice == "1":
            check_tables()

        elif choice == "2":
            confirm = input("Удалить все записи из таблиц? (y/n): ").lower()
            if confirm == 'y':
                clear_database()
            else:
                print("Отменено")

        elif choice == "3":
            confirm = input("ВНИМАНИЕ: Удалить таблицы полностью? (y/n): ").lower()
            if confirm == 'y':
                try:
                    conn = psycopg2.connect(**config)
                    cursor = conn.cursor()
                    cursor.execute("DROP TABLE IF EXISTS vacancies CASCADE")
                    cursor.execute("DROP TABLE IF EXISTS employers CASCADE")
                    conn.commit()
                    cursor.close()
                    conn.close()
                    print("✓ Таблицы удалены")
                except Exception as e:
                    print(f"✗ Ошибка: {e}")
            else:
                print("Отменено")

        elif choice == "4":
            print("Запуск основного скрипта...")
            from src.main import main as app_main
            app_main()
            break

        elif choice == "0":
            print("Выход")
            break

        else:
            print("Неверный выбор")


if __name__ == "__main__":
    main()