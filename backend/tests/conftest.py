
import pytest

from sqlalchemy import create_engine, text
from app.core.config import settings


@pytest.fixture(scope="session")
def test_engine():
    if not settings.test_database_url:
        raise RuntimeError("TEST_DATABASE_URL is not configured")

    engine = create_engine(
        settings.test_database_url,
        pool_pre_ping=True
    )

    try:
        with engine.connect() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if database_name != "event_ticket_booking_test":
                raise RuntimeError("Unsafe test database")

        yield engine

    finally:
        engine.dispose()
