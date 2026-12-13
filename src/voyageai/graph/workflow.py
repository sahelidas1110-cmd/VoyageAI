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
    """Pause the workflow and wait for user input or approval."""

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
            "clarification_questions": state.get(
                "clarification_questions", []
            ),
            "review_feedback": state.get("review_feedback"),
        }
    )

    updates = {
        "user_response": user_input,
        "workflow_status": "running",
        "requires_user_input": False,
        "requires_user_approval": False,
    }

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

    elif state.get("approval_status") == "rejected":
        updates["approval_status"] = "not_required"

    return updates
