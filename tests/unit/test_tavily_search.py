import pytest

from voyageai.tools import tavily_search


@pytest.mark.parametrize(
    ("query", "max_results", "expected_error"),
    [
        ("", 5, "Search query cannot be empty."),
        ("   ", 5, "Search query cannot be empty."),
        ("Kyoto attractions", 0, "max_results must be at least 1."),
        ("Kyoto attractions", -1, "max_results must be at least 1."),
        ("Kyoto attractions", 11, "max_results cannot exceed 10."),
        ("Kyoto attractions", 20, "max_results cannot exceed 10."),
    ],
)
def test_search_web_rejects_invalid_inputs(
    query,
    max_results,
    expected_error,
):
    with pytest.raises(ValueError, match=expected_error):
        tavily_search.search_web(query, max_results)


def test_search_research_skips_invalid_results(monkeypatch):
    """Verify that invalid results are skipped while valid ones are retained."""

    mock_response = {
        "results": [
            {
                "title": "Kyoto Attractions",
                "url": "https://example.com/kyoto",
                "content": "Popular attractions in Kyoto.",
                "score": 0.9,
            },
            {
                "title": "Invalid Result",
                "url": "https://example.com/invalid",
                # Missing content and score
            },
        ]
    }

    monkeypatch.setattr(
        tavily_search,
        "search_web",
        lambda query, max_results: mock_response,
    )

    results = tavily_search.search_research("Kyoto attractions")

    assert len(results) == 1
    assert results[0].title == "Kyoto Attractions"


def test_search_research_returns_multiple_valid_results(monkeypatch):
    """Verify that multiple valid results are returned as ResearchResult objects."""

    mock_response = {
        "results": [
            {
                "title": "Kyoto Attractions",
                "url": "https://example.com/kyoto",
                "content": "Popular attractions in Kyoto.",
                "score": 0.9,
            },
            {
                "title": "Kyoto Travel Guide",
                "url": "https://example.com/guide",
                "content": "A guide to visiting Kyoto.",
                "score": 0.85,
            },
        ]
    }

    monkeypatch.setattr(
        tavily_search,
        "search_web",
        lambda query, max_results: mock_response,
    )

    results = tavily_search.search_research("Kyoto attractions")

    assert len(results) == 2
    assert all(isinstance(result, tavily_search.ResearchResult) for result in results)
    assert results[0].title == "Kyoto Attractions"
    assert results[1].title == "Kyoto Travel Guide"


def test_search_web_accepts_maximum_results(monkeypatch):
    """Verify that the maximum allowed result count is accepted."""

    monkeypatch.setattr(
        tavily_search,
        "TavilyClient",
        lambda api_key: type(
            "MockClient",
            (),
            {
                "search": lambda self, **kwargs: {
                    "query": kwargs["query"],
                    "results": [],
                }
            },
        )(),
    )

    response = tavily_search.search_web("Kyoto attractions", max_results=10)

    assert response["results"] == []


def test_search_web_uses_default_max_results(monkeypatch):
    """Verify that the default result limit is passed to Tavily."""

    captured_arguments = {}

    class MockClient:
        def search(self, **kwargs):
            captured_arguments.update(kwargs)
            return {"query": kwargs["query"], "results": []}

    monkeypatch.setattr(
        tavily_search,
        "TavilyClient",
        lambda api_key: MockClient(),
    )

    tavily_search.search_web("Kyoto attractions")

    assert captured_arguments["max_results"] == 5
