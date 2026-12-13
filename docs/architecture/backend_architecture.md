
# VoyageAI — Backend Architecture

## 1. Overview

VoyageAI uses FastAPI as its backend framework.

The backend acts as the communication layer between the Streamlit frontend, application services, database, and LangGraph agent workflow.

The backend is responsible for receiving user requests, validating input, managing travel requests, initiating agent workflows, and returning results.

The backend follows a layered architecture to separate API handling, business logic, database operations, and workflow orchestration.

## 2. Backend Responsibilities

The FastAPI backend is responsible for:

- Exposing REST API endpoints.
- Validating incoming requests.
- Managing travel-request operations.
- Initiating agent workflows.
- Retrieving workflow status and results.
- Handling user clarification and approval responses.
- Coordinating database and workflow operations.
- Returning structured API responses.

## 3. Backend Technology Stack

| Component | Technology |
|---|---|
| Backend Framework | FastAPI |
| Programming Language | Python |
| Request and Response Validation | Pydantic |
| Database ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Agent Orchestration | LangGraph |
| LLM Integration | LangChain and OpenAI API |
| Workflow Persistence | LangGraph Checkpointing |
| Testing | Pytest |

## 4. Layered Backend Architecture

The backend is organized into the following logical layers.

### 4.1 API Layer

The API layer exposes REST endpoints through FastAPI.

Its responsibilities include:

- Accepting HTTP requests.
- Validating request payloads.
- Calling application services.
- Returning HTTP responses.
- Handling API-level errors.

The API layer should not contain complex agent orchestration or direct database queries.

### 4.2 Service Layer

The service layer contains application-level business logic.

It coordinates operations such as:

- Creating travel requests.
- Retrieving travel requests.
- Updating travel requests.
- Deleting travel requests.
- Initiating travel-planning workflows.
- Processing user responses.
- Retrieving workflow results.

Services communicate with repositories and workflow-management components.

### 4.3 Repository Layer

The repository layer manages database operations through SQLAlchemy.

It provides reusable CRUD operations and isolates database access from API endpoints.

### 4.4 Workflow Management Layer

The workflow management layer is responsible for interacting with the compiled LangGraph workflow.

Its responsibilities include:

- Creating workflow execution instances.
- Starting graph execution.
- Maintaining workflow thread identifiers.
- Resuming interrupted workflows.
- Retrieving execution state.
- Managing workflow lifecycle operations.

### 4.5 Agent Layer

The agent layer contains the five specialized agents.

The backend does not need to implement their reasoning independently. Instead, it invokes the LangGraph workflow, which coordinates their execution.

## 5. Frontend-to-Backend Communication

VoyageAI uses Streamlit as its frontend and FastAPI as its backend.

The Streamlit frontend communicates exclusively through REST APIs.

The frontend should not directly invoke LangGraph agents or access the application database.

This separation keeps the frontend independent of backend implementation details.

## 6. High-Level Backend Request Flow

```mermaid
flowchart TD
    A[Streamlit Frontend] -->|HTTP Request| B[FastAPI Endpoint]
    B --> C[Request Validation]
    C --> D[Service Layer]

    D --> E[Repository Layer]
    E --> F[(Application Database)]

    D --> G[Workflow Manager]
    G --> H[LangGraph Workflow]
    H --> I[Five Specialized Agents]
    I --> H

    H --> G
    G --> D
    D --> B
    B -->|HTTP Response| A
```

## 7. Planned REST API Responsibilities

The backend will expose endpoints for the following operations.

| API Operation | Responsibility |
|---|---|
| Travel request creation | Create a new travel request |
| Travel request retrieval | Retrieve a saved travel request |
| Travel request listing | Retrieve available travel requests |
| Travel request update | Modify travel requirements |
| Travel request deletion | Delete a travel request |
| Workflow initiation | Start agentic travel planning |
| Workflow status | Retrieve current execution status |
| Workflow result | Retrieve generated travel-plan outputs |
| User clarification | Submit additional travel information |
| User approval | Approve or reject a proposed plan |

The exact endpoint paths and HTTP methods will be defined during API implementation.

## 8. Workflow API Integration

The FastAPI backend communicates with the Workflow Manager to execute LangGraph workflows.

A workflow execution is associated with a unique thread identifier.

The identifier allows the application to distinguish one workflow execution from another and resume the appropriate execution after an interruption.

The backend will use the Workflow Manager to:

- Start a workflow.
- Retrieve its current state.
- Detect user-input requirements.
- Resume an interrupted workflow.
- Retrieve the final result.

## 9. Error Handling

The backend should provide controlled error responses.

Important cases include:

- Invalid request data.
- Travel request not found.
- Missing configuration.
- Workflow execution failure.
- Invalid user response.
- Invalid workflow transition.
- Database operation failure.

FastAPI exception handlers and service-level error handling will help maintain consistent API behaviour.

## 10. Security Considerations

The backend will provide the central security boundary for VoyageAI.

Planned security capabilities include:

- Authentication and authorization.
- JWT-based authentication.
- Input validation.
- Secure environment-variable management.
- Protection of user-specific travel requests.
- Controlled access to workflow results.
- Validation of user approval and clarification actions.

Sensitive API keys must remain in the backend environment and must never be exposed through the frontend.

## 11. Architectural Benefits

The backend architecture provides:

- Clear separation of frontend and backend responsibilities.
- Independent API and agent development.
- Reusable service operations.
- Centralized workflow execution management.
- Easier testing.
- Controlled access to application data.
- A foundation for future authentication and deployment.

## 12. Current Implementation Scope

The project currently includes:

- FastAPI as a selected backend technology.
- Travel-request Pydantic schemas.
- Database connection and models.
- Repository and service layers.
- LangGraph workflow implementation.
- Workflow Manager.
- Workflow checkpoint persistence.

The complete REST API and Streamlit-to-FastAPI integration are planned implementation areas.
