
from unittest.mock import MagicMock

from voyageai.agents.research import research_node
from voyageai.agents.itinerary import itinerary_node
from voyageai.agents.budget import budget_node
from voyageai.agents.review import review_node

from voyageai.graph.workflow import build_workflow
from voyageai.schemas.agent_outputs import SupervisorDecision
from voyageai.schemas.agent_outputs import ClarificationQuestion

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



def test_budget_node_consumes_inputs_and_updates_state():
    """Budget node should aggregate itinerary expenses into budget totals."""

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
            "daily_plans": [
                {
                    "day_number": 1,
                    "accommodation_cost": "5000",
                    "transportation_cost": "2500",
                    "food_cost": "2000",
                    "activities_cost": "1500",
                    "miscellaneous_cost": "500",
                },
                {
                    "day_number": 2,
                    "accommodation_cost": "5000",
                    "transportation_cost": "2500",
                    "food_cost": "2000",
                    "activities_cost": "1500",
                    "miscellaneous_cost": "500",
                },
            ],
        },
        "completed_agents": ["research", "itinerary"],
        "execution_log": [],
        "current_task": "Estimate the Japan travel budget.",
    }

    result = budget_node(state)

    budget = result["budget_breakdown"]

    assert budget["currency"] == "INR"
    assert budget["accommodation_cost"] == "10000"
    assert budget["transportation_cost"] == "5000"
    assert budget["food_cost"] == "4000"
    assert budget["activities_cost"] == "3000"
    assert budget["miscellaneous_cost"] == "1000"
    assert budget["total_estimated_cost"] == "23000"
    assert budget["budget_limit"] == "30000"
    assert budget["remaining_budget"] == "7000"
    assert budget["exceeded_budget"] is False

    assert result["completed_agents"] == [
        "research",
        "itinerary",
        "budget",
    ]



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



def test_full_workflow_revises_itinerary_after_review_feedback(monkeypatch):
    """The workflow should revise an itinerary and review it again."""

    from voyageai.agents import supervisor as supervisor_module
    from voyageai.graph import workflow as workflow_module

    decisions = [
        SupervisorDecision(
            next_agent="research",
            reasoning="Research the destination.",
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
            task_description="Review the plan.",
        ),
        # First review requests an itinerary revision.
        SupervisorDecision(
            next_agent="itinerary",
            reasoning="The itinerary is too intensive.",
            task_description="Reduce the daily activities.",
            revision_target="itinerary",
        ),
        # After revision, send the plan for review again.
        SupervisorDecision(
            next_agent="review",
            reasoning="The itinerary has been revised.",
            task_description="Review the revised plan.",
        ),
        SupervisorDecision(
            next_agent="finish",
            reasoning="The revised plan is approved.",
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
            "completed_agents": state.get("completed_agents", [])
            + ["research"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "research"}],
        }

    def mock_itinerary_node(state):
        previous_itinerary = state.get("itinerary")

        if previous_itinerary is None:
            itinerary = {
                "destination": "Japan",
                "version": 1,
                "activities_per_day": 8,
            }
        else:
            itinerary = {
                "destination": "Japan",
                "version": 2,
                "activities_per_day": 4,
            }

        return {
            "itinerary": itinerary,
            "completed_agents": state.get("completed_agents", [])
            + ["itinerary"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "itinerary", "version": itinerary["version"]}],
        }

    def mock_budget_node(state):
        return {
            "budget_breakdown": {
                "currency": "INR",
                "total_estimated_cost": "23000",
            },
            "completed_agents": state.get("completed_agents", [])
            + ["budget"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "budget"}],
        }

    review_count = 0

    def mock_review_node(state):
        nonlocal review_count
        review_count += 1

        if review_count == 1:
            feedback = {
                "is_approved": False,
                "review_status": "revision_required",
                "overall_feedback": "The itinerary is too intensive.",
                "issues": ["Too many activities per day."],
                "recommendations": ["Reduce daily activities."],
                "budget_within_limit": True,
                "itinerary_feasible": False,
            }
        else:
            feedback = {
                "is_approved": True,
                "review_status": "approved",
                "overall_feedback": "The revised itinerary is feasible.",
                "issues": [],
                "recommendations": [],
                "budget_within_limit": True,
                "itinerary_feasible": True,
            }

        return {
            "review_feedback": feedback,
            "completed_agents": state.get("completed_agents", [])
            + ["review"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "review", "review_status": feedback["review_status"]}],
        }

    monkeypatch.setattr(workflow_module, "research_node", mock_research_node)
    monkeypatch.setattr(workflow_module, "itinerary_node", mock_itinerary_node)
    monkeypatch.setattr(workflow_module, "budget_node", mock_budget_node)
    monkeypatch.setattr(workflow_module, "review_node", mock_review_node)

    graph = build_workflow().compile()

    initial_state = {
        "travel_request_id": 2,
        "workflow_status": "running",
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 2,
            "total_budget": "30000",
            "currency": "INR",
        },
        "research_results": [],
        "itinerary": None,
        "budget_breakdown": None,
        "review_feedback": None,
        "completed_agents": [],
        "execution_log": [],
        "review_attempts": 0,
        "approval_status": "not_required",
    }

    result = graph.invoke(initial_state)

    assert result["workflow_status"] == "completed"
    assert result["review_feedback"]["review_status"] == "approved"
    assert result["itinerary"]["version"] == 2
    assert result["itinerary"]["activities_per_day"] == 4
    assert result["review_attempts"] == 1
    assert review_count == 2
    assert decisions == []

    agent_sequence = [
        entry["agent"]
        for entry in result["execution_log"]
        if entry["agent"] != "supervisor"
    ]

    assert agent_sequence == [
        "research",
        "itinerary",
        "budget",
        "review",
        "itinerary",
        "review",
    ]



