
# VoyageAI — Agent Workflow Architecture

## 1. Overview

VoyageAI uses a Supervisor-led multi-agent architecture implemented with LangGraph.

The system consists of five specialized agents:

1. Supervisor Agent
2. Research Agent
3. Itinerary Agent
4. Budget Agent
5. Review Agent

The Supervisor coordinates the workflow and dynamically delegates tasks to specialist agents.

Specialist agents perform their assigned tasks and return their outputs to the shared workflow state. The Supervisor then evaluates the current state and determines the next action.

This architecture allows the system to execute tasks conditionally rather than following a rigid sequence.

## 2. Agent Responsibilities

| Agent | Responsibility | Main Output |
|---|---|---|
| Supervisor | Workflow planning, delegation and routing | SupervisorDecision |
| Research | Destination and travel research | ResearchResult |
| Itinerary | Day-wise travel planning | ItineraryResult |
| Budget | Expense estimation and budget comparison | BudgetBreakdown |
| Review | Independent plan evaluation | ReviewResult |

## 3. Workflow Execution

### Step 1: Workflow Initialization

The workflow starts when a travel request is submitted.

The initial shared state contains:

- Travel request ID.
- Travel requirements.
- Initial workflow status.
- Empty agent output collections.
- Review attempt counter.
- Execution log.
- Approval status.

The workflow begins at the Supervisor Agent.

### Step 2: Supervisor Decision

The Supervisor analyzes the current workflow state and generates a structured decision.

The decision includes:

- Next agent.
- Reasoning.
- Task description.
- Whether user input is required.
- Whether user approval is required.
- Clarification questions.
- Revision target, when applicable.

The SupervisorDecision schema provides a controlled structure for these decisions.

### Step 3: Research Execution

When the Supervisor selects Research, the Research Agent receives the travel requirements and assigned task.

It gathers relevant destination information and returns structured research findings.

The findings are stored in the shared workflow state.

Control then returns to the Supervisor.

### Step 4: Itinerary Generation

When the Supervisor selects Itinerary, the Itinerary Agent consumes:

- Original travel requirements.
- Research findings.
- Current task instructions.

It generates a structured day-wise travel itinerary.

The resulting itinerary is stored in the shared state.

Control returns to the Supervisor.

### Step 5: Budget Estimation

When the Supervisor selects Budget, the Budget Agent consumes:

- Travel requirements.
- Research findings.
- Proposed itinerary.

It estimates expenses and uses Python-based tools for deterministic calculations.

The budget breakdown is stored in the shared state.

Control returns to the Supervisor.

### Step 6: Independent Review

When the Supervisor selects Review, the Review Agent evaluates the available outputs.

It examines:

- Alignment with user requirements.
- Itinerary feasibility.
- Budget compliance.
- Completeness and consistency.

It produces a structured review result.

Control returns to the Supervisor.

### Step 7: Revision Handling

If the Review Agent identifies issues, the Supervisor decides whether revisions are required.

The Supervisor can delegate corrective work to Research, Itinerary, or Budget, depending on the review findings.

After the relevant agent completes its revision, the workflow returns to the Supervisor and eventually sends the updated plan for another review.

Automatic revisions are bounded by a configured maximum attempt count.

### Step 8: User Interaction

The workflow can pause when additional information or user approval is needed.

LangGraph interrupts execution and stores the workflow checkpoint.

After the user responds, execution can resume from the saved checkpoint.

A rejected plan can be returned for user-directed changes rather than being treated as approved.

### Step 9: Workflow Completion

The Supervisor can select the finish route only when the Review Agent has approved the plan and any required user approval conditions have been satisfied.

The workflow status is then updated to completed.

## 4. Workflow Diagram

```mermaid
flowchart TD
    A([Start]) --> B[Initialize Shared State]
    B --> C[Supervisor Agent]

    C --> D{Next Action}

    D -->|Research| E[Research Agent]
    D -->|Itinerary| F[Itinerary Agent]
    D -->|Budget| G[Budget Agent]
    D -->|Review| H[Review Agent]
    D -->|Clarification / Approval| I[Ask User]
    D -->|Finish| J([End])

    E --> C
    F --> C
    G --> C
    H --> K{Review Outcome}

    K -->|Revision Required| C
    K -->|Approved| C
    K -->|Rejected / Needs Changes| C

    I --> L[Receive User Response]
    L --> C
```

## 5. Conditional Routing

LangGraph conditional edges determine which node executes after the Supervisor.

The routing function reads the `next_agent` field from the shared state.

Supported routes include:

- research
- itinerary
- budget
- review
- ask_user
- finish

This allows the Supervisor to control workflow execution dynamically.

## 6. Shared State and Agent Communication

Agents communicate through the shared `VoyageAIState`.

The state stores:

| State Field | Purpose |
|---|---|
| travel_request | Original user requirements |
| research_results | Research Agent outputs |
| itinerary | Proposed travel itinerary |
| budget_breakdown | Expense estimates |
| review_feedback | Review Agent findings |
| delegation_plan | Planned agent tasks |
| current_task | Current task instructions |
| next_agent | Next execution target |
| completed_agents | Completed specialist agents |
| review_attempts | Number of automatic revision attempts |
| revision_target | Agent selected for corrective work |
| approval_status | User approval status |
| user_response | User-provided response |
| execution_log | Workflow execution history |
| workflow_status | Current workflow lifecycle status |

This shared state acts as the common communication mechanism between agents.

## 7. Human-in-the-Loop and Checkpointing

VoyageAI uses LangGraph interrupts to support user interaction.

When an agent workflow requires user input or approval:

1. The Ask User node triggers an interrupt.
2. The workflow pauses.
3. The checkpoint preserves the execution state.
4. The user provides a response.
5. The workflow resumes using the saved checkpoint.

This allows long-running workflows to continue without restarting the entire planning process.

## 8. Error Handling and Execution Limits

The workflow uses controlled execution mechanisms to avoid uncontrolled agent loops.

Important controls include:

- Maximum automatic review attempts.
- Structured agent outputs.
- Explicit workflow status.
- Execution logging.
- Supervisor-controlled routing.
- Checkpoint-based recovery for interrupted workflows.

## 9. Architectural Benefits

The Supervisor-led architecture provides:

- Separation of responsibilities.
- Flexible task delegation.
- Conditional workflow execution.
- Reusable specialist agents.
- Shared context between agents.
- Independent plan evaluation.
- Controlled revision cycles.
- Human oversight.
- Persistent workflow execution.

## 10. Current Implementation Scope

The current implementation includes the five agent modules, shared state, Supervisor-driven conditional routing, structured outputs, review handling, user interrupts, and checkpoint persistence.

The workflow is tested using unit and integration tests with mocked agent responses.

Live external travel-provider integrations and the complete frontend/API experience remain separate development tasks.
