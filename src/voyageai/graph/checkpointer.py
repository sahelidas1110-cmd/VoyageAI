
import os
from contextlib import contextmanager

from langgraph.checkpoint.sqlite import SqliteSaver


@contextmanager
def get_checkpointer():
    """Create and manage a SQLite LangGraph checkpointer."""

    checkpoint_db_path = os.getenv(
        "CHECKPOINT_DB_PATH",
        "voyageai_checkpoints.db",
    )

    with SqliteSaver.from_conn_string(
        checkpoint_db_path
    ) as checkpointer:
        yield checkpointer
