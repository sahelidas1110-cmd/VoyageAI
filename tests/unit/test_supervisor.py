from voyageai.agents.supervisor import get_supervisor_chain
from voyageai.agents.supervisor import route_to_next_agent

from voyageai.schemas.agent_outputs import SupervisorDecision
from voyageai.agents.supervisor import supervisor_node

from voyageai.schemas.agent_outputs import ClarificationQuestion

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



def test_supervisor_increments_review_attempt_for_revision(monkeypatch):
    """Test whether review-triggered revisions increment the counter."""

    from voyageai.agents.supervisor import supervisor_node
    from voyageai.schemas.agent_outputs import SupervisorDecision

    class FakeChain:
        def invoke(self, inputs):
            return SupervisorDecision(
                next_agent="itinerary",
                reasoning="The itinerary needs revision.",
                task_description="Revise the itinerary.",
                revision_target="itinerary",
            )

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: FakeChain(),
    )

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "next_agent": "review",
        "review_attempts": 0,
        "execution_log": [],
    }

    updates = supervisor_node(state)

    assert updates["next_agent"] == "itinerary"
    assert updates["revision_target"] == "itinerary"
    assert updates["review_attempts"] == 1



def test_supervisor_blocks_revision_after_max_attempts(monkeypatch):
    """Test whether the Supervisor blocks revisions after the limit."""

    from voyageai.agents.supervisor import supervisor_node
    from voyageai.graph.state import MAX_REVIEW_ATTEMPTS
    from voyageai.schemas.agent_outputs import SupervisorDecision

    class FakeChain:
        def invoke(self, inputs):
            return SupervisorDecision(
                next_agent="itinerary",
                reasoning="The itinerary still needs revision.",
                task_description="Revise the itinerary again.",
                revision_target="itinerary",
            )

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: FakeChain(),
    )

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "next_agent": "review",
        "review_attempts": MAX_REVIEW_ATTEMPTS,
        "execution_log": [],
    }

    updates = supervisor_node(state)

    assert updates["next_agent"] == "ask_user"
    assert updates["requires_user_input"] is True
    assert updates["revision_target"] is None
    assert updates["review_attempts"] == MAX_REVIEW_ATTEMPTS
    assert updates["workflow_status"] == "awaiting_user"
    assert updates["clarification_questions"]



def test_supervisor_requests_user_clarification(monkeypatch):
    """Test whether the Supervisor requests missing information."""

    from voyageai.agents.supervisor import supervisor_node
    from voyageai.schemas.agent_outputs import SupervisorDecision

    class FakeChain:
        def invoke(self, inputs):
            return SupervisorDecision(
                next_agent="ask_user",
                reasoning="Essential travel information is missing.",
                task_description="Ask the user for travel dates.",
                requires_user_input=True,
                clarification_questions=[
                    ClarificationQuestion(
                        field="start_date",
                        question="What is your intended travel start date?",
                    ),
                ]
            )

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: FakeChain(),
    )

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "review_attempts": 0,
        "execution_log": [],
    }

    updates = supervisor_node(state)

    assert updates["next_agent"] == "ask_user"
    assert updates["requires_user_input"] is True
    assert updates["clarification_questions"] == [
        ClarificationQuestion(
            field="start_date",
            question="What is your intended travel start date?",
        )
    ]
    assert updates["workflow_status"] == "awaiting_user"


def test_supervisor_requests_user_approval(monkeypatch):
    """Test whether the Supervisor requests explicit user approval."""

    from voyageai.agents.supervisor import supervisor_node
    from voyageai.schemas.agent_outputs import SupervisorDecision

    class FakeChain:
        def invoke(self, inputs):
            return SupervisorDecision(
                next_agent="ask_user",
                reasoning="The reviewed travel plan requires user approval.",
                task_description="Ask the user to approve the travel plan.",
                requires_user_input=True,
                requires_user_approval=True,
            )

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: FakeChain(),
    )

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "review_attempts": 0,
        "execution_log": [],
    }

    updates = supervisor_node(state)

    assert updates["next_agent"] == "ask_user"
    assert updates["requires_user_input"] is True
    assert updates["requires_user_approval"] is True
    assert updates["workflow_status"] == "awaiting_user"



def test_supervisor_handles_rejected_travel_plan(monkeypatch):
    """Test whether the Supervisor requests feedback after rejection."""

    from voyageai.agents.supervisor import supervisor_node

    class FakeChain:
        def invoke(self, inputs):
            raise AssertionError(
                "Supervisor LLM should not be invoked for this case."
            )

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: FakeChain(),
    )

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "approval_status": "rejected",
        "review_attempts": 1,
        "execution_log": [],
    }

    updates = supervisor_node(state)

    assert updates["next_agent"] == "ask_user"
    assert updates["requires_user_input"] is True
    assert updates["requires_user_approval"] is False
    assert updates["workflow_status"] == "awaiting_user"
    assert updates["revision_target"] is None
    assert updates["review_attempts"] == 1
    assert updates["clarification_questions"]
    assert updates["execution_log"][-1]["decision"] == "ask_user"

