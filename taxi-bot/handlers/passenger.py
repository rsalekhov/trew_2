from utils.matching import find_matches_for_passenger
from keyboards.inline import get_match_keyboard
from telegram import Update
from telegram.ext import ContextTypes
from keyboards.main_menu import get_cancel_keyboard
from utils.states import States
from database import db
from models import Passenger, Driver

async def passenger_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начало регистрации пассажира"""
    await update.message.reply_text(
        "👤 Отлично! Вы выбрали роль пассажира.\n\n"
        "Введите начальную точку вашего маршрута:",
        reply_markup=get_cancel_keyboard()
    )
    return States.PASSENGER_ENTER_START

async def passenger_enter_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение начальной точки пассажира"""
    start_point = update.message.text
    context.user_data['passenger_start'] = start_point

    await update.message.reply_text(
        "📍 Начальная точка сохранена.\n\n"
        "Теперь введите конечную точку маршрута:"
    )
    return States.PASSENGER_ENTER_END

async def passenger_enter_end(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Сохранение конечной точки и создание записи пассажира"""
    end_point = update.message.text
    user = update.message.from_user

    session = db.get_session()
    try:
        # Создаем или обновляем запись пассажира
        passenger = session.query(Passenger).filter(Passenger.user_id == user.id).first()
        if not passenger:
            passenger = Passenger(
                user_id=user.id,
                username=user.username,
                start_point=context.user_data['passenger_start'],
                end_point=end_point,
                status='active'
            )
            session.add(passenger)
            session.commit()
        else:
            passenger.start_point = context.user_data['passenger_start']
            passenger.end_point = end_point
            passenger.status = 'active'
            session.commit()

        # ИЩЕМ СОВПАДЕНИЯ ПОСЛЕ СОХРАНЕНИЯ
        matches = find_matches_for_passenger(passenger.id)

        # Просто показываем сообщение о сохранении
        await update.message.reply_text(
            f"✅ Ваш маршрут сохранен!\n\n"
            f"👤 Маршрут: {context.user_data['passenger_start']} → {end_point}\n\n"
            f"Ищем водителей... ⏳",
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
    context.user_data.pop('passenger_start', None)

    return States.SELECTING_ROLE