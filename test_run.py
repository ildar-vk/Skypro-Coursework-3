import os
from src.hh_api import HeadHunterAPI

def main():
    # Забираем поисковый запрос из нашего файла .env через переменные Docker
    query = os.getenv("QUERY", "Python разработчик")
    count = int(os.getenv("VACANCY_COUNT", 15))
    
    api = HeadHunterAPI()
    api.get_vacancies(keyword=query, count=count)

if __name__ == "__main__":
    main()
