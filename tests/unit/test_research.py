
from unittest.mock import MagicMock, patch

import pytest

from voyageai.schemas.agent_outputs import ResearchResult

from langchain_core.messages import ToolMessage

from voyageai.agents.research import (
    extract_research_sources,
    get_research_tools,
    research_node,
)

def test_research_node_updates_workflow_state():
    """Verify that research results are written to shared state."""

    mock_result = ResearchResult(
        destination="Kyoto, Japan",
        overview="A historic cultural destination.",
        attractions=["Kinkaku-ji", "Fushimi Inari Taisha"],
        estimated_daily_cost=150,
        sources=["https://www.japan.travel/"],
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": mock_result
    }

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "travel_request": {"destination": "Kyoto, Japan"},
        "current_task": "Research Kyoto attractions.",
    }

    with patch(
        "voyageai.agents.research.create_research_agent",
        return_value=mock_agent,
    ):
        result = research_node(state)

    assert len(result["research_results"]) == 1
    assert result["research_results"][0]["destination"] == "Kyoto, Japan"
    assert result["completed_agents"] == ["research"]
    assert result["execution_log"][0]["agent"] == "research"

    mock_agent.invoke.assert_called_once()


def test_research_node_rejects_missing_travel_request():
    """Verify that research cannot run without travel requirements."""

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
    }

    with pytest.raises(ValueError, match="Travel request is missing"):
        research_node(state)


def test_research_node_preserves_existing_state():
    """Verify that existing results, agents, and logs are preserved."""

    mock_result = ResearchResult(
        destination="Kyoto, Japan",
        overview="A historic cultural destination.",
        attractions=["Kinkaku-ji"],
        sources=["https://www.japan.travel/"],
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": mock_result
    }

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "travel_request": {"destination": "Kyoto, Japan"},
        "research_results": [{"destination": "Tokyo, Japan"}],
        "completed_agents": ["supervisor"],
        "execution_log": [
            {"agent": "supervisor", "decision": "research"}
        ],
    }

    with patch(
        "voyageai.agents.research.create_research_agent",
        return_value=mock_agent,
    ):
        result = research_node(state)

    assert len(result["research_results"]) == 2
    assert result["research_results"][0]["destination"] == "Tokyo, Japan"
    assert result["completed_agents"] == ["supervisor", "research"]
    assert len(result["execution_log"]) == 2
    assert result["execution_log"][0]["agent"] == "supervisor"

def test_get_research_tools_initializes_tavily():
    """Verify that Tavily is initialized with the configured API key."""

    mock_settings = MagicMock()
    mock_settings.tavily_api_key = "test-tavily-key"

    with (
        patch(
            "voyageai.agents.research.get_settings",
            return_value=mock_settings,
        ),
        patch(
            "voyageai.agents.research.TavilySearchAPIWrapper"
        ) as mock_wrapper,
        patch(
            "voyageai.agents.research.TavilySearch"
        ) as mock_search,
    ):
        tools = get_research_tools()

    mock_wrapper.assert_called_once_with(
        tavily_api_key="test-tavily-key"
    )

    mock_search.assert_called_once_with(
        api_wrapper=mock_wrapper.return_value,
        max_results=5,
        topic="general",
    )

    assert tools == [mock_search.return_value]


def test_get_research_tools_rejects_missing_api_key():
    """Verify that Tavily initialization fails without an API key."""

    mock_settings = MagicMock()
    mock_settings.tavily_api_key = None

    with patch(
        "voyageai.agents.research.get_settings",
        return_value=mock_settings,
    ):
        with pytest.raises(
            ValueError,
            match="TAVILY_API_KEY is missing",
        ):
            get_research_tools()

def test_extract_research_sources_from_tavily_messages():
    """Verify that actual Tavily source URLs are extracted uniquely."""

    import json

    tavily_output = {
        "query": "Kyoto attractions",
        "results": [
            {"url": "https://example.com/kyoto"},
            {"url": "https://example.com/temples"},
            {"url": "https://example.com/kyoto"},
        ],
    }

    messages = [
        ToolMessage(
            content=json.dumps(tavily_output),
            tool_call_id="call_1",
            name="tavily_search",
        )
    ]

    sources = extract_research_sources(messages)

    assert sources == [
        "https://example.com/kyoto",
        "https://example.com/temples",
    ]


def test_research_node_uses_actual_tavily_sources():
    """Verify that research_node stores URLs returned by Tavily."""

    import json

    from langchain_core.messages import ToolMessage

    mock_result = ResearchResult(
        destination="Kyoto, Japan",
        overview="A historic cultural destination.",
        attractions=["Kinkaku-ji"],
        sources=["https://invented-source.com"],
    )

    tavily_message = ToolMessage(
        content=json.dumps({
            "results": [
                {"url": "https://www.japan.travel/"},
                {"url": "https://www.kyoto.travel/"},
            ]
        }),
        tool_call_id="call_1",
        name="tavily_search",
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": mock_result,
        "messages": [tavily_message],
    }

    state = {
        "travel_request": {"destination": "Kyoto, Japan"},
    }

    with patch(
        "voyageai.agents.research.create_research_agent",
        return_value=mock_agent,
    ):
        result = research_node(state)

    assert result["research_results"][0]["sources"] == [
        "https://www.japan.travel/",
        "https://www.kyoto.travel/",
    ]