def test_full_workflow_stops_after_maximum_revision_attempts(monkeypatch):
    """The workflow should request user input after two revisions."""

    from voyageai.agents import supervisor as supervisor_module
    from voyageai.graph import workflow as workflow_module
    from voyageai.graph.state import MAX_REVIEW_ATTEMPTS

    decisions = [
        SupervisorDecision(
            next_agent="research",
            reasoning="Research the destination.",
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
            task_description="Review the plan.",
        ),
        # First revision.
        SupervisorDecision(
            next_agent="itinerary",
            reasoning="The itinerary needs improvement.",
            task_description="Revise the itinerary.",
            revision_target="itinerary",
        ),
        SupervisorDecision(
            next_agent="review",
            reasoning="The itinerary was revised.",
            task_description="Review the revised itinerary.",
        ),
        # Second revision.
        SupervisorDecision(
            next_agent="itinerary",
            reasoning="Further improvements are required.",
            task_description="Revise the itinerary again.",
            revision_target="itinerary",
        ),
        SupervisorDecision(
            next_agent="review",
            reasoning="The second revision is ready.",
            task_description="Review the itinerary again.",
        ),
        # Third revision request: Supervisor should block it.
        SupervisorDecision(
            next_agent="itinerary",
            reasoning="The itinerary still requires improvement.",
            task_description="Attempt another itinerary revision.",
            revision_target="itinerary",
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
            "completed_agents": state.get("completed_agents", [])
            + ["research"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "research"}],
        }

    def mock_itinerary_node(state):
        revision_number = len(
            [
                entry
                for entry in state.get("execution_log", [])
                if entry.get("agent") == "itinerary"
            ]
        ) + 1

        return {
            "itinerary": {
                "destination": "Japan",
                "revision": revision_number,
            },
            "completed_agents": state.get("completed_agents", [])
            + ["itinerary"],
            "execution_log": state.get("execution_log", [])
            + [
                {
                    "agent": "itinerary",
                    "revision": revision_number,
                }
            ],
        }

    def mock_budget_node(state):
        return {
            "budget_breakdown": {
                "currency": "INR",
                "total_estimated_cost": "23000",
            },
            "completed_agents": state.get("completed_agents", [])
            + ["budget"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "budget"}],
        }

    review_count = 0

    def mock_review_node(state):
        nonlocal review_count
        review_count += 1

        feedback = {
            "is_approved": False,
            "review_status": "revision_required",
            "overall_feedback": "The itinerary still needs improvement.",
            "issues": ["The daily schedule is not sufficiently feasible."],
            "recommendations": ["Simplify the daily schedule."],
            "budget_within_limit": True,
            "itinerary_feasible": False,
        }

        return {
            "review_feedback": feedback,
            "completed_agents": state.get("completed_agents", [])
            + ["review"],
            "execution_log": state.get("execution_log", [])
            + [
                {
                    "agent": "review",
                    "review_status": "revision_required",
                }
            ],
        }

    monkeypatch.setattr(workflow_module, "research_node", mock_research_node)
    monkeypatch.setattr(workflow_module, "itinerary_node", mock_itinerary_node)
    monkeypatch.setattr(workflow_module, "budget_node", mock_budget_node)
    monkeypatch.setattr(workflow_module, "review_node", mock_review_node)

    graph = build_workflow().compile()

    initial_state = {
        "travel_request_id": 3,
        "workflow_status": "running",
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 2,
            "total_budget": "30000",
            "currency": "INR",
        },
        "research_results": [],
        "itinerary": None,
        "budget_breakdown": None,
        "review_feedback": None,
        "completed_agents": [],
        "execution_log": [],
        "review_attempts": 0,
        "approval_status": "not_required",
    }

    result = graph.invoke(initial_state)

    assert result["next_agent"] == "ask_user"
    assert result["workflow_status"] == "awaiting_user"
    assert result["requires_user_input"] is True
    assert result["revision_target"] is None

    assert result["review_attempts"] == MAX_REVIEW_ATTEMPTS
    assert review_count == 3

    itinerary_runs = [
        entry
        for entry in result["execution_log"]
        if entry["agent"] == "itinerary"
    ]

    assert len(itinerary_runs) == MAX_REVIEW_ATTEMPTS + 1
    assert decisions == []


