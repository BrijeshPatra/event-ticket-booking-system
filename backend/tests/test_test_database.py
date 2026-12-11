from sqlalchemy import text


def test_isolated_database_connection(test_engine):
    with test_engine.connect() as connection:
        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        assert database_name == "event_ticket_booking_test"