
import pytest

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

from app.core.config import settings
from app.database.connection import get_db
from app.main import app


@pytest.fixture(scope="session")
def test_engine():
    if not settings.test_database_url:
        raise RuntimeError("TEST_DATABASE_URL is not configured")

    engine = create_engine(
        settings.test_database_url,
        pool_pre_ping=True,
        hide_parameters=True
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


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )

    try:
        yield session

    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)
