"""
Telegram-бот для отслеживания рейтинга врачей
"""
import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)
from telegram.constants import ParseMode
from dotenv import load_dotenv

from api_parser import DoctorVoteParser
from user_settings import UserSettings

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация парсера и настроек
parser = DoctorVoteParser()
user_settings = UserSettings()


def create_progress_bar(current: int, total: int, length: int = 20) -> str:
    """
    Создать текстовый прогресс-бар
    
    Args:
        current: Текущее значение
        total: Максимальное значение
        length: Длина прогресс-бара в символах
    
    Returns:
        Строка с прогресс-баром
    """
    filled = int(length * current / total)
    bar = '█' * filled + '░' * (length - filled)
    percent = int(100 * current / total)
    return f"{bar} {percent}%"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    welcome_message = (
        "👋 <b>Добро пожаловать в бот мониторинга рейтинга врачей!</b>\n\n"
        "🏆 Этот бот показывает топ врачей по всей Московской области\n\n"
        "Доступные команды:\n"
        "/top - Общий топ-10 врачей по всем регионам\n"
        "/auto - Настроить автоматические отчеты\n"
        "/help - Справка по командам\n\n"
    )
    await update.message.reply_text(welcome_message, parse_mode=ParseMode.HTML)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    help_text = (
        "📖 <b>Справка по командам</b>\n\n"
        "<b>/start</b> - Приветственное сообщение\n"
        "<b>/top [N]</b> - Показать топ-N врачей по всем регионам (по умолчанию 10)\n"
        "<b>/auto</b> - Настроить автоматические отчеты\n"
        "<b>/stop_auto</b> - Остановить автоотчеты\n"
        "<b>/status</b> - Статус автоотчетов\n\n"
        "💡 <b>Примеры:</b>\n"
        "  /top - топ-10 врачей\n"
        "  /top 20 - топ-20 врачей\n"
        "  /auto 30 5 - каждые 30 мин топ-5\n\n"
        "⚡️ <i>Бот собирает данные со всех 58 регионов Московской области!</i>"
    )
    await update.message.reply_text(help_text, parse_mode=ParseMode.HTML)


