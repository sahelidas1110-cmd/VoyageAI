
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from langgraph.types import Command, interrupt

from voyageai.graph.workflow import ask_user_node
from voyageai.graph.state import VoyageAIState

from voyageai.schemas.agent_outputs import ClarificationQuestion

class CheckpointState(TypedDict):
    value: int


def test_checkpoint_persists_after_reopening_database(tmp_path):
    """Verify that LangGraph state survives a database reconnection."""

    database_path = str(tmp_path / "test_checkpoints.db")

    def increment_node(state: CheckpointState) -> dict:
        return {"value": state["value"] + 1}

    workflow = StateGraph(CheckpointState)
    workflow.add_node("increment", increment_node)
    workflow.add_edge(START, "increment")
    workflow.add_edge("increment", END)

    config = {
        "configurable": {
            "thread_id": "checkpoint-test-1"
        }
    }

    # First connection: execute and save the workflow.
    with SqliteSaver.from_conn_string(database_path) as checkpointer:
        graph = workflow.compile(checkpointer=checkpointer)

        result = graph.invoke({"value": 10}, config)

        assert result["value"] == 11

    # Second connection: reopen the same database.
    with SqliteSaver.from_conn_string(database_path) as checkpointer:
        graph = workflow.compile(checkpointer=checkpointer)

        saved_state = graph.get_state(config)

        assert saved_state.values["value"] == 11



def test_workflow_interrupts_and_resumes(tmp_path):
    """Verify that a paused workflow resumes after user input."""

    database_path = str(tmp_path / "interrupt_test.db")

    def approval_node(state: CheckpointState) -> dict:
        user_response = interrupt(
            {"message": "Do you approve this travel plan?"}
        )
        return {"value": user_response}

    workflow = StateGraph(CheckpointState)
    workflow.add_node("approval", approval_node)
    workflow.add_edge(START, "approval")
    workflow.add_edge("approval", END)

    graph_config = {
        "configurable": {
            "thread_id": "approval-test-1"
        }
    }

    with SqliteSaver.from_conn_string(database_path) as checkpointer:
        graph = workflow.compile(checkpointer=checkpointer)

        # Start execution: the workflow should pause.
        paused_result = graph.invoke(
            {"value": 0},
            graph_config,
        )

        assert "__interrupt__" in paused_result

        # Resume execution with the user's response.
        resumed_result = graph.invoke(
            Command(resume="approved"),
            graph_config,
        )

        assert resumed_result["value"] == "approved"



def test_voyageai_ask_user_node_resumes_with_approval(tmp_path):
    """Test VoyageAI's actual user approval interrupt and resume."""

    database_path = str(tmp_path / "voyageai_approval.db")

    workflow = StateGraph(VoyageAIState)
    workflow.add_node("ask_user", ask_user_node)
    workflow.add_edge(START, "ask_user")
    workflow.add_edge("ask_user", END)

    graph_config = {
        "configurable": {
            "thread_id": "voyageai-approval-test"
        }
    }

    initial_state = {
        "travel_request_id": 1,
        "workflow_status": "awaiting_user",
        "requires_user_input": True,
        "requires_user_approval": True,
        "approval_status": "pending",
        "review_attempts": 0,
    }

    with SqliteSaver.from_conn_string(database_path) as checkpointer:
        graph = workflow.compile(checkpointer=checkpointer)

        # Execute until the actual ask_user_node pauses.
        paused_result = graph.invoke(
            initial_state,
            graph_config,
        )

        assert "__interrupt__" in paused_result

        # Resume with explicit user approval.
        resumed_result = graph.invoke(
            Command(resume={"approved": True}),
            graph_config,
        )

        assert resumed_result["user_response"] == {"approved": True}
        assert resumed_result["approval_status"] == "approved"
        assert resumed_result["workflow_status"] == "running"
        assert resumed_result["requires_user_input"] is False
        assert resumed_result["requires_user_approval"] is False


def test_voyageai_ask_user_node_resumes_with_rejection(tmp_path):
    """Test VoyageAI's approval node when the user rejects the plan."""

    database_path = str(tmp_path / "voyageai_rejection.db")

    workflow = StateGraph(VoyageAIState)
    workflow.add_node("ask_user", ask_user_node)
    workflow.add_edge(START, "ask_user")
    workflow.add_edge("ask_user", END)

    graph_config = {
        "configurable": {
            "thread_id": "voyageai-rejection-test"
        }
    }

    initial_state = {
        "travel_request_id": 1,
        "workflow_status": "awaiting_user",
        "requires_user_input": True,
        "requires_user_approval": True,
        "approval_status": "pending",
        "review_attempts": 0,
    }

    with SqliteSaver.from_conn_string(database_path) as checkpointer:
        graph = workflow.compile(checkpointer=checkpointer)

        paused_result = graph.invoke(
            initial_state,
            graph_config,
        )

        assert "__interrupt__" in paused_result

        resumed_result = graph.invoke(
            Command(resume={"approved": False}),
            graph_config,
        )

        assert resumed_result["user_response"] == {"approved": False}
        assert resumed_result["approval_status"] == "rejected"
        assert resumed_result["workflow_status"] == "running"
        assert resumed_result["requires_user_input"] is False
        assert resumed_result["requires_user_approval"] is False


