
from voyageai.graph.manager import WorkflowManager


def test_workflow_manager_compiles_graph():
    """Test whether the workflow manager compiles the graph."""

    manager = WorkflowManager()

    try:
        assert manager.graph is not None
        assert manager.graph.get_graph()
    finally:
        manager.close()
