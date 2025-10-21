#!/bin/bash

# Скрипт для первоначального развертывания бота на Linux сервере

echo "🚀 Развертывание Doctor Rating Bot"
echo "=================================="

# Проверка, что мы в правильной директории
if [ ! -f "bot.py" ]; then
    echo "❌ Ошибка: bot.py не найден. Убедитесь, что вы находитесь в директории проекта."
    exit 1
fi

# Создание виртуального окружения
echo "🐍 Создание виртуального окружения..."
python3 -m venv venv

# Активация виртуального окружения
echo "✅ Активация виртуального окружения..."
source venv/bin/activate

# Установка зависимостей
echo "📦 Установка зависимостей..."
pip install --upgrade pip
pip install -r requirements.txt

# Проверка .env файла
if [ ! -f ".env" ]; then
    echo "⚠️  Файл .env не найден!"
    echo "📝 Создаю .env из шаблона..."
    
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✅ Файл .env создан из .env.example"
        echo ""
        echo "⚠️  ВАЖНО: Отредактируйте .env и добавьте ваш TELEGRAM_BOT_TOKEN:"
        echo "   nano .env"
        echo ""
        read -p "Нажмите Enter после редактирования .env..."
    else
        echo "❌ Ошибка: .env.example не найден"
        exit 1
    fi
fi

# Проверка токена
if grep -q "your_actual_bot_token_here" .env; then
    echo "❌ Ошибка: В .env не установлен токен бота!"
    echo "   Отредактируйте .env и добавьте настоящий токен"
    exit 1
fi

# Установка прав
echo "🔒 Установка прав на файлы..."
chmod 600 .env
chmod 644 *.py
chmod 755 *.sh

# Тестовый запуск
echo ""
echo "🧪 Запускаем тестовый прогон (нажмите Ctrl+C через несколько секунд)..."
echo "   Проверьте, что бот запустился без ошибок"
echo ""
sleep 2

python bot.py &
BOT_PID=$!

sleep 5

# Останавливаем тестовый запуск
kill $BOT_PID 2>/dev/null

echo ""
echo "=================================="
echo "✅ Установка завершена!"
echo ""
echo "📋 Следующие шаги:"
echo ""
echo "1. Настройте systemd service:"
echo "   Отредактируйте doctor-bot.service (замените your_username на ваше имя пользователя)"
echo "   sudo cp doctor-bot.service /etc/systemd/system/"
echo "   sudo systemctl daemon-reload"
echo "   sudo systemctl enable doctor-bot"
echo "   sudo systemctl start doctor-bot"
echo ""
echo "2. Проверьте статус:"
echo "   sudo systemctl status doctor-bot"
echo ""
echo "3. Просмотр логов:"
echo "   sudo journalctl -u doctor-bot -f"
echo ""
echo "=================================="
