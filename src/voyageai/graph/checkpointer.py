
from contextlib import contextmanager

from langgraph.checkpoint.sqlite import SqliteSaver


@contextmanager
def get_checkpointer():
    """Create and manage a SQLite LangGraph checkpointer."""

    with SqliteSaver.from_conn_string(
        "voyageai_checkpoints.db"
    ) as checkpointer:
        yield checkpointer
