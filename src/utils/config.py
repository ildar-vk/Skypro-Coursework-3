from dotenv import load_dotenv
import os

load_dotenv()

config = {
    "dbname": "hh_vacancies_db",
    "user": "postgres",
    "password": os.getenv("DB_PASSWORD"),  # Пароль из переменной окружения
    "host": "localhost",
    "port": "5432"
}