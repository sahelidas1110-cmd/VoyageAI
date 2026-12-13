
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from voyageai.database.connection import get_db

from fastapi import Request


DatabaseSession = Annotated[Session, Depends(get_db)]


def get_workflow_manager(request: Request):
    """Retrieve the shared WorkflowManager from application state."""

    return request.app.state.workflow_manager
