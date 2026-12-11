# Repository and Service Layer Architecture

## 1. Purpose and Scope

This document describes the responsibilities, boundaries, and interaction
between the Repository Layer and Service Layer in VoyageAI.

The objective is to maintain a clean separation between database operations
and application-level business logic.

The Repository Layer handles database persistence and retrieval, while
the Service Layer coordinates application operations and applies business
rules.

This separation improves:

- Maintainability
- Testability
- Code reusability
- Separation of concerns
- Future extensibility

## 2. Repository Layer

### 2.1 Responsibility

The Repository Layer is responsible for interacting with the database.

It abstracts database operations from the application logic and provides
a consistent interface for creating, retrieving, updating, and deleting
travel request records.

### 2.2 Implementation

VoyageAI uses:

- SQLAlchemy ORM for database interactions.
- SQLAlchemy Session for transaction management.
- SQLite as the initial database.
- Repository functions for data access operations.

### 2.3 Implemented Operations

The repository currently supports:

| Function | Responsibility |
|---|---|
| create_travel_request | Create and persist a travel request |
| get_travel_request_by_id | Retrieve a request using its ID |
| get_all_travel_requests | Retrieve requests with pagination |
| update_travel_request | Update an existing request |
| delete_travel_request | Delete a request |

### 2.4 Design Principles

- Database operations remain isolated from business logic.
- Repository functions receive database sessions through dependency injection.
- Update operations use an explicit allowlist of permitted fields.
- Missing database records are handled explicitly.
- Database transactions are committed after successful write operations.

## 3. Service Layer

### 3.1 Responsibility

The Service Layer contains application-level business logic.

It acts as an intermediary between the API Layer and Repository Layer,
ensuring that application operations are performed consistently.

### 3.2 Responsibilities

The Service Layer will:

- Accept validated Pydantic schemas.
- Apply application-level business rules.
- Convert validated request data into SQLAlchemy model objects.
- Coordinate repository operations.
- Handle missing database records.
- Return structured application results.
- Keep database implementation details away from API endpoints.

### 3.3 Design Principles

- Services should not contain direct SQL queries.
- Services should delegate persistence operations to repositories.
- Business logic should remain independent of FastAPI.
- Input validation should be handled by Pydantic schemas.
- Services should be independently testable.

## 4. Repository–Service Interaction Flow

The Service Layer coordinates application operations, while the Repository
Layer handles database persistence.

### 4.1 Travel Request Creation Flow

```mermaid
flowchart TD
    A[Incoming Travel Request] --> B[Pydantic Validation]
    B --> C[Travel Request Service]
    C --> D[Convert Pydantic Schema to ORM Model]
    D --> E[Repository Layer]
    E --> F[SQLAlchemy Session]
    F --> G[(SQLite Database)]
    G --> H[Persisted Travel Request]
    H --> I[Service Layer Returns Result]
```

## 5. Error Handling and Transaction Management

### 5.1 Error Handling

The Repository and Service Layers will handle errors according to their
responsibilities.

Repository Layer:
- Return `None` when a requested record does not exist.
- Return `False` when a deletion target does not exist.
- Raise `ValueError` when an update contains unapproved fields.
- Allow unexpected database errors to propagate to the calling layer.

Service Layer:
- Handle missing records appropriately.
- Translate application-level failures into meaningful outcomes.
- Avoid exposing raw database exceptions to API clients.

### 5.2 Transaction Management

The Repository Layer manages database write transactions.

- Create operations commit successfully persisted records.
- Update operations commit successfully modified records.
- Delete operations commit successful deletions.
- Read operations do not explicitly commit transactions.

The Service Layer coordinates application operations without directly
managing SQLAlchemy transactions.

### 5.3 Transaction Boundaries

The Repository Layer currently manages individual database write transactions.

Each create, update, or delete operation commits its changes independently.

For the initial Service Layer implementation, we will retain this approach
to keep transaction management simple.

If a future application operation requires multiple database changes to
succeed or fail together, we will introduce a shared transaction boundary
at the Service Layer.

This will prevent partial persistence when multiple related operations
must be treated as one unit.

## 6. Testing Strategy

The Repository and Service Layers will be tested independently to ensure
correctness and maintainability.

### 6.1 Repository Layer Testing

Repository tests will verify:

- Database record creation and persistence.
- Record retrieval by ID.
- Retrieval of multiple records with pagination.
- Record updates and deletion.
- Handling of nonexistent records.
- Validation of permitted update fields.

Repository integration tests will use an isolated in-memory SQLite database
to avoid modifying the development database.

### 6.2 Service Layer Testing

Service tests will verify:

- Conversion of validated Pydantic schemas into SQLAlchemy models.
- Correct coordination of repository operations.
- Handling of application-level errors.
- Correct mapping of destination information.
- Preservation of travel request data during persistence.

Repository functions will be mocked where appropriate to test service
behavior independently of database implementation.