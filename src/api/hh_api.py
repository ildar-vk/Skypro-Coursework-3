import requests
from typing import List, Dict, Optional
import time


class HeadHunterAPI:
    """Класс для работы с API HeadHunter"""

    def __init__(self):
        self.base_url = "https://api.hh.ru"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json'
        }

    def get_employer(self, employer_id: str) -> Optional[Dict]:
        """Получает информацию о работодателе"""
        url = f"{self.base_url}/employers/{employer_id}"

        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"  Ошибка при получении компании {employer_id}: {e}")
            return None
        except Exception as e:
            print(f"  Неизвестная ошибка: {e}")
            return None

    def get_vacancies(self, employer_id: str, keyword: str = None) -> List[Dict]:
        """
        Получает вакансии работодателя с фильтром по ключевому слову

        Args:
            employer_id: ID работодателя
            keyword: Ключевое слово для поиска (например, 'python', 'системный администратор')
        """
        vacancies = []
        page = 0
        pages = 1

        while page < pages:
            url = f"{self.base_url}/vacancies"
            params = {
                "employer_id": employer_id,
                "page": page,
                "per_page": 100,
                "only_with_salary": True
            }

            # Добавляем ключевое слово если указано
            if keyword:
                params["text"] = keyword
                params["search_field"] = "name"  # Ищем в названии вакансии

            try:
                response = requests.get(url, params=params, headers=self.headers, timeout=10)
                response.raise_for_status()
                data = response.json()

                vacancies.extend(data.get("items", []))
                pages = data.get("pages", 1)
                page += 1

                # Пауза чтобы не нагружать API
                time.sleep(0.1)

                # Если получили 2000 вакансий - останавливаемся (лимит API)
                if len(vacancies) >= 2000:
                    break

            except requests.exceptions.RequestException as e:
                print(f"  Ошибка на странице {page}: {e}")
                break
            except Exception as e:
                print(f"  Неизвестная ошибка: {e}")
                break

        return vacancies


if __name__ == "__main__":
    # Тест API
    api = HeadHunterAPI()

    # Тест поиска Python вакансий
    print("Тест поиска Python вакансий в Яндексе:")
    python_vacancies = api.get_vacancies('1740', 'python')
    print(f"Найдено Python вакансий: {len(python_vacancies)}")

    # Тест поиска системного администратора
    print("\nТест поиска системного администратора в Сбере:")
    sysadmin_vacancies = api.get_vacancies('3529', 'системный администратор')
    print(f"Найдено вакансий системного администратора: {len(sysadmin_vacancies)}")