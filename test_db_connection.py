import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()


def test_postgres_connection():
    """Тестирование подключения к PostgreSQL"""

    print("Тестирование подключения к PostgreSQL...")
    print("-" * 40)

    # Параметры подключения
    params = {
        "dbname": "postgres",  # Сначала подключаемся к стандартной БД
        "user": "postgres",
        "password": os.getenv("DB_PASSWORD"),  # Без кавычек!
        "host": "localhost",
        "port": "5432"
    }

    print(f"Параметры подключения:")
    print(f"  Пользователь: {params['user']}")
    print(f"  Пароль: {'*' * len(params['password']) if params['password'] else 'не указан'}")
    print(f"  Хост: {params['host']}")
    print(f"  Порт: {params['port']}")
    print(f"  БД: {params['dbname']}")
    print("-" * 40)

    try:
        # Пробуем подключиться
        conn = psycopg2.connect(**params)
        cursor = conn.cursor()

        print("✓ Успешное подключение к PostgreSQL!")

        # Проверяем существование нашей БД
        cursor.execute("SELECT datname FROM pg_database WHERE datname = 'hh_vacancies_db'")
        db_exists = cursor.fetchone()

        if db_exists:
            print("✓ База данных 'hh_vacancies_db' существует")
        else:
            print("✗ База данных 'hh_vacancies_db' не найдена")
            print("Создаем базу данных...")
            cursor.execute("CREATE DATABASE hh_vacancies_db")
            conn.commit()
            print("✓ База данных создана")

        cursor.close()
        conn.close()


    except psycopg2.OperationalError as e:
        print(f"✗ Ошибка подключения: {e}")
        print("\nВозможные причины:")
        print("1. Неправильный пароль")
        print("2. PostgreSQL сервер не запущен")
        print("3. Неправильный хост/порт")
        print("\nРешения:")
        print("- Проверьте, запущена ли служба PostgreSQL")
        print("- Попробуйте пароль, который указывали при установке")
        print("- Проверьте .env файл (пароль без кавычек)")

    except Exception as e:
        print(f"✗ Неизвестная ошибка: {e}")


if __name__ == "__main__":
    test_postgres_connection()