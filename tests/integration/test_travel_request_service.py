import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from voyageai.database.connection import Base
from voyageai.schemas.travel import (
    DestinationRequest,
    DietaryPreference,
    TravelPace,
    TravelRequest,
)
from voyageai.services.travel_request_service import (
    create_travel_request_service,
    delete_travel_request_service,
    get_travel_request_service,
    update_travel_request_service,
)


@pytest.fixture
def db_session():
    """Provide an isolated in-memory SQLite database for each test."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_create_travel_request_with_destination(db_session):
    """Test creating and persisting a travel request with a destination."""

    travel_request = TravelRequest(
        trip_duration_days=5,
        number_of_adults=2,
        interests=["culture", "food"],
        travel_pace=TravelPace.RELAXED,
        dietary_preferences=[DietaryPreference.VEGETARIAN],
        destinations=[
            DestinationRequest(
                country="Japan",
                locations=["Tokyo", "Kyoto"],
            )
        ],
    )

    saved_request = create_travel_request_service(
        db_session,
        travel_request,
    )

    assert saved_request.id is not None
    assert saved_request.trip_duration_days == 5
    assert saved_request.number_of_adults == 2
    assert saved_request.travel_pace == "relaxed"
    assert saved_request.dietary_preferences == ["vegetarian"]

    assert len(saved_request.destinations) == 1
    assert saved_request.destinations[0].country == "Japan"
    assert saved_request.destinations[0].locations == ["Tokyo", "Kyoto"]


def test_create_travel_request_with_multiple_destinations(db_session):
    """Test persisting multiple destinations for one travel request."""

    travel_request = TravelRequest(
        trip_duration_days=10,
        number_of_adults=2,
        destinations=[
            DestinationRequest(
                country="Japan",
                locations=["Tokyo", "Kyoto"],
            ),
            DestinationRequest(
                country="South Korea",
                locations=["Seoul", "Busan"],
            ),
        ],
    )

    saved_request = create_travel_request_service(
        db_session,
        travel_request,
    )

    assert len(saved_request.destinations) == 2
    assert saved_request.destinations[0].country == "Japan"
    assert saved_request.destinations[1].country == "South Korea"


def test_get_travel_request_by_id(db_session):
    """Test retrieving an existing travel request by its ID."""

    travel_request = TravelRequest(
        trip_duration_days=7,
        number_of_adults=2,
        destinations=[
            DestinationRequest(
                country="Japan",
                locations=["Tokyo", "Kyoto"],
            )
        ],
    )

    saved_request = create_travel_request_service(
        db_session,
        travel_request,
    )

    retrieved_request = get_travel_request_service(
        db_session,
        saved_request.id,
    )

    assert retrieved_request is not None
    assert retrieved_request.id == saved_request.id
    assert retrieved_request.trip_duration_days == 7
    assert retrieved_request.destinations[0].country == "Japan"


def test_get_nonexistent_travel_request(db_session):
    """Test retrieving a travel request that does not exist."""

    retrieved_request = get_travel_request_service(
        db_session,
        request_id=9999,
    )

    assert retrieved_request is None


def test_update_travel_request(db_session):
    """Test updating an existing travel request."""

    travel_request = TravelRequest(
        trip_duration_days=7,
        number_of_adults=2,
        interests=["culture"],
    )

    saved_request = create_travel_request_service(
        db_session,
        travel_request,
    )

    updated_request = update_travel_request_service(
        db_session,
        saved_request.id,
        {
            "trip_duration_days": 10,
            "interests": ["culture", "food"],
        },
    )

    assert updated_request is not None
    assert updated_request.id == saved_request.id
    assert updated_request.trip_duration_days == 10
    assert updated_request.interests == ["culture", "food"]


def test_update_nonexistent_travel_request(db_session):
    """Test updating a travel request that does not exist."""

    updated_request = update_travel_request_service(
        db_session,
        request_id=9999,
        update_data={"trip_duration_days": 10},
    )

    assert updated_request is None


def test_delete_travel_request(db_session):
    """Test deleting an existing travel request."""

    travel_request = TravelRequest(
        trip_duration_days=7,
        number_of_adults=2,
    )

    saved_request = create_travel_request_service(
        db_session,
        travel_request,
    )

    deleted = delete_travel_request_service(
        db_session,
        saved_request.id,
    )

    assert deleted is True

    retrieved_request = get_travel_request_service(
        db_session,
        saved_request.id,
    )

    assert retrieved_request is None


def test_delete_nonexistent_travel_request(db_session):
    """Test deleting a travel request that does not exist."""

    deleted = delete_travel_request_service(
        db_session,
        request_id=9999,
    )

    assert deleted is False
