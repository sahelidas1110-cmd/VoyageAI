
from unittest.mock import MagicMock

from voyageai.agents.research import research_node
from voyageai.agents.itinerary import itinerary_node
from voyageai.agents.budget import budget_node
from voyageai.agents.review import review_node

from voyageai.graph.workflow import build_workflow
from voyageai.schemas.agent_outputs import SupervisorDecision

def test_research_node_updates_shared_workflow_state(monkeypatch):
    """Research findings should be stored in the shared workflow state."""

    research_result = MagicMock()
    research_result.model_dump.return_value = {
        "destination": "Japan",
        "overview": "A destination with rich culture and history.",
        "attractions": ["Mount Fuji", "Kyoto"],
        "accommodation_options": ["Hotels"],
        "transportation_options": ["Train"],
        "estimated_daily_cost": "10000",
        "sources": ["https://example.com"],
    }
    research_result.destination = "Japan"

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": research_result
    }

    monkeypatch.setattr(
        "voyageai.agents.research.create_research_agent",
        lambda: mock_agent,
    )

    state = {
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 7,
        },
        "research_results": [],
        "completed_agents": [],
        "execution_log": [],
        "current_task": "Research Japan.",
    }

    result = research_node(state)

    assert len(result["research_results"]) == 1
    assert result["research_results"][0]["destination"] == "Japan"
    assert "research" in result["completed_agents"]
    assert result["execution_log"][-1]["agent"] == "research"

    mock_agent.invoke.assert_called_once()


def test_itinerary_node_consumes_research_and_updates_state(monkeypatch):
    """Itinerary Agent should consume research findings and store its result."""

    itinerary_result = MagicMock()
    itinerary_result.model_dump.return_value = {
        "destination": "Japan",
        "total_days": 2,
        "daily_plans": [
            {
                "day_number": 1,
                "location": "Tokyo",
                "activities": ["Visit Senso-ji Temple"],
                "accommodation": "Hotel",
                "transportation": "Train",
                "estimated_daily_cost": "10000",
            },
            {
                "day_number": 2,
                "location": "Kyoto",
                "activities": ["Visit Kiyomizu-dera"],
                "accommodation": "Hotel",
                "transportation": "Shinkansen",
                "estimated_daily_cost": "12000",
            },
        ],
    }
    itinerary_result.destination = "Japan"
    itinerary_result.total_days = 2

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": itinerary_result
    }

    monkeypatch.setattr(
        "voyageai.agents.itinerary.create_itinerary_agent",
        lambda: mock_agent,
    )

    state = {
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 2,
        },
        "research_results": [
            {
                "destination": "Japan",
                "overview": "A destination with rich culture.",
                "attractions": ["Tokyo", "Kyoto"],
                "accommodation_options": ["Hotels"],
                "transportation_options": ["Train"],
                "estimated_daily_cost": "10000",
                "sources": ["https://example.com"],
            }
        ],
        "completed_agents": ["research"],
        "execution_log": [],
        "current_task": "Create a two-day Japan itinerary.",
    }

    result = itinerary_node(state)

    assert result["itinerary"]["destination"] == "Japan"
    assert result["itinerary"]["total_days"] == 2
    assert len(result["itinerary"]["daily_plans"]) == 2
    assert "itinerary" in result["completed_agents"]
    assert result["execution_log"][-1]["agent"] == "itinerary"

    invoked_input = mock_agent.invoke.call_args.args[0]
    invoked_messages = invoked_input["messages"]
    assert "Research findings:" in invoked_messages[0]["content"]
    assert "Japan" in invoked_messages[0]["content"]


def test_budget_node_consumes_inputs_and_updates_state(monkeypatch):
    """Budget Agent should consume research and itinerary data."""

    budget_result = MagicMock()
    budget_result.model_dump.return_value = {
        "currency": "INR",
        "accommodation_cost": "10000",
        "transportation_cost": "5000",
        "food_cost": "4000",
        "activities_cost": "3000",
        "miscellaneous_cost": "1000",
        "total_estimated_cost": "23000",
        "budget_limit": "30000",
        "remaining_budget": "7000",
        "exceeded_budget": False,
        "excess_amount": "0",
    }
    budget_result.total_estimated_cost = "23000"
    budget_result.currency = "INR"

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": budget_result
    }

    monkeypatch.setattr(
        "voyageai.agents.budget.create_budget_agent",
        lambda: mock_agent,
    )

    state = {
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 2,
            "total_budget": "30000",
            "currency": "INR",
        },
        "research_results": [
            {"destination": "Japan", "attractions": ["Tokyo", "Kyoto"]}
        ],
        "itinerary": {
            "destination": "Japan",
            "total_days": 2,
            "daily_plans": [],
        },
        "completed_agents": ["research", "itinerary"],
        "execution_log": [],
        "current_task": "Estimate the Japan travel budget.",
    }

    result = budget_node(state)

    assert result["budget_breakdown"]["currency"] == "INR"
    assert result["budget_breakdown"]["total_estimated_cost"] == "23000"
    assert result["budget_breakdown"]["budget_limit"] == "30000"
    assert "budget" in result["completed_agents"]
    assert result["execution_log"][-1]["agent"] == "budget"

    invoked_input = mock_agent.invoke.call_args.args[0]
    message_content = invoked_input["messages"][0]["content"]

    assert "Research findings:" in message_content
    assert "Proposed itinerary:" in message_content
    assert "Japan" in message_content


