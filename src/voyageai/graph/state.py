from typing import Literal, Required, TypedDict

MAX_REVIEW_ATTEMPTS = 2

class VoyageAIState(TypedDict, total=False):
    """Shared state for the VoyageAI agent workflow."""

    # Mandatory workflow identifiers
    travel_request_id: Required[int]
    workflow_status: Required[
        Literal[
            "pending",
            "running",
            "awaiting_user",
            "completed",
            "failed",
        ]
    ]

    # Original travel requirements
    travel_request: dict | None

    # Agent outputs
    research_results: list[dict]
    itinerary: list[dict]
    budget_breakdown: dict | None
    review_feedback: dict | None

    # Workflow control
    review_attempts: int
    current_task: str | None
    next_agent: str | None
    completed_agents: list[str]
    clarification_questions: list[str]
    requires_user_approval: bool
    error_message: str | None
    execution_log: list[dict]