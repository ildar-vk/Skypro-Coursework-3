import sys
from pathlib import Path

src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from api.hh_api import HeadHunterAPI


def test_vacancies():
    """Тестирование получения вакансий"""
    api = HeadHunterAPI()

    test_companies = {
        'Яндекс': '1740',
        'VK': '15478',
        'Сбер': '3529'
    }

    for name, company_id in test_companies.items():
        print(f"\n{'=' * 40}")
        print(f"Тестируем: {name} (ID: {company_id})")
        print('=' * 40)

        # Тест компании
        employer = api.get_employer(company_id)
        if employer:
            print(f"✓ Компания: {employer.get('name')}")
            print(f"  Открытых вакансий: {employer.get('open_vacancies', 0)}")
        else:
            print("✗ Не удалось получить компанию")
            continue

        # Тест вакансий
        vacancies = api.get_vacancies(company_id)
        if vacancies is None:
            print("✗ API вернул None для вакансий")
        elif len(vacancies) == 0:
            print("ℹ️ Вакансий нет или API вернул пустой список")
        else:
            print(f"✓ Получено вакансий: {len(vacancies)}")
            print(f"  Пример: {vacancies[0].get('name')}")

            # Покажем несколько вакансий
            for i, vac in enumerate(vacancies[:3], 1):
                salary = vac.get('salary', {})
                salary_str = ""
                if salary:
                    salary_str = f" ({salary.get('from')}-{salary.get('to')} {salary.get('currency')})"
                print(f"  {i}. {vac.get('name')}{salary_str}")


if __name__ == "__main__":
    test_vacancies()