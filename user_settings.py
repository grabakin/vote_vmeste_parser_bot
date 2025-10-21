"""
Модуль для хранения настроек пользователей
"""
import json
import os
from typing import Dict, Optional


class UserSettings:
    """Класс для управления настройками пользователей"""
    
    def __init__(self, settings_file: str = "user_settings.json"):
        self.settings_file = settings_file
        self.settings: Dict = self._load_settings()
    
    def _load_settings(self) -> Dict:
        """Загрузить настройки из файла"""
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_settings(self):
        """Сохранить настройки в файл"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")
    
    def get_user_settings(self, user_id: int) -> Optional[Dict]:
        """Получить настройки пользователя"""
        return self.settings.get(str(user_id))
    
    def set_auto_report(self, user_id: int, interval_minutes: int, top_n: int):
        """Настроить автоматические отчеты"""
        user_key = str(user_id)
        self.settings[user_key] = {
            'interval_minutes': interval_minutes,
            'top_n': top_n,
            'enabled': True
        }
        self._save_settings()
    
    def disable_auto_report(self, user_id: int):
        """Отключить автоматические отчеты"""
        user_key = str(user_id)
        if user_key in self.settings:
            self.settings[user_key]['enabled'] = False
            self._save_settings()
    
    def remove_user_settings(self, user_id: int):
        """Удалить настройки пользователя"""
        user_key = str(user_id)
        if user_key in self.settings:
            del self.settings[user_key]
            self._save_settings()
    
    def is_auto_enabled(self, user_id: int) -> bool:
        """Проверить, включены ли автоотчеты для пользователя"""
        settings = self.get_user_settings(user_id)
        return settings and settings.get('enabled', False)
