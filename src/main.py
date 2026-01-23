"""
Основной скрипт для работы с вакансиями hh.ru
"""
import sys
import os
from pathlib import Path

# Добавляем путь к src в sys.path для корректного импорта
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Теперь можно импортировать наши модули
from database.db_creator import DBCreator
from database.db_manager import DBManager
from api.hh_api import HeadHunterAPI
from utils.config import config

import psycopg2


def get_companies() -> dict:
    """Возвращает список компаний для парсинга"""
    return {
        'Яндекс': '1740',
        'VK': '15478',
        'Сбер': '3529',
        'Тинькофф': '78638',
        'Ozon': '907345',
        'МТС': '3776',
        'Альфа-Банк': '80',
        'ВТБ': '4181',
        'Ростелеком': '2748',
        'Газпром нефть': '39305'
    }


def get_search_keywords() -> list:
    """Возвращает список ключевых слов для поиска"""
    return [
        'python', 'разработчик', 'программист',
        'системный администратор', 'devops', 'сетевой инженер',
        'аналитик данных', 'data scientist', 'машинное обучение',
        'java', 'javascript', 'frontend', 'backend',
        'тестировщик', 'qa', 'android', 'ios'
    ]


def create_tables():
    """Создает таблицы в базе данных (без создания самой БД)"""
    print("\n1. Создание таблиц...")

    # Извлекаем параметры из config
    db_creator = DBCreator(
        dbname=config["dbname"],
        user=config["user"],
        password=config["password"],
        host=config["host"]
    )

    # Только создаем таблицы, БД уже существует
    db_creator.create_tables()
    print("✓ Таблицы созданы/проверены")


def fill_database():
    """Заполняет базу данных данными с hh.ru с поиском по ключевым словам"""

    print("=" * 60)
    print("ЗАПОЛНЕНИЕ БАЗЫ ДАННЫХ ДАННЫМИ С HH.RU")
    print("=" * 60)

    create_tables()

    # 2. Получаем данные с hh.ru
    print("\n2. Получение данных с hh.ru...")
    api = HeadHunterAPI()
    companies = get_companies()
    keywords = get_search_keywords()

    # 3. Подключаемся к БД
    conn = psycopg2.connect(**config)
    cursor = conn.cursor()

    total_companies = 0
    total_vacancies = 0

    print("\n3. Заполнение базы данных (ищем IT-вакансии):")
    print("-" * 40)

    for company_name, company_id in companies.items():
        print(f"\nОбрабатываю: {company_name}...")

        # Получаем данные компании
        try:
            employer = api.get_employer(company_id)
            if not employer:
                print(f"  ✗ Не удалось получить данные компании")
                continue
        except Exception as e:
            print(f"  ✗ Ошибка при получении компании: {e}")
            continue

        # Добавляем компанию в БД
        try:
            cursor.execute("""
                INSERT INTO employers (employer_id, name, url, description, open_vacancies)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (employer_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    url = EXCLUDED.url,
                    description = EXCLUDED.description,
                    open_vacancies = EXCLUDED.open_vacancies
            """, (
                int(employer['id']),
                employer.get('name', company_name),
                employer.get('alternate_url', ''),
                employer.get('description', '')[:2000],
                employer.get('open_vacancies', 0)
            ))

            total_companies += 1
            print(f"  ✓ Компания добавлена")

        except Exception as e:
            print(f"  ✗ Ошибка при добавлении компании: {e}")
            conn.rollback()
            continue

        # Ищем вакансии по ключевым словам (IT-специальности)
        all_vacancies_for_company = []

        for keyword in keywords:  # Теперь берем ВСЕ ключевые слова
            print(f"  Ищу вакансии по слову '{keyword}'...")

            vacancies = api.get_vacancies(company_id, keyword)

            if vacancies:
                print(f"    Найдено: {len(vacancies)} вакансий")
                all_vacancies_for_company.extend(vacancies)
            else:
                print(f"    По '{keyword}' вакансий не найдено")

            # Небольшая пауза чтобы не перегружать API
            import time
            time.sleep(0.2)

        # Удаляем дубликаты вакансий (если одна вакансия подходит под несколько ключевых слов)
        unique_vacancies = {vac['id']: vac for vac in all_vacancies_for_company}.values()

        vac_count = 0
        for vacancy in unique_vacancies:
            try:
                # Проверка обязательных полей
                if not all(key in vacancy for key in ['id', 'employer', 'name']):
                    continue

                # Проверка что employer имеет id
                if 'id' not in vacancy['employer']:
                    continue

                salary = vacancy.get('salary', {})

                cursor.execute("""
                    INSERT INTO vacancies (
                        vacancy_id, employer_id, name, 
                        salary_from, salary_to, currency, url,
                        requirement, experience, employment
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (vacancy_id) DO UPDATE SET
                        name = EXCLUDED.name,
                        salary_from = EXCLUDED.salary_from,
                        salary_to = EXCLUDED.salary_to,
                        currency = EXCLUDED.currency,
                        url = EXCLUDED.url,
                        requirement = EXCLUDED.requirement,
                        experience = EXCLUDED.experience,
                        employment = EXCLUDED.employment
                """, (
                    int(vacancy['id']),
                    int(vacancy['employer']['id']),
                    vacancy.get('name', '')[:250],
                    salary.get('from'),
                    salary.get('to'),
                    salary.get('currency'),
                    vacancy.get('alternate_url', ''),
                    vacancy.get('snippet', {}).get('requirement', '')[:1000],
                    vacancy.get('experience', {}).get('name', 'Не указано'),
                    vacancy.get('employment', {}).get('name', 'Не указано')
                ))

                vac_count += 1

            except Exception as e:
                # Пропускаем любые ошибки и продолжаем
                continue
        total_vacancies += vac_count
        print(f"  ✓ Всего добавлено уникальных вакансий: {vac_count}")

        # Коммитим после каждой компании
        conn.commit()

    # Закрываем соединение
    cursor.close()
    conn.close()

    # Итоги
    print("\n" + "=" * 60)
    print("ЗАПОЛНЕНИЕ БАЗЫ ДАННЫХ ЗАВЕРШЕНО!")
    print("=" * 60)
    print(f"Всего компаний: {total_companies}")
    print(f"Всего IT-вакансий: {total_vacancies}")
    print("=" * 60)

    return total_companies > 0


