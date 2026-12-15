from uuid import uuid4

from sqlalchemy.orm import Session

from voyageai.database.models import WorkflowExecutionModel

from voyageai.graph.state import VoyageAIState
from voyageai.graph.manager import WorkflowManager

from voyageai.database.repository import (
    create_workflow_execution,
    get_travel_request_by_id,
    update_workflow_execution,
    get_workflow_execution_by_id,
    get_workflow_executions_by_request_id,
    )

from langgraph.types import Command

from voyageai.schemas.agent_outputs import ClarificationQuestion


    

def create_workflow_execution_service(
    db: Session,
    travel_request_id: int,
) -> WorkflowExecutionModel | None:
    """Create a workflow execution for an existing travel request."""

    travel_request = get_travel_request_by_id(
        db=db,
        request_id=travel_request_id,
    )

    if travel_request is None:
        return None

    workflow_execution = WorkflowExecutionModel(
        travel_request_id=travel_request_id,
        thread_id=str(uuid4()),
        status="pending",
    )

    return create_workflow_execution(
        db=db,
        workflow_execution=workflow_execution,
    )


def serialize_travel_request(travel_request) -> dict:
    """Convert a SQLAlchemy travel request into an agent-ready dictionary."""

    return {
        "start_date": (
            travel_request.start_date.isoformat()
            if travel_request.start_date
            else None
        ),
        "end_date": (
            travel_request.end_date.isoformat()
            if travel_request.end_date
            else None
        ),
        "trip_duration_days": travel_request.trip_duration_days,
        "number_of_adults": travel_request.number_of_adults,
        "number_of_children": travel_request.number_of_children,
        "number_of_infants": travel_request.number_of_infants,
        "interests": travel_request.interests,
        "travel_pace": travel_request.travel_pace,
        "budget_preference": travel_request.budget_preference,
        "total_budget": (
            str(travel_request.total_budget)
            if travel_request.total_budget is not None
            else None
        ),
        "currency": travel_request.currency,
        "accommodation_preferences": travel_request.accommodation_preferences,
        "dietary_preferences": travel_request.dietary_preferences,
        "transportation_preferences": travel_request.transportation_preferences,
        "accommodation_budget": travel_request.accommodation_budget,
        "travel_purpose": travel_request.travel_purpose,
        "date_flexibility": travel_request.date_flexibility,
        "departure_location": travel_request.departure_location,
        "return_location": travel_request.return_location,
        "travel_companions": travel_request.travel_companions,
        "accessibility_requirements": travel_request.accessibility_requirements,
        "additional_preferences": travel_request.additional_preferences,
        "destinations": [
            {
                "country": destination.country,
                "locations": destination.locations,
            }
            for destination in travel_request.destinations
        ],
    }





def build_initial_workflow_state(
    travel_request_id: int,
    travel_request: dict,
) -> VoyageAIState:
    """Build the initial shared state for a new VoyageAI workflow."""

    return {
        "travel_request_id": travel_request_id,
        "workflow_status": "pending",
        "travel_request": travel_request,
        "research_results": [],
        "itinerary": None,
        "budget_breakdown": None,
        "review_feedback": None,
        "delegation_plan": [],
        "current_task": None,
        "next_agent": None,
        "completed_agents": [],
        "review_attempts": 0,
        "revision_target": None,
        "requires_user_input": False,
        "requires_user_approval": False,
        "approval_status": "not_required",
        "clarification_questions": [],
        "user_response": None,
        "error_message": None,
        "execution_log": [],
    }



def execute_workflow(
    db: Session,
    workflow_manager: WorkflowManager,
    execution_id: int,
    initial_state: VoyageAIState,
    thread_id: str,
) -> dict:
    """Execute the workflow and persist its resulting status."""

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    try:
        workflow_result = workflow_manager.graph.invoke(
            initial_state,
            config=config,
        )

    except Exception as exc:
        update_workflow_execution(
            db=db,
            execution_id=execution_id,
            status="failed",
            error_message=str(exc),
        )
        raise

    persist_workflow_status(
        db=db,
        execution_id=execution_id,
        workflow_result=workflow_result,
    )

    return workflow_result



def persist_workflow_status(
    db: Session,
    execution_id: int,
    workflow_result: dict,
) -> WorkflowExecutionModel | None:
    """Persist the status returned by the LangGraph workflow."""

    workflow_status = workflow_result.get("workflow_status", "failed")

    if workflow_status not in {"completed", "awaiting_user", "failed"}:
        workflow_status = "failed"

    error_message = workflow_result.get("error_message")

    return update_workflow_execution(
        db=db,
        execution_id=execution_id,
        status=workflow_status,
        error_message=error_message,
    )

def get_workflow_execution_service(
    db: Session,
    execution_id: int,
) -> WorkflowExecutionModel | None:
    """Retrieve a workflow execution by its ID."""

    return get_workflow_execution_by_id(
        db=db,
        execution_id=execution_id,
    )

def resume_workflow(
    db: Session,
    workflow_manager: WorkflowManager,
    execution_id: int,
    thread_id: str,
    user_response: str | dict,
) -> dict:
    """Resume an interrupted workflow using its existing checkpoint."""

    execution = get_workflow_execution_by_id(
        db=db,
        execution_id=execution_id,
    )

    if execution is None:
        raise ValueError("Workflow execution not found.")

    if execution.thread_id != thread_id:
        raise ValueError("Workflow thread ID mismatch.")

    print("DATABASE WORKFLOW STATUS:", execution.status)

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    checkpoint = workflow_manager.graph.get_state(config)

    print(
        "LANGGRAPH WORKFLOW STATUS:",
        checkpoint.values.get("workflow_status"),
    )

    print("ACTIVE INTERRUPTS:", checkpoint.tasks)

    if execution.status != "awaiting_user":
        raise ValueError(
            "Workflow is not waiting for user input or approval."
        )

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    checkpoint = workflow_manager.graph.get_state(config)

    is_interrupted = any(
        task.interrupts
        for task in checkpoint.tasks
    )

    if not is_interrupted:
        raise ValueError(
            "No active interruption found for this workflow."
        )

    try:
        result = workflow_manager.graph.invoke(
            Command(resume=user_response),
            config=config,
        )
    except Exception as exc:
        update_workflow_execution(
            db=db,
            execution_id=execution_id,
            status="failed",
            error_message=str(exc),
        )
        raise

    persist_workflow_status(
        db=db,
        execution_id=execution_id,
        workflow_result=result,
    )

    return result


def get_workflow_result(
    workflow_manager: WorkflowManager,
    thread_id: str,
) -> dict:
    """Retrieve selected agent outputs from a workflow checkpoint."""

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    checkpoint = workflow_manager.graph.get_state(config)
    state = checkpoint.values

    clarification_questions = state.get(
        "clarification_questions", []
    )

    return {
        "workflow_status": state.get("workflow_status"),
        "research_results": state.get("research_results", []),
        "itinerary": state.get("itinerary"),
        "budget_breakdown": state.get("budget_breakdown"),
        "review_feedback": state.get("review_feedback"),
        "clarification_questions": [
            question.model_dump(mode="json")
            if isinstance(question, ClarificationQuestion)
            else question
            for question in clarification_questions
        ],
        "approval_status": state.get(
            "approval_status", "not_required"
        ),
        "error_message": state.get("error_message"),
    }


def get_workflow_executions_service(
    db: Session,
    travel_request_id: int,
) -> list[WorkflowExecutionModel]:
    """Retrieve all workflow executions for a travel request."""

    return get_workflow_executions_by_request_id(
        db=db,
        travel_request_id=travel_request_id,
    )