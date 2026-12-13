from contextlib import asynccontextmanager

from fastapi import FastAPI

from voyageai.api.routes import router
from voyageai.graph.manager import WorkflowManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application resources during startup and shutdown."""

    workflow_manager = WorkflowManager()
    app.state.workflow_manager = workflow_manager

    try:
        yield
    finally:
        workflow_manager.close()


def create_app() -> FastAPI:
    app = FastAPI(
        title="VoyageAI API",
        description=(
            "Backend API for the Agentic AI-powered "
            "Travel Planning and Optimization System."
        ),
        version="0.1.0",
        lifespan=lifespan,
    )

    app.include_router(router, prefix="/api/v1")

    return app


app = create_app()