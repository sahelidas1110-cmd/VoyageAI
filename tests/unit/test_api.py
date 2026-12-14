
from fastapi.testclient import TestClient

from voyageai.api.main import app

from voyageai.schemas.travel import TravelRequest

from voyageai.api.schemas import (
    TravelRequestResponse,
    TravelRequestUpdate,
)

from voyageai.api.dependencies import get_db

from datetime import datetime, timezone

from voyageai.database.models import (
    TravelDestinationModel,
    TravelRequestModel,
)

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from voyageai.api.dependencies import get_db
from voyageai.database.connection import Base

from unittest.mock import MagicMock

from voyageai.api.dependencies import get_workflow_manager

from voyageai.database.models import WorkflowExecutionModel

client = TestClient(app)


def test_health_endpoint():
    """Health endpoint should return the expected application status."""

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "VoyageAI",
    }


def test_api_openapi_documentation():
    """FastAPI should expose its OpenAPI schema."""

    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert schema["info"]["title"] == "VoyageAI API"
    assert "/api/v1/health" in schema["paths"]


def test_travel_request_response_schema():
    """API response should contain the saved travel request fields."""

    response = TravelRequestResponse(
        id=1,
        start_date=None,
        end_date=None,
        trip_duration_days=7,
        number_of_adults=2,
        number_of_children=0,
        number_of_infants=0,
        total_budget=None,
        currency=None,
        interests=[],
        travel_pace=None,
        budget_preference=None,
        accommodation_preferences=[],
        dietary_preferences=[],
        transportation_preferences=[],
        accommodation_budget=None,
        travel_purpose=[],
        date_flexibility="fixed",
        departure_location=None,
        return_location=None,
        travel_companions=[],
        accessibility_requirements=[],
        additional_preferences=[],
        created_at=datetime.now(timezone.utc),
        destinations=[],
    )

    assert response.id == 1
    assert response.trip_duration_days == 7
    assert response.number_of_adults == 2
    assert response.number_of_children == 0
    assert response.destinations == []
    assert response.start_date is None
    assert response.total_budget is None


def test_get_db_closes_session(monkeypatch):
    """Database dependency should close its session after use."""

    class FakeSession:
        closed = False

        def close(self):
            self.closed = True

    fake_session = FakeSession()

    monkeypatch.setattr(
        "voyageai.database.connection.SessionLocal",
        lambda: fake_session,
    )

    db_generator = get_db()
    db = next(db_generator)

    assert db is fake_session
    assert fake_session.closed is False

    db_generator.close()

    assert fake_session.closed is True

def test_travel_request_response_from_orm_model():
    """Pydantic should convert SQLAlchemy models into API responses."""

    db_request = TravelRequestModel(
        id=1,
        trip_duration_days=7,
        number_of_adults=2,
        number_of_children=0,
        number_of_infants=0,
        interests=["nature"],
        date_flexibility="fixed",
        accommodation_preferences=[],
        dietary_preferences=[],
        transportation_preferences=[],
        travel_purpose=[],
        travel_companions=[],
        accessibility_requirements=[],
        additional_preferences=[],
        created_at=datetime.now(timezone.utc),
        destinations=[
            TravelDestinationModel(
                id=1,
                country="Japan",
                locations=["Tokyo", "Kyoto"],
            )
        ],
    )

    response = TravelRequestResponse.model_validate(db_request)

    assert response.id == 1
    assert response.trip_duration_days == 7
    assert response.number_of_adults == 2
    assert len(response.destinations) == 1
    assert response.destinations[0].country == "Japan"
    assert response.destinations[0].locations == ["Tokyo", "Kyoto"]


