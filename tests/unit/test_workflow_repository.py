import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from voyageai.database.connection import Base
from voyageai.database.models import (
    TravelRequestModel,
    WorkflowExecutionModel,
)
from voyageai.database.repository import (
    create_workflow_execution,
    get_workflow_execution_by_id,
    update_workflow_execution,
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


def test_create_workflow_execution(db_session):
    travel_request = TravelRequestModel(
        trip_duration_days=7,
        number_of_adults=2,
    )
    db_session.add(travel_request)
    db_session.commit()

    execution = WorkflowExecutionModel(
        travel_request_id=travel_request.id,
        thread_id="test-thread-001",
        status="pending",
    )

    result = create_workflow_execution(db_session, execution)

    assert result.id is not None
    assert result.thread_id == "test-thread-001"
    assert result.status == "pending"


def test_get_workflow_execution_by_id(db_session):
    travel_request = TravelRequestModel(
        trip_duration_days=7,
        number_of_adults=2,
    )
    db_session.add(travel_request)
    db_session.commit()

    execution = WorkflowExecutionModel(
        travel_request_id=travel_request.id,
        thread_id="test-thread-002",
        status="pending",
    )
    db_session.add(execution)
    db_session.commit()

    result = get_workflow_execution_by_id(
        db_session,
        execution.id,
    )

    assert result is not None
    assert result.thread_id == "test-thread-002"


def test_update_workflow_execution(db_session):
    travel_request = TravelRequestModel(
        trip_duration_days=7,
        number_of_adults=2,
    )
    db_session.add(travel_request)
    db_session.commit()

    execution = WorkflowExecutionModel(
        travel_request_id=travel_request.id,
        thread_id="test-thread-003",
        status="pending",
    )
    db_session.add(execution)
    db_session.commit()

    result = update_workflow_execution(
        db_session,
        execution.id,
        status="running",
    )

    assert result is not None
    assert result.status == "running"
    assert result.error_message is None