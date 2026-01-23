#!/usr/bin/env python3
"""
Тестовый запуск проекта
"""
import sys
from pathlib import Path

# Добавляем путь к src
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))


def test_api():
    """Тестирование API"""
    print("1. Тестирование API hh.ru...")
    try:
        from api.hh_api import HeadHunterAPI
        api = HeadHunterAPI()
        data = api.get_employer('1740')  # Яндекс
        if data:
            print(f"   ✓ API работает: {data.get('name')}")
            return True
        else:
            print("   ✗ API не вернул данные")
            return False
    except Exception as e:
        print(f"   ✗ Ошибка API: {e}")
        return False


def test_database():
    """Тестирование подключения к БД"""
    print("\n2. Тестирование подключения к БД...")
    try:
        from utils.config import config
        import psycopg2

        conn = psycopg2.connect(**config)
        cursor = conn.cursor()

        # Проверяем таблицы
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            AND table_name IN ('employers', 'vacancies')
        """)
        tables = cursor.fetchall()

        if tables:
            print(f"   ✓ Подключение успешно. Таблицы: {[t[0] for t in tables]}")
        else:
            print("   ✓ Подключение успешно. Таблиц пока нет.")

        cursor.close()
        conn.close()
        return True

    except Exception as e:
        print(f"   ✗ Ошибка БД: {e}")
        return False


def test_classes():
    """Тестирование классов"""
    print("\n3. Тестирование классов...")

    try:
        from database.db_creator import DBCreator
        from database.db_manager import DBManager
        from api.hh_api import HeadHunterAPI

        print("   ✓ Классы загружены:")
        print("     - DBCreator")
        print("     - DBManager")
        print("     - HeadHunterAPI")
        return True
    except Exception as e:
        print(f"   ✗ Ошибка загрузки классов: {e}")
        return False


def main():
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ ПРОЕКТА")
    print("=" * 60)

    tests_passed = 0
    total_tests = 3

    if test_api():
        tests_passed += 1

    if test_database():
        tests_passed += 1

    if test_classes():
        tests_passed += 1

    print("\n" + "=" * 60)
    print(f"РЕЗУЛЬТАТ: {tests_passed}/{total_tests} тестов пройдено")

    if tests_passed == total_tests:
        print("\n✓ Все тесты пройдены! Запускайте проект:")
        print("  python src/main.py")
    else:
        print("\n✗ Не все тесты пройдены. Проверьте настройки.")

    print("=" * 60)


if __name__ == "__main__":
    main()