async def top_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /top - показывает топ врачей по всем регионам"""
    # Проверяем аргументы
    top_n = 10
    if context.args:
        try:
            top_n = int(context.args[0])
            if top_n < 1 or top_n > 100:
                await update.message.reply_text(
                    "❌ Укажите число от 1 до 100",
                    parse_mode=ParseMode.HTML
                )
                return
        except ValueError:
            await update.message.reply_text(
                "❌ Неверный формат. Используйте: /top [число]",
                parse_mode=ParseMode.HTML
            )
            return
    
    # Отправляем сообщение о загрузке
    loading_msg = await update.message.reply_text(
        f"⏳ Загружаю данные по всем 58 регионам...\n\n{create_progress_bar(0, 58)}"
    )
    
    # Счетчик для ограничения частоты обновлений
    last_update = [0]  # Используем список для изменяемости в замыкании
    
    async def progress_callback(current, total, region_name):
        # Обновляем каждые 3 региона чтобы не превысить rate limit Telegram
        if current - last_update[0] >= 3 or current == total:
            try:
                await loading_msg.edit_text(
                    f"⏳ Загружаю данные...\n\n"
                    f"{create_progress_bar(current, total)}\n\n"
                    f"Регион {current}/{total}: {region_name}"
                )
                last_update[0] = current
            except Exception as e:
                logger.debug(f"Ошибка обновления прогресса: {e}")
    
    try:
        # Запускаем загрузку в отдельной задаче
        import asyncio
        from functools import partial
        
        # Создаем обертку для синхронного вызова с асинхронным callback
        loop = asyncio.get_event_loop()
        
        async def load_data():
            # Загружаем данные с прогрессом
            all_doctors = []
            total_regions = len(parser.REGIONS)
            
            for idx, (area_id, region_name) in enumerate(parser.REGIONS.items(), 1):
                # Обновляем прогресс
                await progress_callback(idx, total_regions, region_name)
                
                # Загружаем данные региона
                data = parser.get_doctors_by_region(area_id, page_size=100)
                
                if data and data.get("objects"):
                    doctors = data.get("objects", [])
                    for doctor in doctors:
                        doctor['region_id'] = area_id
                        doctor['region_name'] = region_name
                    all_doctors.extend(doctors)
            
            # Сортируем и возвращаем топ
            all_doctors.sort(key=lambda x: x.get('countVotes', 0), reverse=True)
            return all_doctors[:top_n]
        
        doctors = await load_data()
        
        # Форматируем результат
        if not doctors:
            await loading_msg.edit_text("❌ Не удалось получить данные о врачах")
            return
        
        result_lines = [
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
            result_lines.append(
                f"{emoji} <b>{idx}.</b> {name}\n"
                f"      📍 {region_name}\n"
                f"      👍 Голосов: <b>{votes}</b>"
            )
        
        result_lines.append(f"\n─────────────────────────────")
        result_lines.append(f"📊 Проанализировано регионов: <b>{len(parser.REGIONS)}</b>")
        result = "\n\n".join(result_lines)
        
        await loading_msg.edit_text(result, parse_mode=ParseMode.HTML)
    except Exception as e:
        logger.error(f"Ошибка при получении топа: {e}")
        await loading_msg.edit_text(
            "❌ Произошла ошибка при загрузке данных. Попробуйте позже."
        )


async def top_2_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /top_2 - показывает топ-2 врача по всем регионам"""
    # Переиспользуем top_command с top_n=2
    context.args = ['2']
    await top_command(update, context)


async def top_5_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /top_5 - показывает топ-5 врачей по всем регионам"""
    # Переиспользуем top_command с top_n=5
    context.args = ['5']
    await top_command(update, context)


async def regions_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /regions - показывает список всех регионов"""
    regions = parser.get_all_regions()
    
    # Формируем список регионов
    region_list = ["🗺 <b>Список всех доступных регионов:</b>\n"]
    
    for area_id, region_name in sorted(regions.items()):
        region_list.append(f"<code>{area_id:2d}</code> - {region_name}")
    
    region_list.append(f"\n📊 <b>Всего регионов:</b> {len(regions)}")
    region_list.append("\n💡 <i>Используйте /region [id] для просмотра топа врачей</i>")
    
    # Telegram имеет ограничение на длину сообщения, разбиваем если нужно
    message = "\n".join(region_list)
    
    if len(message) > 4000:
        # Разбиваем на несколько сообщений
        chunks = []
        current_chunk = [region_list[0]]
        current_length = len(region_list[0])
        
        for line in region_list[1:]:
            if current_length + len(line) + 1 < 4000:
                current_chunk.append(line)
                current_length += len(line) + 1
            else:
                chunks.append("\n".join(current_chunk))
                current_chunk = [line]
                current_length = len(line)
        
        if current_chunk:
            chunks.append("\n".join(current_chunk))
        
        for chunk in chunks:
            await update.message.reply_text(chunk, parse_mode=ParseMode.HTML)
    else:
        await update.message.reply_text(message, parse_mode=ParseMode.HTML)

