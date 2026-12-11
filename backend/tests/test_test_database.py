
from sqlalchemy import create_engine, text

from app.core.config import settings


def test_database_connection():
    test_engine = create_engine(settings.test_database_url)

    try:
        with test_engine.connect() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            assert database_name == "event_ticket_booking_test"
    finally:
        test_engine.dispose()
