
import httpx

API_BASE_URL = "http://localhost:8000/api/v1"


def create_travel_request(payload: dict) -> dict:
    """Submit a new travel request to the VoyageAI API."""

    response = httpx.post(
        f"{API_BASE_URL}/travel-requests",
        json=payload,
        timeout=30.0,
    )

    response.raise_for_status()

    return response.json()


def get_travel_requests() -> list[dict]:
    """Retrieve all saved travel requests from the VoyageAI API."""

    response = httpx.get(
        f"{API_BASE_URL}/travel-requests",
        timeout=30.0,
    )

    response.raise_for_status()

    return response.json()


def start_workflow(request_id: int) -> dict:
    """Start the AI travel planning workflow for a saved request."""

    response = httpx.post(
        f"{API_BASE_URL}/travel-requests/{request_id}/workflows",
        timeout=300.0,
    )

    response.raise_for_status()

    return response.json()


def resume_workflow(
    request_id: int,
    execution_id: int,
    user_response: dict,
) -> dict:
    """Resume an interrupted travel planning workflow."""

    response = httpx.post(
        f"{API_BASE_URL}/travel-requests/{request_id}/workflows/{execution_id}/resume",
        json={"user_response": user_response},
        timeout=300.0,
    )

    response.raise_for_status()

    return response.json()


def get_workflow_result(
    request_id: int,
    execution_id: int,
) -> dict:
    """Retrieve the latest results of a travel planning workflow."""

    response = httpx.get(
        f"{API_BASE_URL}/travel-requests/{request_id}/workflows/{execution_id}/result",
        timeout=30.0,
    )

    response.raise_for_status()

    return response.json()

def get_workflow_executions(request_id: int) -> list[dict]:
    """Retrieve all workflow executions for a travel request."""
    response = httpx.get(
        f"{API_BASE_URL}/travel-requests/{request_id}/workflows",
        timeout=30.0,
    )
    response.raise_for_status()
    return response.json()