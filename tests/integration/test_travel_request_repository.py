import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from voyageai.database.connection import Base
from voyageai.database.models import TravelRequestModel
from voyageai.database.repository import (
    create_travel_request,
    delete_travel_request,
    get_all_travel_requests,
    get_travel_request_by_id,
    update_travel_request,
)


def test_create_travel_request():
    """Test creating and persisting a travel request through the repository."""

    test_engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        travel_request = TravelRequestModel(
            trip_duration_days=7,
            number_of_adults=2,
            number_of_children=0,
            number_of_infants=0,
        )

        saved_request = create_travel_request(
            session,
            travel_request,
        )

        assert saved_request.id is not None
        assert saved_request.trip_duration_days == 7
        assert saved_request.number_of_adults == 2

    test_engine.dispose()


def test_get_travel_request_by_id():
    """Test retrieving a travel request by its database ID."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        travel_request = TravelRequestModel(
            trip_duration_days=7,
            number_of_adults=2,
            number_of_children=0,
            number_of_infants=0,
        )

        saved_request = create_travel_request(session, travel_request)

        retrieved_request = get_travel_request_by_id(
            session,
            saved_request.id,
        )

        assert retrieved_request is not None
        assert retrieved_request.id == saved_request.id
        assert retrieved_request.trip_duration_days == 7

    test_engine.dispose()


def test_get_travel_request_by_id_returns_none_when_not_found():
    """Test retrieving a nonexistent travel request."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        retrieved_request = get_travel_request_by_id(session, 999)

        assert retrieved_request is None

    test_engine.dispose()


def test_get_all_travel_requests():
    """Test retrieving all saved travel requests."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        for duration in [5, 7, 10]:
            travel_request = TravelRequestModel(
                trip_duration_days=duration,
                number_of_adults=2,
                number_of_children=0,
                number_of_infants=0,
            )
            create_travel_request(session, travel_request)

        requests = get_all_travel_requests(session)

        assert len(requests) == 3
        assert [request.id for request in requests] == [1, 2, 3]
        assert [request.trip_duration_days for request in requests] == [5, 7, 10]

    test_engine.dispose()


def test_delete_travel_request():
    """Test deleting an existing travel request."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        travel_request = TravelRequestModel(
            trip_duration_days=7,
            number_of_adults=2,
            number_of_children=0,
            number_of_infants=0,
        )

        saved_request = create_travel_request(session, travel_request)

        result = delete_travel_request(session, saved_request.id)

        assert result is True
        assert get_travel_request_by_id(session, saved_request.id) is None

    test_engine.dispose()


def test_delete_travel_request_returns_false_when_not_found():
    """Test deleting a nonexistent travel request."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        result = delete_travel_request(session, 999)

        assert result is False

    test_engine.dispose()


def test_get_all_travel_requests_with_pagination():
    """Test retrieving travel requests with pagination."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        for duration in [3, 5, 7, 10, 12]:
            travel_request = TravelRequestModel(
                trip_duration_days=duration,
                number_of_adults=2,
                number_of_children=0,
                number_of_infants=0,
            )
            create_travel_request(session, travel_request)

        requests = get_all_travel_requests(
            session,
            skip=1,
            limit=2,
        )

        assert len(requests) == 2
        assert [request.trip_duration_days for request in requests] == [5, 7]

    test_engine.dispose()


def test_update_travel_request():
    """Test updating an existing travel request."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        travel_request = TravelRequestModel(
            trip_duration_days=7,
            number_of_adults=2,
            number_of_children=0,
            number_of_infants=0,
        )

        saved_request = create_travel_request(session, travel_request)

        updated_request = update_travel_request(
            session,
            saved_request.id,
            {
                "trip_duration_days": 10,
                "number_of_adults": 3,
            },
        )

        assert updated_request is not None
        assert updated_request.trip_duration_days == 10
        assert updated_request.number_of_adults == 3

    test_engine.dispose()


def test_update_travel_request_returns_none_when_not_found():
    """Test updating a nonexistent travel request."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        result = update_travel_request(
            session,
            999,
            {"trip_duration_days": 10},
        )

        assert result is None

    test_engine.dispose()


def test_update_travel_request_rejects_unapproved_fields():
    """Test that unapproved fields raise a ValueError."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        travel_request = TravelRequestModel(
            trip_duration_days=7,
            number_of_adults=2,
            number_of_children=0,
            number_of_infants=0,
        )

        saved_request = create_travel_request(session, travel_request)

        with pytest.raises(ValueError, match="Fields cannot be updated"):
            update_travel_request(
                session,
                saved_request.id,
                {
                    "trip_duration_days": 10,
                    "id": 999,
                },
            )

        session.refresh(saved_request)

        assert saved_request.trip_duration_days == 7
        assert saved_request.id != 999

    test_engine.dispose()


def test_update_travel_request_rejects_unknown_fields():
    """Test that unknown fields raise a ValueError."""

    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    with TestSessionLocal() as session:
        travel_request = TravelRequestModel(
            trip_duration_days=7,
            number_of_adults=2,
            number_of_children=0,
            number_of_infants=0,
        )

        saved_request = create_travel_request(session, travel_request)

        with pytest.raises(ValueError, match="Fields cannot be updated"):
            update_travel_request(
                session,
                saved_request.id,
                {
                    "trip_duration_days": 10,
                    "unknown_field": "unexpected value",
                },
            )

        session.refresh(saved_request)

        assert saved_request.trip_duration_days == 7

    test_engine.dispose()
