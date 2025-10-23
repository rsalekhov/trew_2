import logging
from database import db
from models import Driver, Passenger, Match
from keyboards.inline import get_match_keyboard

logger = logging.getLogger(__name__)

# Глобальная переменная для хранения application
_app = None

def set_application(app):
    """Установить application для отправки уведомлений"""
    global _app
    _app = app

async def send_match_notification(chat_id, message_text, match_id):
    """Отправить уведомление о совпадении"""
    if _app:
        try:
            await _app.bot.send_message(
                chat_id=chat_id,
                text=message_text,
                reply_markup=get_match_keyboard(match_id)
            )
            print(f"Уведомление отправлено пользователю {chat_id}")
        except Exception as e:
            print(f"Ошибка отправки уведомления: {e}")

def find_matches_for_driver(driver_id):
    """Найти пассажиров для водителя"""
    session = db.get_session()
    try:
        driver = session.query(Driver).filter(Driver.id == driver_id).first()
        if not driver or driver.status != 'active':
            return []

        print(f"Searching for passengers matching driver {driver_id}")

        # Ищем пассажиров с таким же маршрутом
        passengers = session.query(Passenger).filter(
            Passenger.status == 'active',
            Passenger.start_point == driver.start_point,
            Passenger.end_point == driver.end_point,
            Passenger.user_id != driver.user_id
        ).all()

        print(f"Found {len(passengers)} matching passengers")

        matches = []
        for passenger in passengers:
            # Проверяем нет ли уже существующего матча
            existing_match = session.query(Match).filter(
                Match.driver_id == driver.id,
                Match.passenger_id == passenger.id,
                Match.status.in_(['proposed', 'accepted'])
            ).first()
            
            if not existing_match:
                # Создаем новый матч
                match = Match(
                    driver_id=driver.id,
                    passenger_id=passenger.id,
                    status='proposed'
                )
                session.add(match)
                session.commit()
                
                # Отправляем уведомление водителю
                message_text = (
                    f"🎯 Найден пассажир!\n\n"
                    f"Маршрут: {driver.start_point} → {driver.end_point}\n"
                    f"Username: @{passenger.username if passenger.username else 'не указан'}\n\n"
                    f"Хотите принять заказ?"
                )
                
                # Используем asyncio для отправки уведомления
                import asyncio
                asyncio.create_task(send_match_notification(
                    driver.user_id, message_text, match.id
                ))
                
                matches.append(match)
                print(f"Создано совпадение и отправлено уведомление водителю {driver.user_id}")
        
        return matches
        
    except Exception as e:
        session.rollback()
        logger.error(f"Error finding matches for driver {driver_id}: {e}")
        print(f"ERROR in matching: {e}")
        return []
    finally:
        session.close()

def find_matches_for_passenger(passenger_id):
    """Найти водителей для пассажира"""
    session = db.get_session()
    try:
        passenger = session.query(Passenger).filter(Passenger.id == passenger_id).first()
        if not passenger or passenger.status != 'active':
            return []

        print(f"Searching for drivers matching passenger {passenger_id}")

        # Ищем водителей с таким же маршрутом
        drivers = session.query(Driver).filter(
            Driver.status == 'active',
            Driver.start_point == passenger.start_point,
            Driver.end_point == passenger.end_point,
            Driver.user_id != passenger.user_id
        ).all()

        print(f"Found {len(drivers)} matching drivers")

        matches = []
        for driver in drivers:
            # Проверяем нет ли уже существующего матча
            existing_match = session.query(Match).filter(
                Match.driver_id == driver.id,
                Match.passenger_id == passenger.id,
                Match.status.in_(['proposed', 'accepted'])
            ).first()
            
            if not existing_match:
                # Создаем новый матч
                match = Match(
                    driver_id=driver.id,
                    passenger_id=passenger.id,
                    status='proposed'
                )
                session.add(match)
                session.commit()
                
                # Отправляем уведомление пассажиру
                message_text = (
                    f"🎯 Найден водитель!\n\n"
                    f"Маршрут: {passenger.start_point} → {passenger.end_point}\n"
                    f"Username: @{driver.username if driver.username else 'не указан'}\n\n"
                    f"Хотите принять предложение?"
                )
                
                # Используем asyncio для отправки уведомления
                import asyncio
                asyncio.create_task(send_match_notification(
                    passenger.user_id, message_text, match.id
                ))
                
                matches.append(match)
                print(f"Создано совпадение и отправлено уведомление пассажиру {passenger.user_id}")
        
        return matches
        
    except Exception as e:
        session.rollback()
        logger.error(f"Error finding matches for passenger {passenger_id}: {e}")
        print(f"ERROR in matching: {e}")
        return []
    finally:
        session.close()
