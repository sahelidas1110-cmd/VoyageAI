import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from voyageai.database.connection import Base
from voyageai.database.models import TravelRequestModel

from datetime import date
from decimal import Decimal

from unittest.mock import MagicMock

from langgraph.types import Command

from voyageai.services.workflow_service import (
    build_initial_workflow_state,
    create_workflow_execution_service,
    execute_workflow,
    get_workflow_execution_service,
    persist_workflow_status,
    resume_workflow,
    serialize_travel_request,
)
from voyageai.schemas.travel import TravelRequest
from voyageai.services.travel_request_service import (
    create_travel_request_service,
)

@pytest.fixture
def db_session():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    testing_session = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=test_engine)
    db = testing_session()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


def test_create_workflow_execution_service(db_session):
    travel_request = TravelRequestModel(
        trip_duration_days=7,
        number_of_adults=2,
    )

    db_session.add(travel_request)
    db_session.commit()
    db_session.refresh(travel_request)

    result = create_workflow_execution_service(
        db=db_session,
        travel_request_id=travel_request.id,
    )

    assert result is not None
    assert result.travel_request_id == travel_request.id
    assert result.status == "pending"
    assert result.thread_id


def test_create_workflow_execution_for_missing_request(db_session):
    result = create_workflow_execution_service(
        db=db_session,
        travel_request_id=99999,
    )

    assert result is None


def test_build_initial_workflow_state():
    travel_request = {
        "trip_duration_days": 5,
        "number_of_adults": 2,
        "destinations": [
            {
                "country": "Japan",
                "locations": ["Tokyo", "Kyoto"],
            }
        ],
    }

    state = build_initial_workflow_state(
        travel_request_id=1,
        travel_request=travel_request,
    )

    assert state["travel_request_id"] == 1
    assert state["workflow_status"] == "pending"
    assert state["travel_request"] == travel_request

    assert state["research_results"] == []
    assert state["itinerary"] is None
    assert state["budget_breakdown"] is None
    assert state["review_feedback"] is None

    assert state["completed_agents"] == []
    assert state["review_attempts"] == 0
    assert state["approval_status"] == "not_required"
    assert state["requires_user_input"] is False
    assert state["requires_user_approval"] is False


def test_serialize_travel_request():
    class MockDestination:
        country = "Japan"
        locations = ["Tokyo", "Kyoto"]

    class MockTravelRequest:
        start_date = date(2027, 3, 1)
        end_date = date(2027, 3, 5)
        trip_duration_days = 5
        number_of_adults = 2
        number_of_children = 1
        number_of_infants = 0
        interests = ["Culture", "Food"]
        travel_pace = "moderate"
        budget_preference = "moderate"
        total_budget = Decimal("5000.00")
        currency = "USD"
        accommodation_preferences = ["hotel"]
        dietary_preferences = ["vegetarian"]
        transportation_preferences = ["train"]
        accommodation_budget = "mid_range"
        travel_purpose = ["leisure"]
        date_flexibility = "fixed"
        departure_location = "Kolkata"
        return_location = "Kolkata"
        travel_companions = ["family"]
        accessibility_requirements = []
        additional_preferences = ["Near public transport"]
        destinations = [MockDestination()]

    result = serialize_travel_request(MockTravelRequest())

    assert result["start_date"] == "2027-03-01"
    assert result["end_date"] == "2027-03-05"
    assert result["total_budget"] == "5000.00"
    assert result["currency"] == "USD"

    assert result["destinations"] == [
        {
            "country": "Japan",
            "locations": ["Tokyo", "Kyoto"],
        }
    ]

    assert result["number_of_adults"] == 2
    assert result["travel_pace"] == "moderate"



def test_persist_workflow_status(db_session):
    from voyageai.database.models import (
        TravelRequestModel,
        WorkflowExecutionModel,
    )

    travel_request = TravelRequestModel(
        trip_duration_days=5,
        number_of_adults=2,
    )
    db_session.add(travel_request)
    db_session.commit()
    db_session.refresh(travel_request)

    execution = WorkflowExecutionModel(
        travel_request_id=travel_request.id,
        thread_id="test-workflow-thread",
        status="pending",
    )

    db_session.add(execution)
    db_session.commit()
    db_session.refresh(execution)

    result = persist_workflow_status(
        db=db_session,
        execution_id=execution.id,
        workflow_result={
            "workflow_status": "awaiting_user",
            "error_message": None,
        },
    )

    assert result is not None
    assert result.status == "awaiting_user"
    assert result.error_message is None


def test_execute_workflow_invokes_graph():
    workflow_manager = MagicMock()

    expected_result = {
        "workflow_status": "completed",
        "travel_request_id": 1,
    }

    workflow_manager.graph.invoke.return_value = expected_result

    initial_state = {
        "travel_request_id": 1,
        "workflow_status": "pending",
    }

    result = execute_workflow(
        db=MagicMock(),
        workflow_manager=workflow_manager,
        execution_id=1,
        initial_state=initial_state,
        thread_id="test-thread-123",
    )

    assert result == expected_result

    workflow_manager.graph.invoke.assert_called_once_with(
        initial_state,
        config={
            "configurable": {
                "thread_id": "test-thread-123",
            }
        },
    )


def test_resume_workflow(db_session):
    """Test resuming an interrupted workflow."""

    travel_request = TravelRequestModel(
        trip_duration_days=7,
        number_of_adults=2,
    )

    db_session.add(travel_request)
    db_session.commit()
    db_session.refresh(travel_request)

    execution = create_workflow_execution_service(
        db=db_session,
        travel_request_id=travel_request.id,
    )

    execution.status = "awaiting_user"
    db_session.commit()

    mock_workflow_manager = MagicMock()
    mock_workflow_manager.graph.invoke.return_value = {
        "workflow_status": "completed"
    }

    mock_task = MagicMock()
    mock_task.interrupts = [MagicMock()]

    mock_checkpoint = MagicMock()
    mock_checkpoint.tasks = [mock_task]

    mock_workflow_manager.graph.get_state.return_value = mock_checkpoint

    user_response = "I prefer a relaxed travel itinerary."

    result = resume_workflow(
        db=db_session,
        workflow_manager=mock_workflow_manager,
        execution_id=execution.id,
        thread_id=execution.thread_id,
        user_response=user_response,
    )

    assert result["workflow_status"] == "completed"

    mock_workflow_manager.graph.invoke.assert_called_once_with(
        Command(resume=user_response),
        config={
            "configurable": {
                "thread_id": execution.thread_id,
            }
        },
    )

    db_session.refresh(execution)
    assert execution.status == "completed"

def test_get_workflow_result():
    from types import SimpleNamespace

    from voyageai.services.workflow_service import get_workflow_result

    workflow_manager = MagicMock()

    checkpoint_state = {
        "workflow_status": "completed",
        "research_results": [{"destination": "Kyoto"}],
        "itinerary": {"days": []},
        "budget_breakdown": {"total": 1500},
        "review_feedback": {"review_status": "approved"},
        "clarification_questions": [],
        "approval_status": "approved",
        "error_message": None,
    }

    workflow_manager.graph.get_state.return_value = SimpleNamespace(
        values=checkpoint_state
    )

    result = get_workflow_result(
        workflow_manager=workflow_manager,
        thread_id="test-thread-123",
    )

    assert result == checkpoint_state

    workflow_manager.graph.get_state.assert_called_once_with(
        {
            "configurable": {
                "thread_id": "test-thread-123",
            }
        }
    )