def test_voyageai_ask_user_node_resumes_with_clarification(tmp_path):
    """Test VoyageAI's clarification interrupt and resume."""

    database_path = str(tmp_path / "voyageai_clarification.db")

    workflow = StateGraph(VoyageAIState)
    workflow.add_node("ask_user", ask_user_node)
    workflow.add_edge(START, "ask_user")
    workflow.add_edge("ask_user", END)

    graph_config = {
        "configurable": {
            "thread_id": "voyageai-clarification-test"
        }
    }

    initial_state = {
        "travel_request_id": 1,
        "travel_request": {
            "destination": "Japan",
            "trip_duration_days": 8,
            "number_of_adults": 2,
            "number_of_children": 0,
            "number_of_infants": 0,
        },
        "workflow_status": "awaiting_user",
        "requires_user_input": True,
        "requires_user_approval": False,
        "clarification_questions": [
            ClarificationQuestion(
                field="start_date",
                question="What is your intended travel start date?",
            ),
            ClarificationQuestion(
                field="end_date",
                question="What is your intended travel end date?",
            ),
        ],
        "review_attempts": 0,
    }

    user_response = {
        "start_date": "2027-03-10",
        "end_date": "2027-03-17",
    }

    with SqliteSaver.from_conn_string(database_path) as checkpointer:
        graph = workflow.compile(checkpointer=checkpointer)

        # Start execution and verify that the node pauses.
        paused_result = graph.invoke(
            initial_state,
            graph_config,
        )

        assert "__interrupt__" in paused_result

        # Resume with the user's clarification.
        resumed_result = graph.invoke(
            Command(resume=user_response),
            graph_config,
        )

        assert resumed_result["user_response"] == user_response
        assert resumed_result["workflow_status"] == "running"
        assert resumed_result["requires_user_input"] is False
        assert resumed_result["requires_user_approval"] is False

def test_voyageai_ask_user_node_resets_rejection_after_feedback(tmp_path):
    """Verify that rejection status resets after the user provides feedback."""

    database_path = str(
        tmp_path / "voyageai_rejection_feedback.db"
    )

    workflow = StateGraph(VoyageAIState)
    workflow.add_node("ask_user", ask_user_node)
    workflow.add_edge(START, "ask_user")
    workflow.add_edge("ask_user", END)

    graph_config = {
        "configurable": {
            "thread_id": "voyageai-rejection-feedback-test"
        }
    }

    initial_state = {
        "travel_request_id": 1,
        "workflow_status": "awaiting_user",
        "requires_user_input": True,
        "requires_user_approval": False,
        "approval_status": "rejected",
        "clarification_questions": [
            "What changes would you like to make?"
        ],
        "review_attempts": 0,
    }

    user_response = {
        "requested_changes": "Reduce the trip duration."
    }

    with SqliteSaver.from_conn_string(database_path) as checkpointer:
        graph = workflow.compile(checkpointer=checkpointer)

        paused_result = graph.invoke(
            initial_state,
            graph_config,
        )

        assert "__interrupt__" in paused_result

        resumed_result = graph.invoke(
            Command(resume=user_response),
            graph_config,
        )

        assert resumed_result["user_response"] == user_response
        assert resumed_result["approval_status"] == "not_required"
        assert resumed_result["workflow_status"] == "running"


def test_workflow_resumes_after_reopening_checkpoint_database(tmp_path):
    """Verify that an interrupted workflow resumes after reconnecting."""

    database_path = str(
        tmp_path / "resume_after_reconnection.db"
    )

    def approval_node(state: CheckpointState) -> dict:
        user_response = interrupt(
            {"message": "Do you approve this travel plan?"}
        )
        return {"value": user_response}

    workflow = StateGraph(CheckpointState)
    workflow.add_node("approval", approval_node)
    workflow.add_edge(START, "approval")
    workflow.add_edge("approval", END)

    graph_config = {
        "configurable": {
            "thread_id": "reconnection-test-1"
        }
    }

    # First connection: execute until the workflow is interrupted.
    with SqliteSaver.from_conn_string(database_path) as checkpointer:
        graph = workflow.compile(checkpointer=checkpointer)

        paused_result = graph.invoke(
            {"value": 0},
            graph_config,
        )

        assert "__interrupt__" in paused_result

    # The first SQLite connection is now closed.

    # Second connection: resume the interrupted workflow.
    with SqliteSaver.from_conn_string(database_path) as checkpointer:
        graph = workflow.compile(checkpointer=checkpointer)

        resumed_result = graph.invoke(
            Command(resume="approved"),
            graph_config,
        )

        assert resumed_result["value"] == "approved"
