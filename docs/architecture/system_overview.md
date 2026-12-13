
# VoyageAI — System Overview

## 1. Project Introduction

VoyageAI is an Agentic AI-powered Travel Planning and Optimization System designed to assist users in researching destinations, creating personalized travel itineraries, estimating travel expenses, and reviewing travel plans.

Unlike a conventional chatbot that responds to individual prompts, VoyageAI uses multiple specialized AI agents coordinated by a Supervisor Agent.

The system uses LangGraph to orchestrate agent execution, manage shared workflow state, make routing decisions, and support human interaction during workflow execution.

## 2. Project Objectives

The primary objectives of VoyageAI are:

- Understand users' travel requirements and preferences.
- Research relevant destinations and travel information.
- Generate personalized day-wise travel itineraries.
- Estimate travel expenses and compare them against the user's budget.
- Independently evaluate the generated travel plan.
- Identify issues and coordinate revisions when necessary.
- Request user clarification or approval when required.
- Maintain workflow progress through persistent checkpoints.

## 3. High-Level System Architecture

VoyageAI follows a modular monolithic architecture.

Its major components include:

### 3.1 User Interface

The user interface will be developed using Streamlit.

It will allow users to submit travel requirements, view destination research, review itineraries and budgets, and respond to clarification or approval requests.

### 3.2 API Layer

FastAPI will expose REST endpoints for communication between the frontend and backend.

The Streamlit frontend will communicate with the backend through these APIs.

### 3.3 Agent Layer

The agent layer contains five specialized agents:

1. Supervisor Agent
2. Research Agent
3. Itinerary Agent
4. Budget Agent
5. Review Agent

Each agent has a specific responsibility and contributes to the overall travel-planning workflow.

### 3.4 Workflow Orchestration Layer

LangGraph manages the execution and coordination of the five agents.

It provides:

- Shared workflow state.
- Conditional routing.
- Dynamic agent delegation.
- Workflow execution control.
- Human-in-the-loop interactions.
- Persistent execution checkpoints.

### 3.5 Data and Persistence Layer

SQLAlchemy manages database interactions.

The repository and service layers separate database operations from application business logic.

LangGraph checkpoint persistence stores workflow execution state so that interrupted workflows can be resumed.

### 3.6 External Integration Layer

External providers and APIs will supply travel-related information, such as:

- Destination and attraction information.
- Flight and accommodation information.
- Maps and route information.
- Weather information.
- Currency exchange rates.

Provider integrations will be developed through a modular adapter approach.

## 4. The Five Specialized Agents

### 4.1 Supervisor Agent

The Supervisor Agent is the central coordinator of VoyageAI.

Responsibilities:

- Understand the user's travel requirements.
- Determine which tasks need to be performed.
- Create and manage the delegation plan.
- Select the appropriate specialist agent.
- Make conditional routing decisions.
- Handle missing information and clarification requests.
- Coordinate revisions based on Review Agent feedback.
- Determine when the workflow can be completed.

The Supervisor does not perform every specialist task itself. Instead, it delegates work to the appropriate agents.

### 4.2 Research Agent

The Research Agent gathers relevant travel information.

Responsibilities:

- Research destinations.
- Identify attractions and experiences.
- Explore accommodation options.
- Explore transportation options.
- Gather supporting information and sources.
- Provide research findings to downstream agents.

### 4.3 Itinerary Agent

The Itinerary Agent creates personalized travel schedules.

Responsibilities:

- Consume user requirements and research findings.
- Generate day-wise travel plans.
- Organize activities by location and travel day.
- Suggest accommodation and transportation.
- Estimate daily travel expenses.

### 4.4 Budget Agent

The Budget Agent estimates and evaluates travel expenses.

Responsibilities:

- Analyze accommodation expenses.
- Estimate transportation expenses.
- Estimate food and activity expenses.
- Calculate total estimated travel costs.
- Compare estimated expenses against the user's budget.
- Identify budget overruns and remaining budget.

Python-based calculation tools are used for deterministic arithmetic rather than relying on the LLM to perform financial calculations.

### 4.5 Review Agent

The Review Agent independently evaluates the proposed travel plan.

Responsibilities:

- Check whether the plan satisfies user requirements.
- Evaluate itinerary feasibility.
- Review budget compliance.
- Identify inconsistencies and missing information.
- Provide feedback and recommendations.
- Approve the plan or request revisions.

## 5. High-Level Workflow

The workflow follows a Supervisor-led execution model.

1. The user submits travel requirements.
2. The Supervisor analyzes the requirements.
3. The Supervisor delegates research tasks.
4. The Research Agent gathers travel information.
5. The Supervisor delegates itinerary creation.
6. The Itinerary Agent generates a day-wise travel plan.
7. The Supervisor delegates budget estimation.
8. The Budget Agent calculates and evaluates expenses.
9. The Supervisor delegates the completed plan for review.
10. The Review Agent evaluates the proposed plan.
11. If revisions are required, the Supervisor routes the workflow back to the relevant specialist agent, subject to the configured revision limit.
12. If the plan is approved, the Supervisor can request user approval when required.
13. The workflow completes after the required approval conditions are satisfied.

If clarification is needed, the workflow can pause and wait for user input before continuing.

## 6. Shared Workflow State

The agents communicate through a shared LangGraph state.

The state maintains information such as:

- Travel request information.
- Research findings.
- Generated itinerary.
- Budget breakdown.
- Review feedback.
- Delegation plan.
- Current task.
- Next agent.
- Completed agents.
- Review attempt count.
- User clarification and approval status.
- Execution logs.
- Workflow status.

This shared state allows agents to consume information produced by previous agents without requiring each agent to maintain a separate conversation.

## 7. Human-in-the-Loop

VoyageAI supports human interaction during workflow execution.

The workflow can pause when:

- Additional travel information is required.
- The proposed travel plan needs user approval.
- Automatic revision attempts have been exhausted.
- The user needs to decide how to proceed after rejecting a proposed plan.

LangGraph interrupts and persistent checkpoints support pausing and resuming execution.

## 8. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Agent Orchestration | LangGraph |
| LLM Integration | OpenAI API |
| Agent Framework | LangChain |
| Backend | FastAPI |
| Frontend | Streamlit |
| Data Validation | Pydantic |
| Database ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Workflow Persistence | LangGraph Checkpointing |
| External Research | Tavily |
| Testing | Pytest |
| Code Quality | Ruff |
| Observability | LangSmith |
| Containerization | Docker |
| Deployment | Render |

## 9. Current Implementation Status

The project is being developed incrementally.

The following capabilities have already been implemented and tested:

- Five specialized agent modules.
- Shared LangGraph workflow state.
- Supervisor-driven conditional routing.
- Structured agent outputs using Pydantic.
- Budget calculation tools.
- Independent review workflow.
- Bounded revision handling.
- Human-in-the-loop clarification and approval.
- Persistent workflow checkpointing.
- Database models, repositories, and service layer.
- Unit and integration tests.

The frontend, complete REST API, and external travel-provider integrations are separate development areas.

## 10. Design Philosophy

VoyageAI follows these architectural principles:

- Agent-first design rather than a conventional sequential chatbot.
- Clear separation of responsibilities between specialized agents.
- Supervisor-led dynamic orchestration.
- Shared state for inter-agent communication.
- Structured outputs for predictable data exchange.
- Deterministic Python calculations for budget arithmetic.
- Independent review before final completion.
- Bounded corrective loops to prevent uncontrolled execution.
- Human oversight for important decisions.
- Modular design that supports future provider integrations.
