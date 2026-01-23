import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT


class DBCreator:
    def __init__(self, dbname: str, user: str, password: str, host: str = "localhost"):
        self.conn_params = {
            "dbname": dbname,
            "user": user,
            "password": password,
            "host": host
        }

    def create_database(self):
        """Создание базы данных (если нужно)"""
        try:
            # Пробуем подключиться к существующей БД
            conn = psycopg2.connect(**self.conn_params)
            conn.close()
            print(f"База данных '{self.conn_params['dbname']}' уже существует")
            return
        except:
            # Если БД не существует, создаем её
            try:
                conn = psycopg2.connect(
                    dbname='postgres',
                    user=self.conn_params['user'],
                    password=self.conn_params['password'],
                    host=self.conn_params['host']
                )
                conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
                cursor = conn.cursor()

                cursor.execute(f"CREATE DATABASE {self.conn_params['dbname']}")
                print(f"База данных '{self.conn_params['dbname']}' создана")

                cursor.close()
                conn.close()
            except Exception as e:
                print(f"Ошибка при создании базы данных: {e}")

    def create_tables(self):
        """Создание таблиц (если их нет)"""
        try:
            conn = psycopg2.connect(**self.conn_params)
            cursor = conn.cursor()

            # Таблица employers - используем IF NOT EXISTS!
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employers (
                    employer_id INTEGER PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(255),
                    description TEXT,
                    open_vacancies INTEGER
                )
            """)

            # Таблица vacancies - используем IF NOT EXISTS!
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS vacancies (
                    vacancy_id INTEGER PRIMARY KEY,
                    employer_id INTEGER REFERENCES employers(employer_id) ON DELETE CASCADE,
                    name VARCHAR(255) NOT NULL,
                    salary_from INTEGER,
                    salary_to INTEGER,
                    currency VARCHAR(10),
                    url VARCHAR(255),
                    requirement TEXT,
                    experience VARCHAR(100),
                    employment VARCHAR(100)
                )
            """)

            conn.commit()
            cursor.close()
            conn.close()
            print("✓ Таблицы созданы/проверены")

        except Exception as e:
            print(f"✗ Ошибка при создании таблиц: {e}")
            # Если таблицы уже существуют - это не ошибка, продолжаем
            if "already exists" in str(e).lower():
                print("ℹ️ Таблицы уже существуют, продолжаем работу...")
                return True
            else:
                raise e  # Если другая ошибка - поднимаем исключение