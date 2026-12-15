
from fastapi import APIRouter, Depends, HTTPException, status

from voyageai.api.dependencies import (
    DatabaseSession,
    get_workflow_manager,
)
from voyageai.api.schemas import (
    TravelRequestResponse,
    TravelRequestUpdate,
    WorkflowExecutionResponse,
    WorkflowResumeRequest,
)
from voyageai.graph.manager import WorkflowManager
from voyageai.schemas.travel import TravelRequest
from voyageai.services.travel_request_service import (
    create_travel_request_service,
    delete_travel_request_service,
    get_all_travel_requests_service,
    get_travel_request_service,
    update_travel_request_service,
)
from voyageai.services.workflow_service import (
    build_initial_workflow_state,
    create_workflow_execution_service,
    execute_workflow,
    serialize_travel_request,
    get_workflow_execution_service,
    resume_workflow,
    get_workflow_result,
    get_workflow_executions_service,
)


router = APIRouter()


@router.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Check whether the VoyageAI API is running."""

    return {
        "status": "healthy",
        "application": "VoyageAI",
    }

@router.post(
    "/travel-requests",
    response_model=TravelRequestResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Travel Requests"],
)
def create_travel_request(
    travel_request: TravelRequest,
    db: DatabaseSession,
) -> TravelRequestResponse:
    """Create and save a new travel request."""

    db_travel_request = create_travel_request_service(
        db=db,
        travel_request=travel_request,
    )

    return TravelRequestResponse.model_validate(db_travel_request)

@router.get(
    "/travel-requests/{request_id}",
    response_model=TravelRequestResponse,
    tags=["Travel Requests"],
)
def get_travel_request(
    request_id: int,
    db: DatabaseSession,
) -> TravelRequestResponse:
    """Retrieve a saved travel request by its ID."""

    db_travel_request = get_travel_request_service(
        db=db,
        request_id=request_id,
    )

    if db_travel_request is None:
        raise HTTPException(
            status_code=404,
            detail="Travel request not found.",
        )

    return TravelRequestResponse.model_validate(db_travel_request)

@router.get(
    "/travel-requests",
    response_model=list[TravelRequestResponse],
    tags=["Travel Requests"],
)
def get_all_travel_requests(
    db: DatabaseSession,
    skip: int = 0,
    limit: int = 100,
) -> list[TravelRequestResponse]:
    """Retrieve all travel requests with pagination."""

    db_travel_requests = get_all_travel_requests_service(
        db=db,
        skip=skip,
        limit=limit,
    )

    return [
        TravelRequestResponse.model_validate(request)
        for request in db_travel_requests
    ]

@router.put(
    "/travel-requests/{request_id}",
    response_model=TravelRequestResponse,
    tags=["Travel Requests"],
)
def update_travel_request(
    request_id: int,
    update_data: TravelRequestUpdate,
    db: DatabaseSession,
) -> TravelRequestResponse:
    """Update an existing travel request."""

    updated_request = update_travel_request_service(
        db=db,
        request_id=request_id,
        update_data=update_data.model_dump(exclude_unset=True),
    )

    if updated_request is None:
        raise HTTPException(
            status_code=404,
            detail="Travel request not found.",
        )

    return TravelRequestResponse.model_validate(updated_request)

@router.delete(
    "/travel-requests/{request_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Travel Requests"],
)
def delete_travel_request(
    request_id: int,
    db: DatabaseSession,
) -> None:
    """Delete a travel request."""

    deleted = delete_travel_request_service(
        db=db,
        request_id=request_id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Travel request not found.",
        )


@router.post(
    "/travel-requests/{request_id}/workflows",
    response_model=WorkflowExecutionResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Workflows"],
)
def start_workflow(
    request_id: int,
    db: DatabaseSession,
    workflow_manager: WorkflowManager = Depends(get_workflow_manager),
) -> WorkflowExecutionResponse:
    """Start a LangGraph workflow for a saved travel request."""

    travel_request = get_travel_request_service(
        db=db,
        request_id=request_id,
    )

    if travel_request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Travel request not found.",
        )

    execution = create_workflow_execution_service(
        db=db,
        travel_request_id=request_id,
    )

    if execution is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Travel request not found.",
        )

    serialized_request = serialize_travel_request(travel_request)

    initial_state = build_initial_workflow_state(
        travel_request_id=request_id,
        travel_request=serialized_request,
    )

    execute_workflow(
        db=db,
        workflow_manager=workflow_manager,
        execution_id=execution.id,
        initial_state=initial_state,
        thread_id=execution.thread_id,
    )

    db.refresh(execution)

    return WorkflowExecutionResponse.model_validate(execution)

@router.get(
    "/travel-requests/{request_id}/workflows",
    response_model=list[WorkflowExecutionResponse],
    tags=["Workflows"],
)
def get_workflow_executions(
    request_id: int,
    db: DatabaseSession,
) -> list[WorkflowExecutionResponse]:
    """Retrieve all workflow executions for a travel request."""

    travel_request = get_travel_request_service(
        db=db,
        request_id=request_id,
    )

    if travel_request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Travel request not found.",
        )

    executions = get_workflow_executions_service(
        db=db,
        travel_request_id=request_id,
    )

    return [
        WorkflowExecutionResponse.model_validate(execution)
        for execution in executions
    ]

@router.get(
    "/travel-requests/{request_id}/workflows/{execution_id}",
    response_model=WorkflowExecutionResponse,
    tags=["Workflows"],
)
def get_workflow_execution(
    request_id: int,
    execution_id: int,
    db: DatabaseSession,
) -> WorkflowExecutionResponse:
    """Retrieve the status of a workflow execution."""

    execution = get_workflow_execution_service(
        db=db,
        execution_id=execution_id,
    )

    if execution is None or execution.travel_request_id != request_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow execution not found.",
        )

    return WorkflowExecutionResponse.model_validate(execution)

@router.post(
    "/travel-requests/{request_id}/workflows/{execution_id}/resume",
    response_model=WorkflowExecutionResponse,
    tags=["Workflows"],
)
def resume_workflow_endpoint(
    request_id: int,
    execution_id: int,
    payload: WorkflowResumeRequest,
    db: DatabaseSession,
    workflow_manager: WorkflowManager = Depends(get_workflow_manager),
) -> WorkflowExecutionResponse:
    """Resume an interrupted travel-planning workflow."""

    execution = get_workflow_execution_service(
        db=db,
        execution_id=execution_id,
    )

    if execution is None or execution.travel_request_id != request_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow execution not found.",
        )

    try:
        resume_workflow(
            db=db,
            workflow_manager=workflow_manager,
            execution_id=execution_id,
            thread_id=execution.thread_id,
            user_response=payload.user_response,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    db.refresh(execution)

    return WorkflowExecutionResponse.model_validate(execution)

@router.get(
    "/travel-requests/{request_id}/workflows/{execution_id}/result",
    tags=["Workflows"],
)
def get_workflow_result_endpoint(
    request_id: int,
    execution_id: int,
    db: DatabaseSession,
    workflow_manager: WorkflowManager = Depends(get_workflow_manager),
) -> dict:
    """Retrieve generated results from a workflow checkpoint."""

    execution = get_workflow_execution_service(
        db=db,
        execution_id=execution_id,
    )

    if execution is None or execution.travel_request_id != request_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow execution not found.",
        )

    return get_workflow_result(
        workflow_manager=workflow_manager,
        thread_id=execution.thread_id,
    )