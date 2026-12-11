# VoyageAI — System Architecture

## 1. Architectural Overview

VoyageAI follows a **modular monolithic architecture** with a multi-agent workflow orchestrated by LangGraph.

The application is divided into four major layers:

1. **Presentation Layer:** Streamlit provides the user interface for submitting travel requirements, reviewing recommendations, and interacting with generated itineraries.
2. **API Layer:** FastAPI exposes application endpoints and manages communication between the frontend and backend.
3. **Agent Orchestration Layer:** LangGraph coordinates the Supervisor, Research, Itinerary, Budget, and Review agents.
4. **Data and Integration Layer:** SQLite stores application data, while external tools and services provide travel-related information.

The initial implementation runs as a single application deployment rather than a distributed microservices architecture.

## 2. High-Level Architecture

```mermaid
flowchart TD
    U[Traveler] --> UI[Streamlit Frontend]
    UI --> API[FastAPI Backend]

    API --> ORCH[LangGraph Orchestration]

    ORCH --> SUP[Supervisor Agent]
    SUP --> RES[Research Agent]
    SUP --> ITI[Itinerary Agent]
    SUP --> BUD[Budget Agent]
    SUP --> REV[Review Agent]

    RES --> TOOLS[External Travel Tools]
    ITI --> TOOLS
    BUD --> CALC[Python Cost Calculation]
    REV --> SUP

    ORCH --> DB[(SQLite Database)]
    API --> DB

    ORCH --> LS[LangSmith Tracing]

    REV --> OUT[Validated Travel Plan]
    OUT --> API
    API --> UI
    UI --> U
```

## 3. Agent Responsibilities

### Supervisor Agent
- Understands the travel request.
- Determines the planning tasks required.
- Delegates tasks to specialist agents.
- Controls conditional routing and execution order.
- Requests clarification or human approval when necessary.
- Manages bounded refinement cycles.

### Research Agent
- Researches destinations and attractions.
- Retrieves relevant accommodation and transportation information.
- Uses external tools to gather travel-related evidence.
- Returns structured research results.

### Itinerary Agent
- Creates day-wise travel schedules.
- Organizes attractions and activities geographically.
- Considers travel time and practical scheduling constraints.
- Revises itineraries using feedback from other agents.

### Budget Agent
- Estimates transportation, accommodation, food, activity, and other costs.
- Uses deterministic Python calculations for arithmetic.
- Compares estimated expenses with the travel budget.
- Identifies possible cost-saving opportunities.

### Review Agent
- Independently evaluates the proposed travel plan.
- Checks requirement alignment, feasibility, geographical efficiency, and budget consistency.
- Produces structured feedback.
- Recommends approval or bounded refinement.

## 4. Agent Communication

Agents communicate through a shared, structured workflow state managed by LangGraph.

The shared state carries information such as:

- Original travel requirements.
- Clarification responses.
- Planning tasks and execution status.
- Research findings.
- Draft itinerary.
- Budget estimates.
- Review findings.
- Approval status.
- Final travel plan.

Pydantic models will be used to validate important inputs and agent outputs.

## 5. Agentic Execution Workflow

1. The traveler submits travel requirements.
2. The Supervisor analyzes the request and identifies missing information.
3. If clarification is required, the workflow requests additional input.
4. The Supervisor creates a planning strategy and delegates tasks.
5. The Research Agent gathers relevant travel information.
6. The Itinerary Agent constructs a day-wise plan.
7. The Budget Agent calculates estimated expenses.
8. The Review Agent independently evaluates the plan.
9. The Supervisor decides whether to accept the plan or initiate a bounded refinement cycle.
10. Human approval is requested at designated decision points.
11. The validated travel plan is returned to the frontend and persisted as appropriate.

The workflow may follow different execution paths depending on the travel request, research results, budget constraints, review findings, and approval decisions.

## 6. Persistence and Observability

**SQLite**
- Stores travel requests and generated plans.
- Supports initial application persistence.
- Provides a simple database foundation for development.

**LangGraph Checkpointing**
- Supports workflow state persistence and resumption.
- Enables human-in-the-loop workflows.

**LangSmith**
- Provides agent execution traces.
- Helps inspect tool calls, workflow transitions, and failures.
- Supports debugging and evaluation.

## 7. Error Handling and Reliability

The system will incorporate:

- Bounded retries for recoverable failures.
- Structured error reporting.
- Validation of agent outputs.
- Graceful handling of unavailable external information.
- Partial-result handling where appropriate.
- Bounded review and refinement cycles to prevent indefinite execution.

## 8. Architectural Principles

- Modular and maintainable code organization.
- Genuine specialist-agent collaboration.
- Explicit state management.
- Conditional workflow execution.
- Deterministic calculations for financial arithmetic.
- Structured data contracts.
- Human oversight at important decision points.
- Testability, observability, and explainability.
- Incremental implementation without unnecessary distributed infrastructure.