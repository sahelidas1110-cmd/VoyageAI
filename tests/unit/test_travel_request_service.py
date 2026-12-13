from datetime import date

import pytest

from voyageai.services.travel_request_service import (
    update_travel_request_service,
)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from voyageai.database.connection import Base
from voyageai.database.models import TravelRequestModel


@pytest.fixture
def db_session():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()

def test_update_rejects_inconsistent_trip_duration(db_session):
    """Reject an update when dates and trip duration do not match."""

    # Arrange: create an existing travel request.
    # This test assumes your existing db_session fixture
    # creates a test database and its tables.

    from voyageai.database.models import TravelRequestModel

    travel_request = TravelRequestModel(
        start_date=date(2027, 1, 10),
        end_date=date(2027, 1, 16),
        trip_duration_days=7,
        number_of_adults=2,
    )

    db_session.add(travel_request)
    db_session.commit()
    db_session.refresh(travel_request)

    # Act and assert: changing only the end date must fail.
    with pytest.raises(
        ValueError,
        match="Trip duration must match",
    ):
        update_travel_request_service(
            db=db_session,
            request_id=travel_request.id,
            update_data={"end_date": date(2027, 1, 20)},
        )

def test_update_rejects_none_for_non_nullable_field(db_session):
    """Reject None for a field that cannot be null."""

    from voyageai.database.models import TravelRequestModel

    travel_request = TravelRequestModel(
        trip_duration_days=7,
        number_of_adults=2,
    )

    db_session.add(travel_request)
    db_session.commit()
    db_session.refresh(travel_request)

    with pytest.raises(
        ValueError,
        match="number_of_adults cannot be null",
    ):
        update_travel_request_service(
            db=db_session,
            request_id=travel_request.id,
            update_data={"number_of_adults": None},
        )

def test_update_allows_none_for_nullable_field(db_session):
    """Allow None for fields that are nullable."""

    from voyageai.database.models import TravelRequestModel

    travel_request = TravelRequestModel(
        trip_duration_days=7,
        number_of_adults=2,
        total_budget=50000,
    )

    db_session.add(travel_request)
    db_session.commit()
    db_session.refresh(travel_request)

    updated_request = update_travel_request_service(
        db=db_session,
        request_id=travel_request.id,
        update_data={"total_budget": None},
    )

    assert updated_request is not None
    assert updated_request.total_budget is None

from voyageai.schemas.travel import TravelPace


def test_update_converts_enum_to_string(db_session):
    """Convert enum values into strings before database persistence."""

    from voyageai.database.models import TravelRequestModel

    travel_request = TravelRequestModel(
        trip_duration_days=7,
        number_of_adults=2,
    )

    db_session.add(travel_request)
    db_session.commit()
    db_session.refresh(travel_request)

    updated_request = update_travel_request_service(
        db=db_session,
        request_id=travel_request.id,
        update_data={"travel_pace": TravelPace.RELAXED},
    )

    assert updated_request is not None
    assert updated_request.travel_pace == "relaxed"