def test_create_travel_request_endpoint(test_client):
    """API should create and return a saved travel request."""

    response = test_client.post(
        "/api/v1/travel-requests",
        json={
            "trip_duration_days": 7,
            "number_of_adults": 2,
            "destinations": [
                {
                    "country": "Japan",
                    "locations": ["Tokyo", "Kyoto"],
                }
            ],
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["trip_duration_days"] == 7
    assert data["number_of_adults"] == 2
    assert data["number_of_children"] == 0
    assert len(data["destinations"]) == 1
    assert data["destinations"][0]["country"] == "Japan"
    assert data["destinations"][0]["locations"] == ["Tokyo", "Kyoto"]

    saved_request = test_client.get(
        f"/api/v1/travel-requests/{data['id']}"
    )

    assert saved_request.status_code == 200

@pytest.fixture
def test_client():
    """Provide an API client connected to an isolated test database."""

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

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    mock_workflow_manager = MagicMock()
    app.dependency_overrides[get_workflow_manager] = (
        lambda: mock_workflow_manager
    )

    mock_workflow_manager.graph.invoke.return_value = {
        "workflow_status": "completed"
    }
    
    with TestClient(app) as test_client:
        test_client.mock_workflow_manager = mock_workflow_manager
        test_client.db_session_factory = TestingSessionLocal
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_create_travel_request_with_invalid_data(test_client):
    """API should reject invalid travel request data."""

    response = test_client.post(
        "/api/v1/travel-requests",
        json={
            "trip_duration_days": -5,
            "number_of_adults": 0,
        },
    )

    assert response.status_code == 422

def test_get_nonexistent_travel_request(test_client):
    """API should return 404 when a travel request does not exist."""

    response = test_client.get("/api/v1/travel-requests/99999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Travel request not found."
    }

def test_create_and_retrieve_travel_request(test_client):
    """A created travel request should be retrievable from the database."""

    create_response = test_client.post(
        "/api/v1/travel-requests",
        json={
            "trip_duration_days": 7,
            "number_of_adults": 2,
            "destinations": [
                {
                    "country": "Japan",
                    "locations": ["Tokyo", "Kyoto"],
                }
            ],
        },
    )

    assert create_response.status_code == 201

    request_id = create_response.json()["id"]

    retrieve_response = test_client.get(
        f"/api/v1/travel-requests/{request_id}"
    )

    assert retrieve_response.status_code == 200

    retrieved_data = retrieve_response.json()

    assert retrieved_data["id"] == request_id
    assert retrieved_data["trip_duration_days"] == 7
    assert retrieved_data["destinations"][0]["country"] == "Japan"

def test_get_all_travel_requests_with_pagination(test_client):
    """API should return travel requests according to pagination parameters."""

    created_ids = []

    for duration in [5, 7, 10]:
        response = test_client.post(
            "/api/v1/travel-requests",
            json={
                "trip_duration_days": duration,
                "number_of_adults": 2,
            },
        )

        assert response.status_code == 201
        created_ids.append(response.json()["id"])

    response = test_client.get(
        "/api/v1/travel-requests",
        params={"skip": 1, "limit": 1},
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == created_ids[1]
    assert data[0]["trip_duration_days"] == 7

def test_travel_request_update_schema_validation():
    """Update schema should accept valid partial updates and reject invalid values."""

    # Valid partial update
    update = TravelRequestUpdate(
        trip_duration_days=10,
        number_of_adults=2,
        travel_pace="relaxed",
    )

    assert update.trip_duration_days == 10
    assert update.number_of_adults == 2

    # Invalid trip duration
    with pytest.raises(ValueError):
        TravelRequestUpdate(trip_duration_days=-5)

    # Invalid number of adults
    with pytest.raises(ValueError):
        TravelRequestUpdate(number_of_adults=0)

    # Invalid enum value
    with pytest.raises(ValueError):
        TravelRequestUpdate(travel_pace="super_fast")

def test_update_travel_request_endpoint(test_client):
    """API should update an existing travel request."""

    create_response = test_client.post(
        "/api/v1/travel-requests",
        json={
            "trip_duration_days": 7,
            "number_of_adults": 2,
        },
    )

    assert create_response.status_code == 201

    request_id = create_response.json()["id"]

    update_response = test_client.put(
        f"/api/v1/travel-requests/{request_id}",
        json={
            "trip_duration_days": 10,
            "number_of_adults": 3,
            "travel_pace": "relaxed",
        },
    )

    assert update_response.status_code == 200

    data = update_response.json()

    assert data["id"] == request_id
    assert data["trip_duration_days"] == 10
    assert data["number_of_adults"] == 3
    assert data["travel_pace"] == "relaxed"

def test_update_nonexistent_travel_request(test_client):
    """API should return 404 when updating a nonexistent request."""

    response = test_client.put(
        "/api/v1/travel-requests/99999",
        json={
            "trip_duration_days": 10,
        },
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Travel request not found."
    }

def test_update_travel_request_with_invalid_data(test_client):
    """API should reject invalid values in travel request updates."""

    create_response = test_client.post(
        "/api/v1/travel-requests",
        json={
            "trip_duration_days": 7,
            "number_of_adults": 2,
        },
    )

    request_id = create_response.json()["id"]

    response = test_client.put(
        f"/api/v1/travel-requests/{request_id}",
        json={
            "trip_duration_days": -5,
        },
    )

    assert response.status_code == 422

def test_delete_travel_request_endpoint(test_client):
    create_response = test_client.post(
        "/api/v1/travel-requests",
        json={
            "trip_duration_days": 7,
            "number_of_adults": 2,
        },
    )

    request_id = create_response.json()["id"]

    delete_response = test_client.delete(
        f"/api/v1/travel-requests/{request_id}"
    )

    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response = test_client.get(
        f"/api/v1/travel-requests/{request_id}"
    )

    assert get_response.status_code == 404

def test_delete_nonexistent_travel_request(test_client):
    response = test_client.delete(
        "/api/v1/travel-requests/99999"
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Travel request not found."
    }

def test_start_workflow_endpoint(test_client):
    """Test starting a workflow for an existing travel request."""

    travel_request_payload = {
        "destination": "Japan",
        "trip_duration_days": 7,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    }

    create_response = test_client.post(
        "/api/v1/travel-requests",
        json=travel_request_payload,
    )

    request_id = create_response.json()["id"]

    response = test_client.post(
        f"/api/v1/travel-requests/{request_id}/workflows"
    )

    assert response.status_code == 201

    data = response.json()

    assert data["travel_request_id"] == request_id
    assert data["thread_id"]
    assert data["status"] == "completed"
    assert data["error_message"] is None

def test_get_workflow_execution_endpoint(test_client):
    """Test retrieving an existing workflow execution."""

    travel_request_payload = {
        "destination": "Japan",
        "trip_duration_days": 7,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    }

    create_response = test_client.post(
        "/api/v1/travel-requests",
        json=travel_request_payload,
    )
    request_id = create_response.json()["id"]

    start_response = test_client.post(
        f"/api/v1/travel-requests/{request_id}/workflows"
    )
    execution_id = start_response.json()["id"]

    response = test_client.get(
        f"/api/v1/travel-requests/{request_id}/workflows/{execution_id}"
    )

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == execution_id
    assert data["travel_request_id"] == request_id
    assert data["status"] == "completed"

def test_get_workflow_execution_with_wrong_request_id(test_client):
    """Test that an execution cannot be retrieved using another request ID."""

    travel_request_payload = {
        "destination": "Japan",
        "trip_duration_days": 7,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    }

    first_response = test_client.post(
        "/api/v1/travel-requests",
        json=travel_request_payload,
    )
    first_request_id = first_response.json()["id"]

    second_response = test_client.post(
        "/api/v1/travel-requests",
        json=travel_request_payload,
    )
    second_request_id = second_response.json()["id"]

    start_response = test_client.post(
        f"/api/v1/travel-requests/{first_request_id}/workflows"
    )
    execution_id = start_response.json()["id"]

    response = test_client.get(
        f"/api/v1/travel-requests/{second_request_id}/workflows/{execution_id}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Workflow execution not found."

def test_resume_workflow_endpoint(test_client):
    """Test successfully resuming an interrupted workflow."""

    travel_request_payload = {
        "destination": "Japan",
        "trip_duration_days": 7,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    }

    create_response = test_client.post(
        "/api/v1/travel-requests",
        json=travel_request_payload,
    )
    request_id = create_response.json()["id"]

    start_response = test_client.post(
        f"/api/v1/travel-requests/{request_id}/workflows"
    )
    execution_id = start_response.json()["id"]

    with test_client.db_session_factory() as db:
        execution = db.get(WorkflowExecutionModel, execution_id)
        execution.status = "awaiting_user"
        db.commit()

    mock_manager = test_client.mock_workflow_manager

    mock_manager.graph.invoke.return_value = {
        "workflow_status": "completed"
    }

    mock_manager.graph.get_state.return_value = MagicMock(
        tasks=[
            MagicMock(interrupts=[MagicMock()])
        ]
    )

    response = test_client.post(
        f"/api/v1/travel-requests/{request_id}/workflows/{execution_id}/resume",
        json={
            "user_response": "I prefer a relaxed travel itinerary."
        },
    )

    assert response.status_code == 200
    assert response.json()["id"] == execution_id
    assert response.json()["status"] == "completed"

def test_resume_completed_workflow_returns_400(test_client):
    """Test that a completed workflow cannot be resumed."""

    travel_request_payload = {
        "destination": "Japan",
        "trip_duration_days": 7,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    }

    create_response = test_client.post(
        "/api/v1/travel-requests",
        json=travel_request_payload,
    )
    request_id = create_response.json()["id"]

    start_response = test_client.post(
        f"/api/v1/travel-requests/{request_id}/workflows"
    )
    execution_id = start_response.json()["id"]

    response = test_client.post(
        f"/api/v1/travel-requests/{request_id}/workflows/{execution_id}/resume",
        json={
            "user_response": "Please continue."
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Workflow is not waiting for user input or approval."
    )

def test_resume_workflow_with_wrong_request_id_returns_404(test_client):
    """Test that a workflow cannot be resumed using another request ID."""

    payload = {
        "destination": "Japan",
        "trip_duration_days": 7,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    }

    first_response = test_client.post(
        "/api/v1/travel-requests",
        json=payload,
    )
    first_request_id = first_response.json()["id"]

    second_response = test_client.post(
        "/api/v1/travel-requests",
        json=payload,
    )
    second_request_id = second_response.json()["id"]

    start_response = test_client.post(
        f"/api/v1/travel-requests/{first_request_id}/workflows"
    )
    execution_id = start_response.json()["id"]

    response = test_client.post(
        f"/api/v1/travel-requests/{second_request_id}/workflows/{execution_id}/resume",
        json={
            "user_response": "Please continue."
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Workflow execution not found."

def test_get_workflow_result_endpoint(test_client):
    """API should return agent results from a workflow checkpoint."""

    payload = {
        "destination": "Japan",
        "trip_duration_days": 7,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    }

    create_response = test_client.post(
        "/api/v1/travel-requests",
        json=payload,
    )
    request_id = create_response.json()["id"]

    start_response = test_client.post(
        f"/api/v1/travel-requests/{request_id}/workflows"
    )
    execution_id = start_response.json()["id"]

    checkpoint_state = {
        "workflow_status": "completed",
        "research_results": [{"destination": "Japan"}],
        "itinerary": {"days": []},
        "budget_breakdown": {"total": 1500},
        "review_feedback": {"review_status": "approved"},
        "clarification_questions": [],
        "approval_status": "approved",
        "error_message": None,
    }

    from types import SimpleNamespace

    test_client.mock_workflow_manager.graph.get_state.return_value = (
        SimpleNamespace(values=checkpoint_state)
    )

    response = test_client.get(
        f"/api/v1/travel-requests/{request_id}/workflows/"
        f"{execution_id}/result"
    )

    assert response.status_code == 200
    assert response.json() == checkpoint_state

    test_client.mock_workflow_manager.graph.get_state.assert_called_once_with(
        {
            "configurable": {
                "thread_id": start_response.json()["thread_id"],
            }
        }
    )