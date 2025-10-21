"""
Модуль для парсинга данных о врачах с API vote.vmeste.mosreg.ru
"""
import requests
from typing import List, Dict, Optional


class DoctorVoteParser:
    """Класс для работы с API голосования за врачей"""
    
    BASE_URL = "https://vote.vmeste.mosreg.ru/api/object/305/list"
    
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
        'Content-Type': 'application/json',
        'Origin': 'https://vote.vmeste.mosreg.ru',
    }
    
    # Полный список регионов Московской области
    REGIONS = {
        1: "Щелково г.о.",
        4: "Домодедово г.о.",
        5: "Лосино-Петровский г.о.",
        6: "Рузский м.о.",
        7: "Власиха г.о.",
        8: "Реутов г.о.",
        10: "Краснознаменск г.о.",
        11: "Дмитровский м.о.",
        12: "Можайский м.о.",
        13: "Лобня г.о.",
        14: "Одинцовский г.о.",
        15: "Зарайск м.о.",
        17: "Ступино г.о.",
        18: "Волоколамский м.о.",
        20: "Серпухов г.о.",
        22: "Воскресенский г.о.",
        23: "Бронницы г.о.",
        24: "Клин г.о.",
        25: "Чехов м.о.",
        26: "Солнечногорск г.о.",
        27: "Подольск г.о.",
        28: "Раменский м.о.",
        29: "Серебряные Пруды м.о.",
        30: "Восход г.о.",
        31: "Котельники г.о.",
        32: "Лыткарино г.о.",
        33: "Луховицы м.о.",
        34: "Шатура м.о.",
        35: "Богородский г.о.",
        37: "Павлово-Посадский г.о.",
        38: "Наро-Фоминский г.о.",
        39: "Кашира г.о.",
        40: "Жуковский г.о.",
        41: "Шаховская м.о.",
        42: "Королёв г.о.",
        43: "Черноголовка г.о.",
        45: "Дубна г.о.",
        46: "Сергиево-Посадский г.о.",
        48: "Фрязино г.о.",
        49: "Истра м.о.",
        50: "Химки г.о.",
        51: "Коломна г.о.",
        54: "Лотошино м.о.",
        57: "Орехово-Зуево г.о.",
        58: "Молодёжный г.о.",
        59: "Электросталь г.о.",
        60: "Ленинский г.о.",
        61: "Пушкинский г.о.",
        62: "Балашиха г.о.",
        63: "Долгопрудный г.о.",
        64: "Красногорск г.о.",
        65: "Егорьевск м.о.",
        66: "Люберцы г.о.",
        67: "Мытищи г.о.",
        68: "Талдомский г.о.",
        71: "Звёздный городок г.о.",
    }
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
    
    def get_doctors_by_region(
        self,
        area_id: int,
        page: int = 0,
        page_size: int = 20,
        sort: str = "countVotes",
        sort_type: str = "desc"
    ) -> Optional[Dict]:
        """
        Получить список врачей по региону
        
        Args:
            area_id: ID региона
            page: Номер страницы (начиная с 0)
            page_size: Количество записей на странице
            sort: Поле для сортировки (countVotes, countComments и т.д.)
            sort_type: Тип сортировки (desc, asc)
        
        Returns:
            Dict с данными или None при ошибке
        """
        payload = {
            "filter": "",
            "page": page,
            "pageSize": page_size,
            "sort": sort,
            "sortType": sort_type,
            "areaId": area_id,
            "tab": 0
        }
        
        try:
            response = self.session.post(self.BASE_URL, json=payload)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") == "ok":
                return data.get("data")
            else:
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к API: {e}")
            return None
    
    def get_top_doctors(self, area_id: int, top_n: int = 10) -> List[Dict]:
        """
        Получить топ N врачей по региону
        
        Args:
            area_id: ID региона
            top_n: Количество врачей в топе
        
        Returns:
            Список словарей с информацией о врачах
        """
        data = self.get_doctors_by_region(area_id, page_size=top_n)
        
        if not data:
            return []
        
        doctors = data.get("objects", [])
        return doctors[:top_n]
    
    def format_doctor_info(self, doctor: Dict, position: int) -> str:
        """
        Форматировать информацию о враче для вывода
        
        Args:
            doctor: Словарь с данными врача
            position: Позиция в рейтинге
        
        Returns:
            Отформатированная строка
        """
        name = doctor.get("name", "Неизвестно")
        votes = doctor.get("countVotes", 0)
        comments = doctor.get("countComments", 0)
        
        # Определяем эмодзи для топ-3
        emoji = ""
        if position == 1:
            emoji = "🥇"
        elif position == 2:
            emoji = "🥈"
        elif position == 3:
            emoji = "🥉"
        
        return f"{emoji} {position}. {name}\n   👍 Голосов: {votes} | 💬 Комментариев: {comments}"
    
    def get_formatted_top(self, area_id: int, top_n: int = 10) -> str:
        """
        Получить отформатированный топ врачей
        
        Args:
            area_id: ID региона
            top_n: Количество врачей в топе
        
        Returns:
            Отформатированная строка с топом
        """
        doctors = self.get_top_doctors(area_id, top_n)
        
        if not doctors:
            return "❌ Не удалось получить данные о врачах"
        
        # Получаем название региона
        region_name = self.REGIONS.get(area_id, f"Регион {area_id}")
        
        result = [f"📊 <b>ТОП-{top_n} врачей | {region_name}</b>\n"]
        
        for idx, doctor in enumerate(doctors, 1):
            result.append(self.format_doctor_info(doctor, idx))
        
        # Добавляем общую статистику
        data = self.get_doctors_by_region(area_id)
        if data:
            total_doctors = data.get("count", 0)
            result.append(f"\n📈 Всего врачей в конкурсе: {total_doctors}")
        
        return "\n".join(result)
    
    def get_all_regions(self) -> Dict[int, str]:
        """
        Получить список всех доступных регионов
        
        Returns:
            Словарь {id: название}
        """
        # Этот метод можно расширить для автоматического получения списка регионов
        return self.REGIONS
    
    def get_all_doctors_from_all_regions(self, top_n: int = 10, progress_callback=None) -> List[Dict]:
        """
        Получить топ N врачей из всех регионов
        
        Args:
            top_n: Количество врачей в топе
            progress_callback: Функция для отслеживания прогресса (текущий, всего, название_региона)
        
        Returns:
            Список словарей с информацией о врачах со всех регионов
        """
        all_doctors = []
        
        print("🔄 Загружаю данные по всем регионам...")
        
        total_regions = len(self.REGIONS)
        for idx, (area_id, region_name) in enumerate(self.REGIONS.items(), 1):
            print(f"   [{idx}/{total_regions}] Регион {area_id}: {region_name}")
            
            # Вызываем callback для обновления прогресса
            if progress_callback:
                progress_callback(idx, total_regions, region_name)
            
            data = self.get_doctors_by_region(area_id, page_size=100)  # Берем больше для точности
            
            if data and data.get("objects"):
                doctors = data.get("objects", [])
                # Добавляем информацию о регионе к каждому врачу
                for doctor in doctors:
                    doctor['region_id'] = area_id
                    doctor['region_name'] = region_name
                all_doctors.extend(doctors)
        
        # Сортируем по количеству голосов
        all_doctors.sort(key=lambda x: x.get('countVotes', 0), reverse=True)
        
        return all_doctors[:top_n]
    
    def get_formatted_all_top(self, top_n: int = 10, progress_callback=None) -> str:
        """
        Получить отформатированный топ врачей из всех регионов
        
        Args:
            top_n: Количество врачей в топе
            progress_callback: Функция для отслеживания прогресса
        
        Returns:
            Отформатированная строка с топом
        """
        doctors = self.get_all_doctors_from_all_regions(top_n, progress_callback)
        
        if not doctors:
            return "❌ Не удалось получить данные о врачах"
        
        result = [
            f"🏆 <b>ТОП-{top_n} врачей по всей Московской области</b>",
            ""
        ]
        
        for idx, doctor in enumerate(doctors, 1):
            name = doctor.get("name", "Неизвестно")
            votes = doctor.get("countVotes", 0)
            region_name = doctor.get("region_name", "Неизвестный регион")
            
            # Определяем эмодзи для топ-3
            emoji = ""
            if idx == 1:
                emoji = "🥇"
            elif idx == 2:
                emoji = "🥈"
            elif idx == 3:
                emoji = "🥉"
            else:
                emoji = "  "
            
            # Компактное форматирование
            result.append(
                f"{emoji} <b>{idx}.</b> {name}\n"
                f"      📍 {region_name}\n"
                f"      ✅ Голосов: <b>{votes}</b>"
            )
        
        result.append(f"\n─────────────────────────────")
                
        return "\n\n".join(result)
