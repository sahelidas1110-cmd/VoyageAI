from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from voyageai.graph.state import VoyageAIState

from voyageai.agents.budget import budget_node
from voyageai.agents.itinerary import itinerary_node
from voyageai.agents.research import research_node
from voyageai.agents.review import review_node
from voyageai.agents.supervisor import (
    route_to_next_agent,
    supervisor_node,
)

from voyageai.schemas.travel import TravelRequest
from voyageai.schemas.agent_outputs import ClarificationQuestion

def build_workflow():
    """Build the VoyageAI LangGraph workflow."""

    workflow = StateGraph(VoyageAIState)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("research", research_node)
    workflow.add_node("itinerary", itinerary_node)
    workflow.add_node("budget", budget_node)
    workflow.add_node("review", review_node)
    workflow.add_node("ask_user", ask_user_node)

    workflow.add_edge(START, "supervisor")

    workflow.add_conditional_edges(
        "supervisor",
        route_to_next_agent,
        {
            "research": "research",
            "itinerary": "itinerary",
            "budget": "budget",
            "review": "review",
            "ask_user": "ask_user",
            "finish": END,
        },
    )

    workflow.add_edge("research", "supervisor")
    workflow.add_edge("itinerary", "supervisor")
    workflow.add_edge("budget", "supervisor")
    workflow.add_edge("review", "supervisor")
    workflow.add_edge("ask_user", "supervisor")

    return workflow



def ask_user_node(state: VoyageAIState) -> dict:
    """Pause the workflow and incorporate the user's response."""

    requires_approval = state.get("requires_user_approval", False)

    interaction_type = (
        "approval" if requires_approval else "clarification"
    )

    user_input = interrupt(
        {
            "type": interaction_type,
            "message": (
                "Please review the travel plan and provide your approval."
                if requires_approval
                else "Additional information is required to continue."
            ),
            "clarification_questions": [
                question.model_dump(mode="json")
                if isinstance(question, ClarificationQuestion)
                else question
                for question in state.get("clarification_questions", [])
            ],
            "review_feedback": state.get("review_feedback"),
        }
    )

    updates = {
        "user_response": user_input,
        "workflow_status": "running",
        "requires_user_input": False,
        "requires_user_approval": False,
    }

    # Handle approval separately from travel requirement updates.
    if requires_approval:
        if not isinstance(user_input, dict) or not isinstance(
            user_input.get("approved"), bool
        ):
            raise ValueError(
                "User approval response must contain a Boolean 'approved' field."
            )

        updates["approval_status"] = (
            "approved" if user_input["approved"] else "rejected"
        )

        return updates

    # Clarification responses must be structured dictionaries.
    if not isinstance(user_input, dict):
        raise ValueError(
            "Clarification response must be a dictionary."
        )

    # Modification instructions are agent feedback, not travel fields.
    if "requested_changes" in user_input:
        requested_changes = user_input["requested_changes"]

        if not isinstance(requested_changes, str):
            raise ValueError(
                "Requested changes must be provided as text."
            )

        if not requested_changes.strip():
            raise ValueError(
                "Requested changes cannot be empty."
            )

        if len(user_input) > 1:
            raise ValueError(
                "Modification feedback cannot be combined "
                "with travel requirement updates."
            )

        clarification_context = [
            question.model_dump(mode="json")
            if isinstance(question, ClarificationQuestion)
            else question
            for question in state.get("clarification_questions", [])
        ]

        updates["approval_status"] = "not_required"

        updates["itinerary_instructions"] = {
            **(state.get("itinerary_instructions") or {}),
            "user_clarification": requested_changes,
            "clarification_context": clarification_context,
        }

        return updates

    # Only allow fields that can be updated through clarification.
    allowed_fields = {
        "start_date",
        "end_date",
        "departure_location",
        "return_location",
        "travel_pace",
        "budget_preference",
        "total_budget",
        "currency",
        "accommodation_preferences",
        "dietary_preferences",
        "transportation_preferences",
        "accommodation_budget",
        "additional_preferences",
        "interests",
        "travel_companions",
        "accessibility_requirements",
    }

    invalid_fields = set(user_input) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Unsupported clarification fields: {sorted(invalid_fields)}"
        )

    # Separate itinerary-specific instructions from travel requirements.
    itinerary_instructions = {}

    accommodation_preferences = user_input.get(
        "accommodation_preferences", []
    )

    if "no_overnight_stay" in accommodation_preferences:
        updates["user_response"] = user_input.copy()

        itinerary_instructions["accommodation_requirement"] = {
            "required": False,
            "clarification_context": [
                question.model_dump(mode="json")
                if isinstance(question, ClarificationQuestion)
                else question
                for question in state.get("clarification_questions", [])
            ],
        }

        user_input["accommodation_preferences"] = [
            preference
            for preference in accommodation_preferences
            if preference != "no_overnight_stay"
        ]

    # Merge only valid travel requirements.
    updated_request = {
        **(state.get("travel_request") or {}),
        **user_input,
    }

    # Validate the complete updated travel request.
    validated_request = TravelRequest.model_validate(
        updated_request
    )

    updates["travel_request"] = validated_request.model_dump(
        mode="json"
    )

    updates["itinerary_instructions"] = (
        itinerary_instructions
        if itinerary_instructions
        else state.get("itinerary_instructions")
    )

    return updates