def test_full_workflow_pauses_and_resumes_after_user_clarification(
    monkeypatch,
):
    """The workflow should pause for clarification and resume afterward."""

    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.types import Command

    from voyageai.agents import supervisor as supervisor_module
    from voyageai.graph import workflow as workflow_module

    decisions = [
        # Initially, essential travel information is missing.
        SupervisorDecision(
            next_agent="ask_user",
            reasoning="Travel dates are missing.",
            task_description="Ask the user for intended travel dates.",
            requires_user_input=True,
            clarification_questions=[
                ClarificationQuestion(
                    field="start_date",
                    question="What is your intended travel start date?",
                ),
                ClarificationQuestion(
                    field="end_date",
                    question="What is your intended travel end date?",
                ),
            ],
        ),
        # After clarification, continue planning.
        SupervisorDecision(
            next_agent="research",
            reasoning="The user supplied the missing travel dates.",
            task_description="Research Japan for the requested dates.",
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
            task_description="Review the travel plan.",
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
            "completed_agents": state.get("completed_agents", [])
            + ["research"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "research"}],
        }

    def mock_itinerary_node(state):
        return {
            "itinerary": {
                "destination": "Japan",
                "total_days": 7,
            },
            "completed_agents": state.get("completed_agents", [])
            + ["itinerary"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "itinerary"}],
        }

    def mock_budget_node(state):
        return {
            "budget_breakdown": {
                "currency": "INR",
                "total_estimated_cost": "50000",
            },
            "completed_agents": state.get("completed_agents", [])
            + ["budget"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "budget"}],
        }

    def mock_review_node(state):
        feedback = {
            "is_approved": True,
            "review_status": "approved",
            "overall_feedback": "The travel plan meets the requirements.",
            "issues": [],
            "recommendations": [],
            "budget_within_limit": True,
            "itinerary_feasible": True,
        }

        return {
            "review_feedback": feedback,
            "completed_agents": state.get("completed_agents", [])
            + ["review"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "review", "review_status": "approved"}],
        }

    monkeypatch.setattr(workflow_module, "research_node", mock_research_node)
    monkeypatch.setattr(workflow_module, "itinerary_node", mock_itinerary_node)
    monkeypatch.setattr(workflow_module, "budget_node", mock_budget_node)
    monkeypatch.setattr(workflow_module, "review_node", mock_review_node)

    checkpointer = InMemorySaver()
    graph = build_workflow().compile(checkpointer=checkpointer)

    config = {
        "configurable": {
            "thread_id": "clarification-test-1",
        }
    }

    initial_state = {
        "travel_request_id": 4,
        "workflow_status": "running",
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 7,
            "number_of_adults": 2,
            "currency": "INR",
        },
        "research_results": [],
        "itinerary": None,
        "budget_breakdown": None,
        "review_feedback": None,
        "completed_agents": [],
        "execution_log": [],
        "review_attempts": 0,
        "approval_status": "not_required",
        "requires_user_input": False,
        "requires_user_approval": False,
    }

    # First invocation: workflow should pause at ask_user.
    paused_result = graph.invoke(initial_state, config=config)

    assert paused_result["workflow_status"] == "awaiting_user"
    assert paused_result["next_agent"] == "ask_user"
    assert paused_result["requires_user_input"] is True

    assert "__interrupt__" in paused_result

    interrupt_data = paused_result["__interrupt__"][0].value

    assert interrupt_data["type"] == "clarification"
    assert interrupt_data["clarification_questions"] == [
        {
            "field": "start_date",
            "question": "What is your intended travel start date?",
        },
        {
            "field": "end_date",
            "question": "What is your intended travel end date?",
        },
    ]

    # Resume the same workflow thread with the user's clarification.
    user_response = {
        "start_date": "2027-01-10",
        "end_date": "2027-01-16",
    }

    result = graph.invoke(
        Command(resume=user_response),
        config=config,
    )

    assert result["workflow_status"] == "completed"
    assert result["user_response"] == user_response
    assert result["review_feedback"]["review_status"] == "approved"
    assert result["completed_agents"] == [
        "research",
        "itinerary",
        "budget",
        "review",
    ]

    assert decisions == []


