# VoyageAI — Agentic AI-Powered Travel Planning and Optimization System

## Overview

VoyageAI is an Agentic AI-powered travel planning and optimization system designed to create personalized, practical, and budget-aware travel itineraries.

Unlike a conventional travel chatbot, VoyageAI uses a multi-agent architecture orchestrated with LangGraph. Specialized AI agents collaborate to research destinations, construct itineraries, analyze budgets, and independently review the generated travel plans.

The system supports dynamic task planning, conditional workflows, tool usage, human approval, and iterative refinement.

## Core Objectives

- Discover destinations based on traveler preferences.
- Research attractions, accommodations, transportation, and relevant travel information.
- Generate day-wise personalized itineraries.
- Estimate and optimize travel expenses.
- Evaluate itinerary quality, feasibility, and preference alignment.
- Refine travel plans through agent collaboration and bounded review cycles.
- Allow users to review and approve important planning decisions.

## Multi-Agent Architecture

VoyageAI consists of five specialized agents:

1. **Supervisor Agent:** Coordinates the workflow, plans tasks, delegates responsibilities, and manages conditional execution.
2. **Research Agent:** Collects relevant destination and travel information using external tools.
3. **Itinerary Agent:** Creates practical day-wise travel plans with geographic and scheduling considerations.
4. **Budget Agent:** Calculates estimated expenses and identifies opportunities for budget optimization.
5. **Review Agent:** Independently evaluates the generated plan and provides structured feedback for refinement.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Agent Orchestration | LangGraph |
| LLM Integration | OpenAI API |
| Backend | FastAPI |
| Frontend | Streamlit |
| Data Validation | Pydantic |
| Database | SQLite |
| ORM and Migrations | SQLAlchemy, Alembic |
| Visualization | Plotly, Folium |
| Agent Observability | LangSmith |
| Testing | Pytest, DeepEval |
| Code Quality | Ruff |
| Containerization | Docker |
| Deployment | Render |

## Key Agentic Capabilities

- Dynamic task planning and delegation.
- Conditional routing and shared agent state.
- Tool calling and external information retrieval.
- Human-in-the-loop approval workflows.
- Independent itinerary review and bounded refinement.
- Error handling and graceful partial completion.
- Agent tracing, testing, and evaluation.

## Project Structure

The project follows a modular Python architecture using a `src` layout. Detailed modules and documentation will be added during development.

## Development Status

**Currently under development.**

VoyageAI is being developed incrementally, with emphasis on understanding, reliability, explainability, and interview-ready implementation.

## Future Goals

- Deploy a publicly accessible application.
- Provide an interactive travel-planning experience.
- Support itinerary sharing with controlled read-only access.
- Evaluate agent performance and planning quality systematically.