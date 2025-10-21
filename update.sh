#!/bin/bash

# Скрипт для быстрого обновления бота на сервере

echo "🔄 Останавливаем бота..."
sudo systemctl stop doctor-bot

echo "📥 Обновляем код..."
git pull

echo "📦 Обновляем зависимости..."
source venv/bin/activate
pip install -r requirements.txt --upgrade

echo "🧹 Очищаем кэш..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null

echo "🚀 Запускаем бота..."
sudo systemctl start doctor-bot

echo "⏳ Ожидаем запуска..."
sleep 3

echo "✅ Статус бота:"
sudo systemctl status doctor-bot --no-pager

echo ""
echo "📊 Для просмотра логов используйте:"
echo "   sudo journalctl -u doctor-bot -f"
