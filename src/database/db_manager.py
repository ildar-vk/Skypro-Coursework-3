import psycopg2
from typing import List, Tuple


class DBManager:
    def __init__(self, dbname: str, user: str, password: str, host: str = "localhost"):
        self.conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host
        )

    def get_companies_and_vacancies_count(self) -> List[Tuple]:
        """Получает список всех компаний и количество вакансий у каждой компании"""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, COUNT(v.vacancy_id) as vacancies_count
                FROM employers e
                LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                GROUP BY e.employer_id, e.name
                ORDER BY vacancies_count DESC
            """)
            return cur.fetchall()

    def get_all_vacancies(self) -> List[Tuple]:
        """Получает список всех вакансий"""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, 
                       COALESCE(v.salary_from, 0), 
                       COALESCE(v.salary_to, 0), 
                       v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                ORDER BY e.name
            """)
            return cur.fetchall()

    def get_avg_salary(self) -> float:
        """Получает среднюю зарплату по вакансиям"""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT AVG((COALESCE(salary_from, 0) + COALESCE(salary_to, 0)) / 2)
                FROM vacancies
                WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL
            """)
            result = cur.fetchone()
            return round(result[0], 2) if result[0] else 0

    def get_vacancies_with_higher_salary(self) -> List[Tuple]:
        """Получает список вакансий с зарплатой выше средней"""
        avg_salary = self.get_avg_salary()
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, 
                       COALESCE(v.salary_from, 0), 
                       COALESCE(v.salary_to, 0), 
                       v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE (COALESCE(v.salary_from, 0) + COALESCE(v.salary_to, 0)) / 2 > %s
                ORDER BY (COALESCE(v.salary_from, 0) + COALESCE(v.salary_to, 0)) / 2 DESC
            """, (avg_salary,))
            return cur.fetchall()

    def get_vacancies_with_keyword(self, keyword: str) -> List[Tuple]:
        """Получает список вакансий по ключевому слову"""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, 
                       COALESCE(v.salary_from, 0), 
                       COALESCE(v.salary_to, 0), 
                       v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE LOWER(v.name) LIKE LOWER(%s)
                ORDER BY e.name
            """, (f'%{keyword}%',))
            return cur.fetchall()

    def close(self):
        """Закрывает соединение с БД"""
        self.conn.close()