def test_full_workflow_pauses_and_resumes_after_user_approval(
    monkeypatch,
):
    """The workflow should wait for explicit user approval before finishing."""

    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.types import Command

    from voyageai.agents import supervisor as supervisor_module
    from voyageai.graph import workflow as workflow_module

    decisions = [
        SupervisorDecision(
            next_agent="research",
            reasoning="Research the destination.",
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
            task_description="Review the plan.",
        ),
        SupervisorDecision(
            next_agent="ask_user",
            reasoning="The reviewed plan requires user approval.",
            task_description="Ask the user to approve the travel plan.",
            requires_user_input=True,
            requires_user_approval=True,
        ),
        SupervisorDecision(
            next_agent="finish",
            reasoning="The user approved the travel plan.",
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
            "completed_agents": state.get("completed_agents", [])
            + ["research"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "research"}],
        }

    def mock_itinerary_node(state):
        return {
            "itinerary": {
                "destination": "Japan",
                "total_days": 7,
            },
            "completed_agents": state.get("completed_agents", [])
            + ["itinerary"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "itinerary"}],
        }

    def mock_budget_node(state):
        return {
            "budget_breakdown": {
                "currency": "INR",
                "total_estimated_cost": "50000",
            },
            "completed_agents": state.get("completed_agents", [])
            + ["budget"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "budget"}],
        }

    def mock_review_node(state):
        feedback = {
            "is_approved": True,
            "review_status": "approved",
            "overall_feedback": "The travel plan meets the requirements.",
            "issues": [],
            "recommendations": [],
            "budget_within_limit": True,
            "itinerary_feasible": True,
        }

        return {
            "review_feedback": feedback,
            "completed_agents": state.get("completed_agents", [])
            + ["review"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "review", "review_status": "approved"}],
        }

    monkeypatch.setattr(workflow_module, "research_node", mock_research_node)
    monkeypatch.setattr(workflow_module, "itinerary_node", mock_itinerary_node)
    monkeypatch.setattr(workflow_module, "budget_node", mock_budget_node)
    monkeypatch.setattr(workflow_module, "review_node", mock_review_node)

    checkpointer = InMemorySaver()
    graph = build_workflow().compile(checkpointer=checkpointer)

    config = {
        "configurable": {
            "thread_id": "approval-test-1",
        }
    }

    initial_state = {
        "travel_request_id": 5,
        "workflow_status": "running",
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 7,
            "number_of_adults": 2,
            "currency": "INR",
        },
        "research_results": [],
        "itinerary": None,
        "budget_breakdown": None,
        "review_feedback": None,
        "completed_agents": [],
        "execution_log": [],
        "review_attempts": 0,
        "approval_status": "not_required",
        "requires_user_input": False,
        "requires_user_approval": False,
    }

    # First invocation: the workflow should pause for approval.
    paused_result = graph.invoke(initial_state, config=config)

    assert paused_result["workflow_status"] == "awaiting_user"
    assert paused_result["next_agent"] == "ask_user"
    assert paused_result["requires_user_input"] is True
    assert paused_result["requires_user_approval"] is True
    assert paused_result["approval_status"] == "pending"

    assert "__interrupt__" in paused_result

    interrupt_data = paused_result["__interrupt__"][0].value

    assert interrupt_data["type"] == "approval"
    assert "approval" in interrupt_data["message"].lower()

    # Resume the same workflow thread after explicit user approval.
    user_response = {
        "approved": True,
    }

    result = graph.invoke(
        Command(resume=user_response),
        config=config,
    )

    assert result["workflow_status"] == "completed"
    assert result["approval_status"] == "approved"
    assert result["user_response"] == user_response
    assert result["review_feedback"]["review_status"] == "approved"

    assert result["completed_agents"] == [
        "research",
        "itinerary",
        "budget",
        "review",
    ]

    assert decisions == []


