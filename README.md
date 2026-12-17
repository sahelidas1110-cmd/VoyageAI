# VoyageAI — Agentic AI-Powered Travel Planning System

## Overview

VoyageAI is an AI-powered travel planning application that uses a multi-agent architecture to help users research destinations, search for flights, generate personalized day-wise itineraries, estimate travel expenses, and review their travel plans.

Built with LangGraph, VoyageAI uses five collaborating agents: Supervisor, Research, Itinerary, Budget, and Review. The agents coordinate through a shared workflow state, enabling them to exchange information, track execution progress, and build upon the outputs of previous agents.

LangGraph checkpointing provides workflow state persistence, supporting the continuation of interrupted workflows and human-in-the-loop interactions.

The application features a Streamlit frontend backed by a FastAPI service and is deployed publicly on Render.

**Live Demo:** https://voyageai-frontend-wx30.onrender.com

**API Health:** https://voyageai-api.onrender.com/api/v1/health

## Core Features

- **Destination Research:** Research destinations and discover relevant attractions and travel experiences based on user preferences.
- **Flight Search and Selection:** Search available flight options and select flights for the travel plan.
- **Personalized Itinerary Generation:** Generate day-wise travel itineraries based on destination, travel dates, and user preferences.
- **Budget Estimation:** Calculate estimated travel expenses across itinerary categories and include selected flight costs.
- **Independent Plan Review:** Evaluate generated itineraries for quality, feasibility, and alignment with travel requirements.
- **Iterative Refinement:** Allow the agents to revise travel plans based on review feedback through bounded refinement cycles.
- **Human-in-the-Loop Interaction:** Support user clarification and approval during workflow execution.

## Multi-Agent Architecture

VoyageAI follows a Supervisor-led hierarchical multi-agent architecture orchestrated using LangGraph.

The system consists of five agents:

1. **Supervisor Agent:** Analyzes the travel request, dynamically plans tasks, delegates work to specialist agents, and controls workflow execution.
2. **Research Agent:** Collects destination and travel-related information using external tools.
3. **Itinerary Agent:** Generates personalized, day-wise travel itineraries using research results and user preferences.
4. **Budget Agent:** Calculates estimated travel expenses using deterministic Python calculations.
5. **Review Agent:** Independently evaluates the generated travel plan and provides structured feedback for approval or revision.

### Agent Collaboration

The Supervisor coordinates the agents through a shared `VoyageAIState`. Each agent reads the relevant information from the shared state and updates it with its outputs.

Conditional routing determines the next agent based on the current workflow state and Supervisor decisions. The Review Agent can trigger bounded refinement cycles when revisions are required.

LangGraph checkpointing supports workflow state persistence and interruption/resumption for human-in-the-loop interactions.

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
| Flight Search | SerpApi (Google Flights) |
| Destination Research | Tavily, Google Places |
| Route and Distance Information | Google Maps Routes API |
| Agent Observability | LangSmith |
| Testing | Pytest |
| Code Quality | Ruff |
| Containerization | Docker, Docker Compose |
| Deployment | Render |

## Project Structure

```text
VoyageAI/
│
├── src/
│   └── voyageai/
│       ├── agents/              # Supervisor and specialist agents
│       ├── api/                 # FastAPI application and routes
│       ├── core/                # Application configuration
│       ├── database/            # Database models and repositories
│       ├── graph/               # LangGraph workflow and state management
│       ├── integrations/        # External API integrations
│       │   ├── google_maps/     # Google Maps Routes API
│       │   └── serpapi/         # SerpApi Google Flights integration
│       ├── schemas/             # Pydantic schemas
│       ├── services/            # Application services
│       ├── tools/               # Agent tools
│       └── utils/               # Utility functions
│
├── frontend/                    # Streamlit user interface
├── migrations/                  # Database migration scripts
├── prompts/                     # Agent prompt templates
├── tests/                       # Automated test suite
├── docs/                        # Architecture and technical documentation
├── data/                        # Application data
│
├── .env.example                 # Environment variable template
├── alembic.ini                  # Alembic configuration
├── docker-compose.yml           # Docker Compose configuration
├── Dockerfile                   # Container build configuration
├── pyproject.toml               # Project metadata and dependencies
└── README.md                    # Project documentation
```

## Deployment

VoyageAI is containerized using Docker and Docker Compose and deployed publicly on Render.

The application uses two separate Render services:

- **Frontend:** Streamlit application.
- **Backend:** FastAPI service.

Docker Compose is also provided for running the application locally.

### Live Application

- **Frontend:** https://voyageai-frontend-wx30.onrender.com
- **Backend API:** https://voyageai-api.onrender.com
- **API Documentation:** https://voyageai-api.onrender.com/docs

