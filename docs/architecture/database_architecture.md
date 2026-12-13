
# VoyageAI — Database Architecture

## 1. Overview

VoyageAI uses SQLAlchemy as its Object Relational Mapper (ORM) to manage application data.

The database layer is organized using a modular architecture that separates:

- Database connection management.
- Database models.
- Repository operations.
- Application services.
- Database schema migrations.

This separation keeps database operations independent of agent orchestration and application business logic.

## 2. Database Technology

The current development configuration uses:

| Component | Technology |
|---|---|
| Database | SQLite |
| ORM | SQLAlchemy |
| Schema Migrations | Alembic |
| Data Validation | Pydantic |
| Application Layer | Python |

The database connection is configured through the application settings.

The database URL can be changed through environment configuration without changing the repository or service interfaces.

## 3. Database Layer Structure

The database implementation is located in:

`src/voyageai/database/`

The main modules are:

| Module | Responsibility |
|---|---|
| connection.py | Database engine and session management |
| models.py | SQLAlchemy database models |
| repository.py | Database CRUD operations |

Application services are maintained separately under:

`src/voyageai/services/`

This separation allows each layer to have a focused responsibility.

## 4. Database Models

VoyageAI uses relational database models to represent travel-request information.

The current implementation includes:

### 4.1 TravelRequestModel

Represents the main travel request.

It stores the primary information associated with a user's travel-planning request.

### 4.2 TravelDestinationModel

Represents destination information associated with a travel request.

A travel request can be associated with multiple destination records.

The relationship between travel requests and destinations is managed through SQLAlchemy relationships.

## 5. Repository Layer

The repository layer is responsible for interacting directly with the database.

It contains reusable database operations.

The current travel-request repository supports:

- `create_travel_request`
- `get_travel_request_by_id`
- `get_all_travel_requests`
- `update_travel_request`
- `delete_travel_request`

The repository layer does not own agent orchestration or travel-planning business logic.

Its primary responsibility is data access.

## 6. Service Layer

The service layer coordinates application-level operations using the repository layer.

The current service module is:

`src/voyageai/services/travel_request_service.py`

Implemented service operations include:

- `create_travel_request_service`
- `get_travel_request_service`
- `update_travel_request_service`
- `delete_travel_request_service`

The service layer provides an intermediate layer between future API endpoints and direct database operations.

This prevents API routes from becoming tightly coupled to SQLAlchemy queries.

## 7. Database Operation Flow

The application follows this general data-access flow:

```mermaid
flowchart TD
    A[Future API Endpoint] --> B[Service Layer]
    B --> C[Repository Layer]
    C --> D[SQLAlchemy ORM]
    D --> E[(Application Database)]
    E --> D
    D --> C
    C --> B
    B --> A
```

The API endpoint communicates with the service layer.

The service layer invokes repository operations, and the repository uses SQLAlchemy to interact with the database.

## 8. Database Migrations

VoyageAI uses Alembic for database schema version management.

Migrations allow database structure changes to be tracked and applied incrementally.

The current migration history includes:

- `cbcddaa28119_create_travel_requests_table.py`
- `07dbac227e61_normalize_travel_destinations.py`
- `e4bf57957871_expand_travel_request_model.py`

These migrations represent the evolution of the travel-request database schema.

Using migrations avoids relying on manual database changes.

## 9. Application Database vs. LangGraph Checkpoint Database

VoyageAI uses two distinct persistence responsibilities.

### Application Database

Managed through SQLAlchemy.

Its responsibility is to store application-level information such as:

- Travel requests.
- Destination records.
- Other future application entities.

### Workflow Checkpoint Persistence

Managed through LangGraph checkpointing.

Its responsibility is to preserve workflow execution state, including:

- Agent execution progress.
- Shared workflow state.
- Interrupt information.
- Information required to resume an interrupted workflow.

The current development implementation uses SQLite-based LangGraph checkpoint persistence.

These two mechanisms serve different purposes and should not be treated as interchangeable.

## 10. Design Benefits

The database architecture provides:

- Separation of data access and business logic.
- Reusable repository operations.
- Centralized database configuration.
- Version-controlled schema changes.
- Easier unit testing.
- Reduced coupling between API and database implementation.
- Clear separation between application persistence and workflow persistence.

## 11. Current Implementation Scope

The following capabilities have been implemented:

- SQLAlchemy database connection management.
- Travel request database models.
- Destination database model and relationships.
- Repository CRUD operations.
- Travel-request service operations.
- Alembic migration history.
- SQLite application database configuration.
- Separate LangGraph checkpoint persistence.

Future application entities and production database configuration will be introduced as the project evolves.