def test_full_workflow_handles_user_rejection_and_modification_feedback(
    monkeypatch,
):
    """The workflow should accept modification feedback after user rejection."""

    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.types import Command

    from voyageai.agents import supervisor as supervisor_module
    from voyageai.graph import workflow as workflow_module

    decisions = [
        SupervisorDecision(
            next_agent="research",
            reasoning="Research the destination.",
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
            task_description="Review the plan.",
        ),
        SupervisorDecision(
            next_agent="ask_user",
            reasoning="The reviewed plan requires user approval.",
            task_description="Ask the user to approve the plan.",
            requires_user_input=True,
            requires_user_approval=True,
        ),
        # After the user provides modification instructions,
        # revise the itinerary.
        SupervisorDecision(
            next_agent="itinerary",
            reasoning="The user requested itinerary modifications.",
            task_description="Revise the itinerary according to user feedback.",
            revision_target="itinerary",
        ),
        SupervisorDecision(
            next_agent="review",
            reasoning="The revised itinerary is ready.",
            task_description="Review the modified travel plan.",
        ),
        SupervisorDecision(
            next_agent="finish",
            reasoning="The modified plan has been approved.",
            task_description="Complete the workflow.",
        ),
    ]

    captured_supervisor_inputs = []

    class MockSupervisorChain:
        def invoke(self, input_data):
            captured_supervisor_inputs.append(input_data)
            return decisions.pop(0)

    monkeypatch.setattr(
        supervisor_module,
        "get_supervisor_chain",
        lambda: MockSupervisorChain(),
    )

    def mock_research_node(state):
        return {
            "research_results": [{"destination": "Japan"}],
            "completed_agents": state.get("completed_agents", [])
            + ["research"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "research"}],
        }

    itinerary_revision_count = 0

    def mock_itinerary_node(state):
        nonlocal itinerary_revision_count
        itinerary_revision_count += 1

        if itinerary_revision_count == 1:
            activities_per_day = 8
        else:
            activities_per_day = 4

        return {
            "itinerary": {
                "destination": "Japan",
                "total_days": 7,
                "activities_per_day": activities_per_day,
            },
            "completed_agents": state.get("completed_agents", [])
            + ["itinerary"],
            "execution_log": state.get("execution_log", [])
            + [
                {
                    "agent": "itinerary",
                    "activities_per_day": activities_per_day,
                }
            ],
        }

    def mock_budget_node(state):
        return {
            "budget_breakdown": {
                "currency": "INR",
                "total_estimated_cost": "50000",
            },
            "completed_agents": state.get("completed_agents", [])
            + ["budget"],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "budget"}],
        }

    review_count = 0

    def mock_review_node(state):
        nonlocal review_count
        review_count += 1

        feedback = {
            "is_approved": True,
            "review_status": "approved",
            "overall_feedback": "The travel plan meets the requirements.",
            "issues": [],
            "recommendations": [],
            "budget_within_limit": True,
            "itinerary_feasible": True,
        }

        return {
            "review_feedback": feedback,
            "completed_agents": state.get("completed_agents", [])
            + ["review"],
            "execution_log": state.get("execution_log", [])
            + [
                {
                    "agent": "review",
                    "review_status": "approved",
                }
            ],
        }

    monkeypatch.setattr(workflow_module, "research_node", mock_research_node)
    monkeypatch.setattr(workflow_module, "itinerary_node", mock_itinerary_node)
    monkeypatch.setattr(workflow_module, "budget_node", mock_budget_node)
    monkeypatch.setattr(workflow_module, "review_node", mock_review_node)

    checkpointer = InMemorySaver()
    graph = build_workflow().compile(checkpointer=checkpointer)

    config = {
        "configurable": {
            "thread_id": "rejection-feedback-test-1",
        }
    }

    initial_state = {
        "travel_request_id": 6,
        "workflow_status": "running",
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 7,
            "number_of_adults": 2,
            "currency": "INR",
        },
        "research_results": [],
        "itinerary": None,
        "budget_breakdown": None,
        "review_feedback": None,
        "completed_agents": [],
        "execution_log": [],
        "review_attempts": 0,
        "approval_status": "not_required",
        "requires_user_input": False,
        "requires_user_approval": False,
    }

    # First invocation: the plan is ready for user approval.
    approval_pause = graph.invoke(initial_state, config=config)

    assert approval_pause["workflow_status"] == "awaiting_user"
    assert approval_pause["approval_status"] == "pending"
    assert approval_pause["requires_user_approval"] is True
    assert approval_pause["__interrupt__"][0].value["type"] == "approval"

    # The user rejects the proposed plan.
    rejection_response = {
        "approved": False,
    }

    feedback_pause = graph.invoke(
        Command(resume=rejection_response),
        config=config,
    )

    # Supervisor should request modification instructions.
    assert feedback_pause["workflow_status"] == "awaiting_user"
    assert feedback_pause["next_agent"] == "ask_user"
    assert feedback_pause["requires_user_input"] is True
    assert feedback_pause["requires_user_approval"] is False
    assert feedback_pause["approval_status"] == "rejected"

    feedback_interrupt = feedback_pause["__interrupt__"][0].value

    assert feedback_interrupt["type"] == "clarification"

    # The user explains what should be changed.
    modification_response = {
        "requested_changes": (
            "Reduce the number of activities per day from eight to four."
        )
    }

    result = graph.invoke(
        Command(resume=modification_response),
        config=config,
    )

    assert result["workflow_status"] == "completed"
    assert result["approval_status"] == "not_required"
    assert result["user_response"] == modification_response

    assert result["itinerary"]["activities_per_day"] == 4
    assert itinerary_revision_count == 2
    assert review_count == 2

    assert result["review_feedback"]["review_status"] == "approved"

    assert result["completed_agents"] == [
        "research",
        "itinerary",
        "budget",
        "review",
        "itinerary",
        "review",
    ]

    assert any(
        "Reduce the number of activities per day from eight to four."
        in item["workflow_state"]
        for item in captured_supervisor_inputs
    )

    assert decisions == []