def test_review_node_evaluates_all_outputs_and_updates_state(monkeypatch):
    """Review Agent should evaluate research, itinerary and budget outputs."""

    review_result = MagicMock()
    review_result.model_dump.return_value = {
        "is_approved": True,
        "review_status": "approved",
        "overall_feedback": "The travel plan meets the requirements.",
        "issues": [],
        "recommendations": [],
        "budget_within_limit": True,
        "itinerary_feasible": True,
    }
    review_result.review_status = "approved"
    review_result.is_approved = True

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": review_result
    }

    monkeypatch.setattr(
        "voyageai.agents.review.create_review_agent",
        lambda: mock_agent,
    )

    state = {
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 2,
            "total_budget": "30000",
            "currency": "INR",
        },
        "research_results": [
            {"destination": "Japan", "attractions": ["Tokyo", "Kyoto"]}
        ],
        "itinerary": {
            "destination": "Japan",
            "total_days": 2,
            "daily_plans": [],
        },
        "budget_breakdown": {
            "currency": "INR",
            "total_estimated_cost": "23000",
            "budget_limit": "30000",
        },
        "completed_agents": ["research", "itinerary", "budget"],
        "execution_log": [],
    }

    result = review_node(state)

    assert result["review_feedback"]["review_status"] == "approved"
    assert result["review_feedback"]["is_approved"] is True
    assert "review" in result["completed_agents"]
    assert result["execution_log"][-1]["agent"] == "review"

    invoked_input = mock_agent.invoke.call_args.args[0]
    message_content = invoked_input["messages"][0]["content"]

    assert "Research findings:" in message_content
    assert "Proposed itinerary:" in message_content
    assert "Budget breakdown:" in message_content
    assert "Japan" in message_content


def test_full_workflow_routes_through_all_agents(monkeypatch):
    """The compiled graph should route through all agents and finish after approval."""

    from voyageai.agents import supervisor as supervisor_module
    from voyageai.graph import workflow as workflow_module

    decisions = [
        SupervisorDecision(
            next_agent="research",
            reasoning="Research the destination first.",
            task_description="Research Japan.",
        ),
        SupervisorDecision(
            next_agent="itinerary",
            reasoning="Research is complete.",
            task_description="Create the itinerary.",
        ),
        SupervisorDecision(
            next_agent="budget",
            reasoning="The itinerary is ready.",
            task_description="Calculate the budget.",
        ),
        SupervisorDecision(
            next_agent="review",
            reasoning="The budget is ready.",
            task_description="Review the complete plan.",
        ),
        SupervisorDecision(
            next_agent="finish",
            reasoning="The review approved the plan.",
            task_description="Complete the workflow.",
        ),
    ]

    class MockSupervisorChain:
        def invoke(self, input_data):
            return decisions.pop(0)

    monkeypatch.setattr(
        supervisor_module,
        "get_supervisor_chain",
        lambda: MockSupervisorChain(),
    )

    def mock_research_node(state):
        return {
            "research_results": [{"destination": "Japan"}],
            "completed_agents": state.get("completed_agents", []) + ["research"],
            "execution_log": state.get("execution_log", []) + [
                {"agent": "research"}
            ],
        }

    def mock_itinerary_node(state):
        return {
            "itinerary": {"destination": "Japan", "total_days": 2},
            "completed_agents": state.get("completed_agents", []) + ["itinerary"],
            "execution_log": state.get("execution_log", []) + [
                {"agent": "itinerary"}
            ],
        }

    def mock_budget_node(state):
        return {
            "budget_breakdown": {
                "currency": "INR",
                "total_estimated_cost": "23000",
            },
            "completed_agents": state.get("completed_agents", []) + ["budget"],
            "execution_log": state.get("execution_log", []) + [
                {"agent": "budget"}
            ],
        }

    def mock_review_node(state):
        return {
            "review_feedback": {
                "is_approved": True,
                "review_status": "approved",
            },
            "completed_agents": state.get("completed_agents", []) + ["review"],
            "execution_log": state.get("execution_log", []) + [
                {"agent": "review"}
            ],
        }

    monkeypatch.setattr(workflow_module, "research_node", mock_research_node)
    monkeypatch.setattr(workflow_module, "itinerary_node", mock_itinerary_node)
    monkeypatch.setattr(workflow_module, "budget_node", mock_budget_node)
    monkeypatch.setattr(workflow_module, "review_node", mock_review_node)

    graph = build_workflow().compile()

    initial_state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 2,
            "total_budget": "30000",
            "currency": "INR",
        },
        "research_results": [],
        "completed_agents": [],
        "execution_log": [],
        "review_attempts": 0,
        "approval_status": "not_required",
    }

    result = graph.invoke(initial_state)

    assert result["workflow_status"] == "completed"
    assert result["review_feedback"]["review_status"] == "approved"
    assert result["completed_agents"] == [
        "research",
        "itinerary",
        "budget",
        "review",
    ]
    assert [entry["agent"] for entry in result["execution_log"]] == [
        "supervisor",
        "research",
        "supervisor",
        "itinerary",
        "supervisor",
        "budget",
        "supervisor",
        "review",
        "supervisor",
    ]
    assert decisions == []