async def auto_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /auto - настройка автоматических отчетов"""
    if not update.effective_message:
        return
    
    user_id = update.effective_user.id
    
    if not context.args:
        await update.effective_message.reply_text(
            "⚙️ <b>Настройка автоматических отчетов</b>\n\n"
            "Использование: <code>/auto [минуты] [топ-N]</code>\n\n"
            "Примеры:\n"
            "  /auto 30 5 - каждые 30 минут топ-5 врачей\n"
            "  /auto 60 10 - каждый час топ-10 врачей\n"
            "  /auto 15 2 - каждые 15 минут топ-2 лидера\n\n"
            "💡 Минимальный интервал: 10 минут\n"
            "💡 Максимальный интервал: 1440 минут (24 часа)",
            parse_mode=ParseMode.HTML
        )
        return
    
    try:
        interval = int(context.args[0])
        top_n = int(context.args[1]) if len(context.args) > 1 else 10
        
        # Проверки
        if interval < 10:
            await update.effective_message.reply_text(
                "❌ Минимальный интервал: 10 минут",
                parse_mode=ParseMode.HTML
            )
            return
        
        if interval > 1440:
            await update.effective_message.reply_text(
                "❌ Максимальный интервал: 1440 минут (24 часа)",
                parse_mode=ParseMode.HTML
            )
            return
        
        if top_n < 1 or top_n > 50:
            await update.effective_message.reply_text(
                "❌ Топ-N должен быть от 1 до 50",
                parse_mode=ParseMode.HTML
            )
            return
        
        # Сохраняем настройки
        user_settings.set_auto_report(user_id, interval, top_n)
        
        # Удаляем старую задачу, если есть
        job_name = f"auto_report_{user_id}"
        current_jobs = context.job_queue.get_jobs_by_name(job_name)
        for job in current_jobs:
            job.schedule_removal()
        
        # Создаем новую задачу
        context.job_queue.run_repeating(
            send_scheduled_report,
            interval=interval * 60,  # Переводим в секунды
            first=10,  # Первый отчет через 10 секунд
            data={'user_id': user_id, 'top_n': top_n},
            name=job_name
        )
        
        await update.effective_message.reply_text(
            f"✅ <b>Автоотчеты настроены!</b>\n\n"
            f"⏰ Интервал: каждые {interval} минут\n"
            f"📊 Топ врачей: {top_n}\n\n"
            f"Первый отчет придет через 10 секунд.\n"
            f"Для остановки используйте /stop_auto",
            parse_mode=ParseMode.HTML
        )
        
    except ValueError:
        await update.effective_message.reply_text(
            "❌ Неверный формат. Используйте: /auto [минуты] [топ-N]",
            parse_mode=ParseMode.HTML
        )


async def stop_auto_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /stop_auto - остановка автоотчетов"""
    if not update.effective_message:
        return
    
    user_id = update.effective_user.id
    
    # Удаляем задачу
    job_name = f"auto_report_{user_id}"
    current_jobs = context.job_queue.get_jobs_by_name(job_name)
    
    if current_jobs:
        for job in current_jobs:
            job.schedule_removal()
        
        user_settings.disable_auto_report(user_id)
        
        await update.effective_message.reply_text(
            "🛑 <b>Автоотчеты остановлены</b>\n\n"
            "Вы можете снова включить их командой /auto",
            parse_mode=ParseMode.HTML
        )
    else:
        await update.effective_message.reply_text(
            "ℹ️ Автоотчеты не были настроены.\n\n"
            "Используйте /auto для настройки.",
            parse_mode=ParseMode.HTML
        )


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /status - показывает статус автоотчетов"""
    if not update.effective_message:
        return
    
    user_id = update.effective_user.id
    settings = user_settings.get_user_settings(user_id)
    
    if not settings or not settings.get('enabled'):
        await update.effective_message.reply_text(
            "ℹ️ <b>Статус автоотчетов</b>\n\n"
            "Автоотчеты не настроены.\n\n"
            "Используйте /auto для настройки.",
            parse_mode=ParseMode.HTML
        )
        return
    
    interval = settings['interval_minutes']
    top_n = settings['top_n']
    
    # Проверяем активные задачи
    job_name = f"auto_report_{user_id}"
    current_jobs = context.job_queue.get_jobs_by_name(job_name)
    
    status_text = (
        f"✅ <b>Автоотчеты активны</b>\n\n"
        f"⏰ Интервал: каждые {interval} минут\n"
        f"📊 Топ врачей: {top_n}\n"
        f"🔄 Задач в очереди: {len(current_jobs)}\n\n"
        f"Для остановки используйте /stop_auto"
    )
    
    await update.effective_message.reply_text(status_text, parse_mode=ParseMode.HTML)


async def send_scheduled_report(context: ContextTypes.DEFAULT_TYPE):
    """Отправка запланированного отчета"""
    job_data = context.job.data
    user_id = job_data['user_id']
    top_n = job_data['top_n']
    
    try:
        logger.info(f"Отправка автоотчета пользователю {user_id}, топ-{top_n}")
        
        # Загружаем данные
        async def load_data():
            all_doctors = []
            total_regions = len(parser.REGIONS)
            
            for idx, (area_id, region_name) in enumerate(parser.REGIONS.items(), 1):
                data = parser.get_doctors_by_region(area_id, page_size=100)
                
                if data and data.get("objects"):
                    doctors = data.get("objects", [])
                    for doctor in doctors:
                        doctor['region_id'] = area_id
                        doctor['region_name'] = region_name
                    all_doctors.extend(doctors)
            
            all_doctors.sort(key=lambda x: x.get('countVotes', 0), reverse=True)
            return all_doctors[:top_n]
        
        doctors = await load_data()
        
        if not doctors:
            await context.bot.send_message(
                chat_id=user_id,
                text="❌ Не удалось получить данные для автоотчета"
            )
            return
        
        # Форматируем результат
        result_lines = [
            f"🔔 <b>Автоматический отчет - ТОП-{top_n}</b>",
            ""
        ]
        
        for idx, doctor in enumerate(doctors, 1):
            name = doctor.get("name", "Неизвестно")
            votes = doctor.get("countVotes", 0)
            region_name = doctor.get("region_name", "Неизвестный регион")
            
            emoji = ""
            if idx == 1:
                emoji = "🥇"
            elif idx == 2:
                emoji = "🥈"
            elif idx == 3:
                emoji = "🥉"
            else:
                emoji = "  "
            
            result_lines.append(
                f"{emoji} <b>{idx}.</b> {name}\n"
                f"      📍 {region_name}\n"
                f"      ✅ Голосов: <b>{votes}</b>"
            )
        
        result_lines.append(f"\n─────────────────────────────")
        result = "\n\n".join(result_lines)
        
        await context.bot.send_message(
            chat_id=user_id,
            text=result,
            parse_mode=ParseMode.HTML
        )
        
    except Exception as e:
        logger.error(f"Ошибка отправки автоотчета: {e}")


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик ошибок"""
    logger.error(f"Exception while handling an update: {context.error}")
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Произошла ошибка при обработке запроса. Попробуйте позже."
        )


async def main() -> None:
    """Запуск бота"""
    # Получаем токен из переменных окружения
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN не найден в переменных окружения!")
        print("❌ Ошибка: создайте файл .env и укажите TELEGRAM_BOT_TOKEN")
        return
    
    # Создаем приложение
    application = Application.builder().token(token).build()
    
    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("top", top_command))
    application.add_handler(CommandHandler("top_2", top_2_command))
    application.add_handler(CommandHandler("top_5", top_5_command))
    application.add_handler(CommandHandler("regions", regions_command))
    application.add_handler(CommandHandler("auto", auto_command))
    application.add_handler(CommandHandler("stop_auto", stop_auto_command))
    application.add_handler(CommandHandler("status", status_command))
    
    # Регистрируем обработчик ошибок
    application.add_error_handler(error_handler)
    
    # Запускаем бота
    logger.info("🤖 Бот запущен!")
    print("🤖 Бот запущен и ожидает команды...")
    
    # Инициализируем и запускаем бота
    await application.initialize()
    await application.start()
    await application.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    
    # Ожидаем остановки
    try:
        import asyncio
        await asyncio.Event().wait()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