def test_full_workflow_handles_review_agent_rejection(monkeypatch):
    """The workflow should request user feedback after review rejection."""

    from langgraph.checkpoint.memory import InMemorySaver

    from voyageai.agents import supervisor as supervisor_module
    from voyageai.graph import workflow as workflow_module

    decisions = [
        SupervisorDecision(
            next_agent="research",
            reasoning="Research the destination.",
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
    ]

    class MockSupervisorChain:
        def invoke(self, input_data):
            return decisions.pop(0)

    monkeypatch.setattr(
        supervisor_module,
        "get_supervisor_chain",
        lambda: MockSupervisorChain(),
    )

    itinerary_runs = 0
    review_runs = 0

    def mock_research_node(state):
        return {
            "research_results": [{"destination": "Japan"}],
            "execution_log": state.get("execution_log", [])
            + [{"agent": "research"}],
        }

    def mock_itinerary_node(state):
        nonlocal itinerary_runs
        itinerary_runs += 1

        return {
            "itinerary": {"destination": "Japan"},
            "execution_log": state.get("execution_log", [])
            + [{"agent": "itinerary"}],
        }

    def mock_budget_node(state):
        return {
            "budget_breakdown": {
                "currency": "INR",
                "total_estimated_cost": "30000",
            },
            "execution_log": state.get("execution_log", [])
            + [{"agent": "budget"}],
        }

    def mock_review_node(state):
        nonlocal review_runs
        review_runs += 1

        feedback = {
            "is_approved": False,
            "review_status": "rejected",
            "overall_feedback": "The proposed plan is unsuitable.",
            "issues": ["The destination is unsuitable."],
            "recommendations": ["Reconsider the destination."],
            "budget_within_limit": False,
            "itinerary_feasible": False,
        }

        return {
            "review_feedback": feedback,
            "execution_log": state.get("execution_log", [])
            + [{"agent": "review", "review_status": "rejected"}],
        }

    monkeypatch.setattr(
        workflow_module, "research_node", mock_research_node
    )
    monkeypatch.setattr(
        workflow_module, "itinerary_node", mock_itinerary_node
    )
    monkeypatch.setattr(
        workflow_module, "budget_node", mock_budget_node
    )
    monkeypatch.setattr(
        workflow_module, "review_node", mock_review_node
    )

    graph = build_workflow().compile(
        checkpointer=InMemorySaver()
    )

    config = {
        "configurable": {
            "thread_id": "review-rejection-test-1"
        }
    }

    initial_state = {
        "travel_request_id": 7,
        "workflow_status": "running",
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 7,
            "number_of_adults": 2,
            "currency": "INR",
        },
        "research_results": [],
        "itinerary": None,
        "budget_breakdown": None,
        "review_feedback": None,
        "completed_agents": [],
        "execution_log": [],
        "review_attempts": 0,
        "approval_status": "not_required",
        "requires_user_input": False,
        "requires_user_approval": False,
    }

    result = graph.invoke(initial_state, config=config)

    assert result["workflow_status"] == "awaiting_user"
    assert result["next_agent"] == "ask_user"
    assert result["requires_user_input"] is True
    assert result["requires_user_approval"] is False

    assert result["review_feedback"]["review_status"] == "rejected"
    assert result["review_attempts"] == 0

    assert "__interrupt__" in result

    interrupt_data = result["__interrupt__"][0].value

    assert interrupt_data["type"] == "clarification"
    assert interrupt_data["clarification_questions"][0]["field"] == (
        "requested_changes"
    )

    # Rejection must not trigger an automatic itinerary revision.
    assert itinerary_runs == 1
    assert review_runs == 1
    assert decisions == []
