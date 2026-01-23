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
        """Создание базы данных"""
        conn = psycopg2.connect(dbname='postgres', **{k: v for k, v in self.conn_params.items() if k != 'dbname'})
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        cursor.execute(f"DROP DATABASE IF EXISTS {self.conn_params['dbname']}")
        cursor.execute(f"CREATE DATABASE {self.conn_params['dbname']}")

        cursor.close()
        conn.close()

    def create_tables(self):
        """Создание таблиц"""
        conn = psycopg2.connect(**self.conn_params)
        cursor = conn.cursor()

        # Таблица employers
        cursor.execute("""
            CREATE TABLE employers (
                employer_id INTEGER PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                url VARCHAR(255),
                description TEXT,
                open_vacancies INTEGER
            )
        """)

        # Таблица vacancies
        cursor.execute("""
            CREATE TABLE vacancies (
                vacancy_id INTEGER PRIMARY KEY,
                employer_id INTEGER REFERENCES employers(employer_id),
                name VARCHAR(255) NOT NULL,
                salary_from INTEGER,
                salary_to INTEGER,
                currency VARCHAR(10),
                url VARCHAR(255),
                requirement TEXT,
                responsibility TEXT,
                experience VARCHAR(100),
                employment VARCHAR(100)
            )
        """)

        conn.commit()
        cursor.close()
        conn.close()