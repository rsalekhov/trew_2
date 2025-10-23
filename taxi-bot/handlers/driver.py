from utils.matching import find_matches_for_driver
from keyboards.inline import get_match_keyboard
from telegram import Update
from telegram.ext import ContextTypes
from keyboards.main_menu import get_cancel_keyboard
from utils.states import States
from database import db
from models import Driver, Passenger

async def driver_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начало регистрации водителя"""
    await update.message.reply_text(
        "🚗 Отлично! Вы выбрали роль водителя.\n\n"
        "Введите начальную точку вашего маршрута:",
        reply_markup=get_cancel_keyboard()
    )
    return States.DRIVER_ENTER_START

async def driver_enter_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение начальной точки водителя"""
    start_point = update.message.text
    context.user_data['driver_start'] = start_point

    await update.message.reply_text(
        "📍 Начальная точка сохранена.\n\n"
        "Теперь введите конечную точку маршрута:"
    )
    return States.DRIVER_ENTER_END

async def driver_enter_end(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение конечной точки и создание записи водителя"""
    end_point = update.message.text
    user = update.message.from_user

    session = db.get_session()
    try:
        # Создаем или обновляем запись водителя
        driver = session.query(Driver).filter(Driver.user_id == user.id).first()
        if not driver:
            driver = Driver(
                user_id=user.id,
                username=user.username,
                start_point=context.user_data['driver_start'],
                end_point=end_point,
                status='active'
            )
            session.add(driver)
            session.commit()
        else:
            driver.start_point = context.user_data['driver_start']
            driver.end_point = end_point
            driver.status = 'active'
            session.commit()

        # ИЩЕМ СОВПАДЕНИЯ ПОСЛЕ СОХРАНЕНИЯ
        matches = find_matches_for_driver(driver.id)

        # Просто показываем сообщение о сохранении
        await update.message.reply_text(
            f"✅ Ваш маршрут сохранен!\n\n"
            f"🚗 Маршрут: {context.user_data['driver_start']} → {end_point}\n\n"
            f"Ищем пассажиров... ⏳",
            reply_markup=get_cancel_keyboard()
        )

    except Exception as e:
        session.rollback()
        await update.message.reply_text(
            "❌ Произошла ошибка при сохранении данных. Попробуйте снова."
        )
    finally:
        session.close()

    # Очищаем временные данные
    context.user_data.pop('driver_start', None)

    return States.SELECTING_ROLE