
from typing import Literal, Required, TypedDict

from voyageai.schemas.agent_outputs import ClarificationQuestion

MAX_REVIEW_ATTEMPTS = 2

AgentName = Literal[
    "research",
    "itinerary",
    "budget",
    "review",
    "finish",
    "ask_user",
]


class VoyageAIState(TypedDict, total=False):
    """Shared state for the VoyageAI agent workflow."""

    # Workflow identification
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
    itinerary: dict | None
    itinerary_instructions: dict | None
    flight_selection: dict | None
    budget_breakdown: dict | None
    review_feedback: dict | None
    

    # Dynamic delegation
    delegation_plan: list[dict]
    current_task: str | None
    next_agent: AgentName | None
    completed_agents: list[str]

    # Review and revision management
    review_attempts: int
    revision_target: str | None

    # Human-in-the-loop management
    requires_user_input: bool
    requires_user_approval: bool
    approval_status: Literal[
        "not_required",
        "pending",
        "approved",
        "rejected",
    ]
    clarification_questions: list[ClarificationQuestion]
    user_response: str | dict | None

    # Error handling and observability
    error_message: str | None
    execution_log: list[dict]