> **Note:** The public demo runs on Render's free tier. SQLite data stored on the instance's filesystem is ephemeral and may not persist across service restarts, spin-downs, or redeployments.

## Setup and Running Locally

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- API keys for the external services used by the application

### 1. Clone the Repository

```bash
git clone https://github.com/sahelidas1110-cmd/VoyageAI.git
cd VoyageAI
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Configure Environment Variables

Create a `.env` file from the provided example:

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

Add the required API keys and configuration values to your `.env` file.

### 4. Apply Database Migrations

```bash
uv run alembic upgrade head
```

### 5. Start the Backend

Open a terminal and run:

```bash
uv run uvicorn voyageai.api.main:app --reload
```

The FastAPI backend will be available at:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

### 6. Start the Frontend

Open another terminal and run:

```bash
uv run streamlit run frontend/app.py
```

The Streamlit application will be available at:

`http://localhost:8501`

## Testing

VoyageAI uses **Pytest** for automated testing across its application components, including agent behavior, workflow orchestration, API endpoints, and business logic.

Run the complete test suite:

```bash
uv run pytest
```

For detailed test output:

```bash
uv run pytest -v
```

The project includes unit and integration tests to validate individual components and end-to-end agent workflow behavior.

## Documentation

Detailed technical documentation is available in the [`docs/`](docs/) directory.

### Architecture

- [System Overview](docs/architecture/system_overview.md)
- [System Architecture](docs/architecture/system_architecture.md)
- [Agent Architecture](docs/architecture/agent_architecture.md)
- [Specialist Agents](docs/architecture/specialist_agents.md)

### Workflow and State Management

- [Agent Workflow](docs/architecture/agent_workflow.md)
- [Workflow Architecture](docs/architecture/workflow_architecture.md)
- [Supervisor Architecture](docs/architecture/supervisor_architecture.md)
- [State Management](docs/architecture/state_management.md)

### Backend and Database

- [Backend Architecture](docs/architecture/backend_architecture.md)
- [Database Architecture](docs/architecture/database_architecture.md)
- [Repository and Service Architecture](docs/backend/repository_service_architecture.md)

## Screenshots

The following screenshots showcase the key features and user experience of VoyageAI.

### 1. Travel Request Interface

Users provide their travel preferences, destination, travel dates, budget, and other requirements to initiate the planning workflow.

![VoyageAI Travel Request Interface](docs/images/travel-request.png)

### 2. Flight Search and Selection

Users can search for available flight options and select flights for their travel plan.

![VoyageAI Flight Search and Selection](docs/images/flight-search.png)

### 3. Generated Travel Itinerary

The Itinerary Agent generates a personalized, day-wise travel plan based on the user's requirements and research results.

![VoyageAI Generated Travel Itinerary](docs/images/generated-itinerary.png)

### 4. Budget Breakdown

The Budget Agent calculates estimated travel expenses across different categories and incorporates the selected flight cost.

![VoyageAI Budget Breakdown](docs/images/budget-breakdown.png)

### 5. Review Agent Output

The Review Agent independently evaluates the generated travel plan for quality, budget compliance, and itinerary feasibility. It provides structured feedback, identifies potential issues, and suggests actionable recommendations to improve the travel plan.

![VoyageAI Review Agent Output](docs/images/review-agent.png)

## Project Limitations

- **Database Persistence:** The public Render demo uses SQLite on a free-tier filesystem. Data may not persist across service restarts, spin-downs, or redeployments.
- **External API Dependency:** Flight search, destination research, and route information depend on third-party APIs. Availability, response times, rate limits, and API access can affect workflow execution.
- **Estimated Travel Costs:** Budget calculations are based on available travel information and estimated expenses. Actual costs may vary depending on availability, season, and booking conditions.
- **Information Availability:** The quality and completeness of generated travel plans depend on the information returned by external services and the user's travel requirements.

## Future Scope

- **Persistent Database:** Introduce a persistent production database to support reliable storage of travel plans and workflow history.
- **Enhanced Travel Integrations:** Expand integrations with additional travel, accommodation, weather, and local discovery services.
- **Improved Personalization:** Enhance preference-based destination recommendations and itinerary optimization.
- **Itinerary Sharing:** Introduce controlled itinerary sharing with read-only access and owner-managed permissions.
- **Evaluation and Optimization:** Expand systematic evaluation of agent performance, workflow reliability, and generated travel plan quality.
- **Scalable Workflow Execution:** Introduce asynchronous workflow execution, background workers, and task queues to handle long-running travel workflows independently of API requests, improve resource utilization, and support multiple concurrent users.

## Acknowledgements

VoyageAI is built using the LangGraph ecosystem and integrates external services for travel research, flight search, and route information.

Thanks to the developers and maintainers of the open-source libraries and services that make this project possible.