
from contextlib import ExitStack

from voyageai.graph.checkpointer import get_checkpointer
from voyageai.graph.workflow import build_workflow


class WorkflowManager:
    """Manage the compiled VoyageAI workflow and its checkpointer."""

    def __init__(self):
        self._stack = ExitStack()

        checkpointer = self._stack.enter_context(
            get_checkpointer()
        )

        self.graph = build_workflow().compile(
            checkpointer=checkpointer
        )

    def close(self):
        """Close the checkpoint database connection."""
        self._stack.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
