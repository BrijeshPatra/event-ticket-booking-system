
import pytest

from alembic import command
from alembic.config import Config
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
        with engine.begin() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if database_name != "event_ticket_booking_test":
                raise RuntimeError("Unsafe test database")

            alembic_config = Config("alembic.ini")

            alembic_config.attributes["connection"] = connection

            command.upgrade(alembic_config, "head")

        yield engine

    finally:
        engine.dispose()