def test_supervisor_processes_feedback_after_rejection(monkeypatch):
    """Test whether the Supervisor processes modification feedback."""

    from voyageai.agents.supervisor import supervisor_node
    from voyageai.schemas.agent_outputs import SupervisorDecision

    captured_inputs = {}

    class FakeChain:
        def invoke(self, inputs):
            captured_inputs.update(inputs)

            return SupervisorDecision(
                next_agent="itinerary",
                reasoning="The user requested itinerary modifications.",
                task_description="Revise the itinerary according to user feedback.",
                revision_target="itinerary",
            )

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: FakeChain(),
    )

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "approval_status": "not_required",
        "user_response": {
            "requested_changes": "Reduce the trip duration."
        },
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 7,
        },
        "review_attempts": 1,
        "execution_log": [],
    }

    updates = supervisor_node(state)

    assert updates["next_agent"] == "itinerary"
    assert updates["revision_target"] == "itinerary"
    assert updates["review_attempts"] == 1
    assert "Reduce the trip duration." in captured_inputs["workflow_state"]

def test_supervisor_prevents_finish_without_approved_review(monkeypatch):
    """Prevent workflow completion when review is not approved."""

    from voyageai.agents.supervisor import supervisor_node
    from voyageai.schemas.agent_outputs import SupervisorDecision

    class FakeChain:
        def invoke(self, inputs):
            return SupervisorDecision(
                next_agent="finish",
                reasoning="The planning tasks are complete.",
                task_description="Finish the workflow.",
            )

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: FakeChain(),
    )

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "review_feedback": {
            "is_approved": False,
            "review_status": "revision_required",
            "overall_feedback": "The itinerary needs improvement.",
            "issues": ["The daily schedule is too intensive."],
            "recommendations": ["Reduce the number of activities."],
            "budget_within_limit": True,
            "itinerary_feasible": False,
        },
        "review_attempts": 1,
        "execution_log": [],
    }

    import pytest

    with pytest.raises(
        ValueError,
        match="Workflow cannot finish without an approved review",
    ):
        supervisor_node(state)


def test_supervisor_prevents_finish_while_user_approval_pending(monkeypatch):
    """Prevent completion while explicit user approval is pending."""

    import pytest

    from voyageai.agents.supervisor import supervisor_node
    from voyageai.schemas.agent_outputs import SupervisorDecision

    class FakeChain:
        def invoke(self, inputs):
            return SupervisorDecision(
                next_agent="finish",
                reasoning="The review is approved.",
                task_description="Complete the workflow.",
            )

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: FakeChain(),
    )

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "review_feedback": {
            "is_approved": True,
            "review_status": "approved",
        },
        "approval_status": "pending",
        "review_attempts": 0,
        "execution_log": [],
    }

    with pytest.raises(
        ValueError,
        match="Workflow cannot finish while user approval is pending",
    ):
        supervisor_node(state)

def test_supervisor_prevents_finish_after_user_rejection(monkeypatch):
    """Prevent workflow completion after user rejection."""

    import pytest

    from voyageai.agents.supervisor import supervisor_node
    from voyageai.schemas.agent_outputs import SupervisorDecision

    class FakeChain:
        def invoke(self, inputs):
            return SupervisorDecision(
                next_agent="finish",
                reasoning="The review is approved.",
                task_description="Complete the workflow.",
            )

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: FakeChain(),
    )

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "next_agent": "finish",
        "review_feedback": {
            "is_approved": True,
            "review_status": "approved",
        },
        "approval_status": "rejected",
        "review_attempts": 0,
        "execution_log": [],
        "user_response": {
            "requested_changes": "Reduce the trip duration."
        },
            }

    with pytest.raises(
        ValueError,
        match="Workflow cannot finish after user rejection",
    ):
        supervisor_node(state)


def test_supervisor_sets_approval_status_pending(monkeypatch):
    """Approval requests should set approval status to pending."""

    decision = SupervisorDecision(
        next_agent="ask_user",
        reasoning="The user must approve the proposed plan.",
        task_description="Request user approval.",
        requires_user_input=True,
        requires_user_approval=True,
        clarification_questions=[],
    )

    class MockChain:
        def invoke(self, inputs):
            return decision

    monkeypatch.setattr(
        "voyageai.agents.supervisor.get_supervisor_chain",
        lambda: MockChain(),
    )

    state = {
        "approval_status": "not_required",
        "workflow_status": "running",
        "review_feedback": {
            "review_status": "approved",
        },
        "review_attempts": 0,
        "execution_log": [],
    }

    result = supervisor_node(state)

    assert result["next_agent"] == "ask_user"
    assert result["requires_user_approval"] is True
    assert result["approval_status"] == "pending"



def test_supervisor_handles_review_agent_rejection():
    """Test whether Review Agent rejection requests user feedback."""

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "next_agent": "review",
        "review_feedback": {
            "is_approved": False,
            "review_status": "rejected",
            "overall_feedback": "The proposed plan is unsuitable.",
            "issues": ["The proposed destination is unsuitable."],
            "recommendations": ["Reconsider the destination."],
            "budget_within_limit": False,
            "itinerary_feasible": False,
        },
        "review_attempts": 0,
        "approval_status": "not_required",
        "execution_log": [],
    }

    updates = supervisor_node(state)

    assert updates["next_agent"] == "ask_user"
    assert updates["requires_user_input"] is True
    assert updates["requires_user_approval"] is False
    assert updates["workflow_status"] == "awaiting_user"
    assert updates["revision_target"] is None
    assert updates["review_attempts"] == 0

    assert updates["clarification_questions"][0].field == (
        "requested_changes"
    )
