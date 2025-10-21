# ⚡ Быстрый старт на Linux сервере

## 🚀 Развертывание за 5 минут

### 1. Копируем файлы на сервер

```bash
# На локальной машине
scp -r C:/Users/user/PycharmProjects/shabash/doctor_obl user@your_server:/home/user/
```

### 2. На сервере запускаем скрипт установки

```bash
ssh user@your_server
cd /home/user/doctor_obl
chmod +x deploy.sh
./deploy.sh
```

### 3. Настраиваем systemd

```bash
# Редактируем service файл (замените your_username на ваше имя)
nano doctor-bot.service

# Копируем в systemd
sudo cp doctor-bot.service /etc/systemd/system/

# Запускаем
sudo systemctl daemon-reload
sudo systemctl enable doctor-bot
sudo systemctl start doctor-bot
```

### 4. Проверяем

```bash
sudo systemctl status doctor-bot
```

## 🔧 Основные команды

```bash
# Статус
sudo systemctl status doctor-bot

# Логи в реальном времени
sudo journalctl -u doctor-bot -f

# Перезапуск
sudo systemctl restart doctor-bot

# Обновление
./update.sh
```

## 📝 Важно!

1. **Замените** `your_username` в `doctor-bot.service` на ваше имя пользователя
2. **Проверьте** что в `.env` указан правильный токен бота
3. **Установите** права на `.env`: `chmod 600 .env`

## 🆘 Если что-то пошло не так

```bash
# Смотрим последние 50 строк логов
sudo journalctl -u doctor-bot -n 50

# Проверяем токен
cat .env

# Запускаем вручную для отладки
source venv/bin/activate
python bot.py
```

## 📱 Готово!

Теперь бот работает 24/7 на вашем сервере и автоматически перезапустится при перезагрузке системы.
