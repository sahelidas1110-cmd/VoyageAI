from voyageai.agents.supervisor import get_supervisor_chain
from voyageai.agents.supervisor import route_to_next_agent


def test_supervisor_makes_research_decision():
    """Test whether the Supervisor returns a structured decision."""

    chain = get_supervisor_chain()

    workflow_state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 7,
            "number_of_adults": 2,
            "interests": ["culture", "food", "nature"],
        },
        "research_results": [],
        "itinerary": [],
        "budget_breakdown": None,
        "review_feedback": None,
        "review_attempts": 0,
        "completed_agents": [],
    }

    decision = chain.invoke(
        {"workflow_state": str(workflow_state)}
    )

    print("\nSupervisor decision:")
    print(decision.model_dump())

    assert decision.next_agent in {
        "research",
        "itinerary",
        "budget",
        "review",
        "finish",
        "ask_user",
    }

    assert decision.reasoning
    assert decision.task_description

from voyageai.agents.supervisor import supervisor_node


def test_supervisor_node_updates_workflow_state():
    """Test whether the Supervisor node updates the workflow state."""

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 7,
            "number_of_adults": 2,
            "interests": ["culture", "food", "nature"],
        },
        "research_results": [],
        "itinerary": [],
        "budget_breakdown": None,
        "review_feedback": None,
        "review_attempts": 0,
        "completed_agents": [],
        "requires_user_approval": False,
        "execution_log": [
            {
                "agent": "research",
                "decision": "completed",
                "reasoning": "Destination research was completed.",
                "task": "Research Japan.",
            }
        ],
    }

    updates = supervisor_node(state)

    assert updates["next_agent"] in {
        "research",
        "itinerary",
        "budget",
        "review",
        "finish",
        "ask_user",
    }

    assert updates["current_task"]
    assert isinstance(updates["execution_log"], list)
    assert len(updates["execution_log"]) == 2
    assert updates["execution_log"][0]["agent"] == "research"
    assert updates["execution_log"][1]["agent"] == "supervisor"

    print("\nSupervisor node updates:")
    print(updates)

def test_route_to_next_agent_returns_valid_route():
    """Test whether the routing function returns the selected agent."""

    state = {"next_agent": "research"}

    route = route_to_next_agent(state)

    assert route == "research"


def test_route_to_next_agent_rejects_invalid_route():
    """Test whether invalid routing decisions are rejected."""

    state = {"next_agent": "unknown_agent"}

    try:
        route_to_next_agent(state)
    except ValueError as exc:
        assert "Invalid Supervisor routing decision" in str(exc)
    else:
        raise AssertionError("Expected ValueError was not raised.")