def user_interface():
    """Пользовательский интерфейс для работы с базой данных"""
    db_manager = DBManager(
        dbname=config["dbname"],
        user=config["user"],
        password=config["password"],
        host=config["host"]
    )

    while True:
        print("\n" + "=" * 50)
        print("МЕНЮ ДЛЯ РАБОТЫ С БАЗОЙ ДАННЫХ HH.RU")
        print("=" * 50)
        print("1. Компании и количество вакансий")
        print("2. Все вакансии (первые 15)")
        print("3. Средняя зарплата")
        print("4. Вакансии с зарплатой выше средней (первые 15)")
        print("5. Поиск вакансий по ключевому слову")
        print("6. ТОП-10 компаний по количеству вакансий")
        print("7. ТОП-10 вакансий по зарплате")
        print("8. Очистить и перезаполнить базу данных")
        print("0. Выход")

        try:
            choice = input("\nВыберите пункт меню: ").strip()

            if choice == "1":
                result = db_manager.get_companies_and_vacancies_count()
                print("\nКОМПАНИИ И КОЛИЧЕСТВО ВАКАНСИЙ:")
                print("-" * 40)
                for company, count in result:
                    print(f"• {company}: {count} вакансий")

            elif choice == "2":
                result = db_manager.get_all_vacancies()
                print("\nВСЕ ВАКАНСИИ (первые 15):")
                print("-" * 60)
                for i, (company, vacancy, salary_from, salary_to, currency, url) in enumerate(result[:15], 1):
                    salary_info = ""
                    if salary_from or salary_to:
                        from_str = f"{salary_from:,}" if salary_from else "?"
                        to_str = f"{salary_to:,}" if salary_to else "?"
                        salary_info = f" | {from_str}-{to_str} {currency}"
                    print(f"{i:2}. {company[:20]:20} | {vacancy[:40]:40}{salary_info}")

            elif choice == "3":
                avg_salary = db_manager.get_avg_salary()
                print(f"\nСРЕДНЯЯ ЗАРПЛАТА ПО ВАКАНСИЯМ:")
                print("-" * 40)
                print(f"Средняя зарплата: {avg_salary:,.2f} руб.")

            elif choice == "4":
                result = db_manager.get_vacancies_with_higher_salary()
                print("\nВАКАНСИИ С ЗАРПЛАТОЙ ВЫШЕ СРЕДНЕЙ (первые 15):")
                print("-" * 60)
                if result:
                    for i, (company, vacancy, salary_from, salary_to, currency, url) in enumerate(result[:15], 1):
                        avg = (salary_from + salary_to) / 2 if salary_from and salary_to else salary_from or salary_to or 0
                        print(f"{i:2}. {company[:15]:15} | {vacancy[:35]:35} | {avg:,.0f} {currency}")
                else:
                    print("Нет вакансий с зарплатой выше средней.")

            elif choice == "5":
                keyword = input("Введите ключевое слово для поиска (python, разработчик, etc): ").strip()
                if not keyword:
                    print("Ключевое слово не может быть пустым!")
                    continue

                result = db_manager.get_vacancies_with_keyword(keyword)
                print(f"\nРЕЗУЛЬТАТЫ ПОИСКА ПО '{keyword.upper()}':")
                print("-" * 60)
                if result:
                    print(f"Найдено вакансий: {len(result)}")
                    print("-" * 60)
                    for i, (company, vacancy, salary_from, salary_to, currency, url) in enumerate(result[:20], 1):
                        salary_info = ""
                        if salary_from or salary_to:
                            from_str = f"{salary_from:,}" if salary_from else "?"
                            to_str = f"{salary_to:,}" if salary_to else "?"
                            salary_info = f" | {from_str}-{to_str} {currency}"
                        print(f"{i:2}. {company[:20]:20} | {vacancy[:40]:40}{salary_info}")
                else:
                    print("По вашему запросу ничего не найдено.")

            elif choice == "6":
                result = db_manager.get_companies_and_vacancies_count()
                print("\nТОП-10 КОМПАНИЙ ПО КОЛИЧЕСТВУ ВАКАНСИЙ:")
                print("-" * 50)
                for i, (company, count) in enumerate(result[:10], 1):
                    print(f"{i:2}. {company[:40]:40} | {count:4} вакансий")

            elif choice == "7":
                result = db_manager.get_all_vacancies()
                # Сортируем по зарплате (средней)
                sorted_result = sorted(
                    result,
                    key=lambda x: ((x[2] or 0) + (x[3] or 0)) / 2 if x[2] or x[3] else 0,
                    reverse=True
                )
                print("\nТОП-10 ВАКАНСИЙ ПО ЗАРПЛАТЕ:")
                print("-" * 70)
                for i, (company, vacancy, salary_from, salary_to, currency, url) in enumerate(sorted_result[:10], 1):
                    avg_salary = ((salary_from or 0) + (salary_to or 0)) / 2
                    print(f"{i:2}. {company[:20]:20} | {vacancy[:30]:30} | {avg_salary:,.0f} {currency}")

            elif choice == "8":
                confirm = input("Вы уверены? Все данные будут удалены! (y/n): ").lower()
                if confirm == 'y':
                    print("Очистка базы данных...")
                    conn = psycopg2.connect(**config)
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM vacancies")
                    cursor.execute("DELETE FROM employers")
                    conn.commit()
                    cursor.close()
                    conn.close()
                    print("База данных очищена. Заполняем заново...")
                    fill_database()

            elif choice == "0":
                db_manager.close()
                print("\nДо свидания!")
                break

            else:
                print("Неверный выбор. Попробуйте снова.")

        except KeyboardInterrupt:
            print("\n\nПрограмма прервана пользователем")
            db_manager.close()
            break
        except Exception as e:
            print(f"\nПроизошла ошибка: {e}")
            print("Попробуйте снова.")


def main():
    """Основная функция"""
    try:
        print("=" * 60)
        print("ПРОГРАММА ДЛЯ РАБОТЫ С IT-ВАКАНСИЯМИ HH.RU")
        print("=" * 60)

        # Сначала заполняем базу данных
        if fill_database():
            # Затем запускаем пользовательский интерфейс
            user_interface()
        else:
            print("Не удалось заполнить базу данных. Программа завершена.")

    except KeyboardInterrupt:
        print("\n\nПрограмма прервана")
    except Exception as e:
        print(f"\nКритическая ошибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()