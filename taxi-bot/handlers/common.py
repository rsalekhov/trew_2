from telegram import Update
from telegram.ext import ContextTypes
from keyboards.main_menu import get_main_keyboard
from utils.states import States
from utils.helpers import cleanup_user_data


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Отмена текущего действия"""
    user = update.message.from_user
    cleanup_user_data(user.id)

    await update.message.reply_text(
        "Действие отменено.",
        reply_markup=get_main_keyboard()
    )
    return States.SELECTING_ROLE


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    help_text = """
🤖 Помощь по боту:

Основные команды:
/start - начать работу
/cancel - отменить текущее действие  
/help - показать эту справку

Как работает бот:
1. Выберите роль (водитель или пассажир)
2. Укажите точки маршрута
3. Дождитесь совпадения
4. Свяжитесь с попутчиком
    """
    await update.message.reply_text(help_text)