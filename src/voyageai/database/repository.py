from collections.abc import Mapping

from sqlalchemy.orm import Session

from voyageai.database.models import (
    TravelRequestModel,
    WorkflowExecutionModel,
)

from sqlalchemy import desc

UPDATABLE_TRAVEL_REQUEST_FIELDS = frozenset(
    {
        "start_date",
        "end_date",
        "trip_duration_days",
        "number_of_adults",
        "number_of_children",
        "number_of_infants",
        "total_budget",
        "currency",
        "interests",
        "travel_pace",
        "budget_preference",
        "accommodation_preferences",
        "dietary_preferences",
        "transportation_preferences",
        "accommodation_budget",
        "travel_purpose",
        "date_flexibility",
        "departure_location",
        "return_location",
        "travel_companions",
        "accessibility_requirements",
        "additional_preferences",
    }
)


def create_travel_request(
    db: Session,
    travel_request: TravelRequestModel,
) -> TravelRequestModel:
    """Create and persist a travel request."""

    db.add(travel_request)
    db.commit()
    db.refresh(travel_request)

    return travel_request


def get_travel_request_by_id(
    db: Session,
    request_id: int,
) -> TravelRequestModel | None:
    """Retrieve a travel request by its database ID."""

    return db.get(TravelRequestModel, request_id)


def get_all_travel_requests(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[TravelRequestModel]:
    """Retrieve travel requests with pagination."""

    return (
        db.query(TravelRequestModel)
        .order_by(TravelRequestModel.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def delete_travel_request(
    db: Session,
    request_id: int,
) -> bool:
    """Delete a travel request by its database ID."""

    travel_request = db.get(TravelRequestModel, request_id)

    if travel_request is None:
        return False

    db.delete(travel_request)
    db.commit()

    return True


def update_travel_request(
    db: Session,
    request_id: int,
    update_data: Mapping[str, object],
) -> TravelRequestModel | None:
    """Update an existing travel request."""

    travel_request = db.get(TravelRequestModel, request_id)

    if travel_request is None:
        return None

    invalid_fields = set(update_data) - UPDATABLE_TRAVEL_REQUEST_FIELDS

    if invalid_fields:
        raise ValueError(
            f"Fields cannot be updated: {', '.join(sorted(invalid_fields))}"
        )

    for field, value in update_data.items():
        setattr(travel_request, field, value)

    db.commit()
    db.refresh(travel_request)

    return travel_request

def create_workflow_execution(
    db: Session,
    workflow_execution: WorkflowExecutionModel,
) -> WorkflowExecutionModel:
    """Create and persist a workflow execution."""

    db.add(workflow_execution)
    db.commit()
    db.refresh(workflow_execution)

    return workflow_execution


def get_workflow_execution_by_id(
    db: Session,
    execution_id: int,
) -> WorkflowExecutionModel | None:
    """Retrieve a workflow execution by its ID."""

    return db.get(WorkflowExecutionModel, execution_id)


def update_workflow_execution(
    db: Session,
    execution_id: int,
    status: str,
    error_message: str | None = None,
) -> WorkflowExecutionModel | None:
    """Update the status of a workflow execution."""

    workflow_execution = db.get(
        WorkflowExecutionModel,
        execution_id,
    )

    if workflow_execution is None:
        return None

    workflow_execution.status = status
    workflow_execution.error_message = error_message

    db.commit()
    db.refresh(workflow_execution)

    return workflow_execution

def get_workflow_executions_by_request_id(
    db: Session,
    travel_request_id: int,
) -> list[WorkflowExecutionModel]:
    """Retrieve all workflow executions for a travel request."""

    return (
        db.query(WorkflowExecutionModel)
        .filter(
            WorkflowExecutionModel.travel_request_id == travel_request_id
        )
        .order_by(desc(WorkflowExecutionModel.created_at))
        .all()
    )