# 🚀 Инструкция по развертыванию на Linux сервере

## 📋 Требования

- Ubuntu/Debian Linux сервер
- Python 3.9+
- SSH доступ к серверу
- Права sudo

## 🔧 Шаг 1: Подготовка сервера

Подключитесь к серверу и установите необходимые пакеты:

```bash
# Обновляем систему
sudo apt update && sudo apt upgrade -y

# Устанавливаем Python и pip
sudo apt install python3 python3-pip python3-venv git -y
```

## 📦 Шаг 2: Копирование файлов на сервер

### Вариант А: Через Git (рекомендуется)

```bash
# На сервере
cd /home/your_user/
git clone your_repo_url doctor_obl
cd doctor_obl
```

### Вариант Б: Через SCP

```bash
# На локальной машине (Windows)
scp -r c:/Users/user/PycharmProjects/shabash/doctor_obl user@your_server:/home/user/
```

## 🐍 Шаг 3: Настройка виртуального окружения

```bash
# На сервере
cd /home/your_user/doctor_obl

# Создаем виртуальное окружение
python3 -m venv venv

# Активируем
source venv/bin/activate

# Устанавливаем зависимости
pip install -r requirements.txt
```

## 🔐 Шаг 4: Настройка переменных окружения

```bash
# Создаем .env файл
nano .env

# Добавляем токен:
TELEGRAM_BOT_TOKEN=your_bot_token_here

# Сохраняем (Ctrl+O, Enter, Ctrl+X)
```

## 🎯 Шаг 5: Тестовый запуск

```bash
# Запускаем бота для проверки
python bot.py

# Если всё работает, останавливаем (Ctrl+C)
```

## ⚙️ Шаг 6: Настройка автозапуска через systemd

```bash
# Создаем service файл
sudo nano /etc/systemd/system/doctor-bot.service
```

Вставьте содержимое из файла `doctor-bot.service` (см. ниже).

```bash
# Перезагружаем systemd
sudo systemctl daemon-reload

# Включаем автозапуск
sudo systemctl enable doctor-bot

# Запускаем бота
sudo systemctl start doctor-bot
```

## 📊 Управление ботом

```bash
# Проверить статус
sudo systemctl status doctor-bot

# Остановить бота
sudo systemctl stop doctor-bot

# Перезапустить бота
sudo systemctl restart doctor-bot

# Посмотреть логи
sudo journalctl -u doctor-bot -f

# Последние 100 строк логов
sudo journalctl -u doctor-bot -n 100
```

## 🔄 Обновление бота

```bash
# Останавливаем бота
sudo systemctl stop doctor-bot

# Обновляем код
cd /home/your_user/doctor_obl
git pull  # или копируем новые файлы через SCP

# Обновляем зависимости (если нужно)
source venv/bin/activate
pip install -r requirements.txt

# Запускаем бота
sudo systemctl start doctor-bot
```

## 🛠️ Быстрый скрипт обновления

Создайте файл `update.sh`:

```bash
#!/bin/bash
echo "🔄 Останавливаем бота..."
sudo systemctl stop doctor-bot

echo "📥 Обновляем код..."
git pull

echo "📦 Обновляем зависимости..."
source venv/bin/activate
pip install -r requirements.txt

echo "🚀 Запускаем бота..."
sudo systemctl start doctor-bot

echo "✅ Обновление завершено!"
sudo systemctl status doctor-bot
```

Сделайте его исполняемым:
```bash
chmod +x update.sh
```

Теперь для обновления просто запускайте:
```bash
./update.sh
```

## 🔒 Безопасность

1. **Права на файлы:**
```bash
chmod 600 .env
chmod 700 user_settings.json
```

2. **Firewall (если нужен):**
```bash
sudo ufw allow ssh
sudo ufw enable
```

3. **Регулярные бэкапы:**
```bash
# Бэкап настроек пользователей
cp user_settings.json user_settings.json.backup
```

## 📝 Полезные команды

```bash
# Посмотреть процессы бота
ps aux | grep python

# Мониторинг использования ресурсов
htop

# Проверка занятого места
df -h

# Очистка логов (если они слишком большие)
sudo journalctl --vacuum-time=7d
```

## ❓ Решение проблем

### Бот не запускается

1. Проверьте логи:
```bash
sudo journalctl -u doctor-bot -n 50
```

2. Проверьте токен:
```bash
cat .env
```

3. Проверьте права:
```bash
ls -la .env
```

### Бот падает

1. Проверьте, достаточно ли памяти:
```bash
free -h
```

2. Увеличьте таймауты в systemd service:
```ini
Restart=always
RestartSec=10
```

### Автоотчеты не работают

Проверьте, что установлен пакет с job-queue:
```bash
source venv/bin/activate
pip list | grep telegram
```

Должно быть: `python-telegram-bot` с версией 21+
