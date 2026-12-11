# VoyageAI — Workflow Architecture

## 1. Introduction

VoyageAI uses LangGraph to orchestrate the execution of its five specialized agents.

The workflow is designed to support dynamic task delegation, conditional routing, shared state management, human-in-the-loop interactions, and bounded refinement.

Unlike a fixed sequential pipeline, the workflow can change its execution path depending on the travel request, intermediate results, and review decisions.

## 2. Workflow Design

The workflow follows these major stages:

1. Travel request intake.
2. Requirement analysis and clarification.
3. Planning strategy creation.
4. Research and information gathering.
5. Itinerary generation.
6. Budget estimation.
7. Independent quality review.
8. Conditional refinement.
9. Human approval.
10. Final plan generation.

These stages represent the logical planning process. The Supervisor may choose different execution paths depending on the request.

## 3. High-Level Workflow Diagram

```mermaid
flowchart TD
    START([Start]) --> INTAKE[Receive Travel Request]
    INTAKE --> SUP[Supervisor: Analyze Requirements]

    SUP --> CLARIFY{Clarification Required?}

    CLARIFY -->|Yes| HUMAN1[Request User Clarification]
    HUMAN1 --> SUP
    CLARIFY -->|No| PLAN[Create Planning Strategy]

    PLAN --> RESEARCH[Research Agent]
    RESEARCH --> RESEARCH_CHECK{Research Sufficient?}

    RESEARCH_CHECK -->|No| MORE[Additional Research]
    MORE --> RESEARCH
    RESEARCH_CHECK -->|Yes| ITINERARY[Itinerary Agent]

    ITINERARY --> BUDGET[Budget Agent]
    BUDGET --> REVIEW[Review Agent]

    REVIEW --> DECISION{Review Decision}

    DECISION -->|Needs Revision| SUP
    DECISION -->|Needs Human Input| HUMAN2[Request Human Input]
    HUMAN2 --> SUP
    DECISION -->|Approved| APPROVAL{Human Approval Required?}

    APPROVAL -->|Yes| HUMAN3[Request Approval]
    HUMAN3 --> APPROVAL_RESULT{Approved by User?}
    APPROVAL_RESULT -->|No| SUP
    APPROVAL_RESULT -->|Yes| FINAL[Generate Final Plan]

    APPROVAL -->|No| FINAL
    FINAL --> END([End])
```

## 4. Workflow State Management

LangGraph maintains a shared state that carries information throughout the workflow.

The state is expected to include the following categories:

| State Category | Purpose |
|---|---|
| Travel Requirements | Original user request and preferences |
| Clarification Data | Additional information supplied by the traveler |
| Planning Strategy | Tasks and execution decisions |
| Task Status | Delegation and completion tracking |
| Research Results | Destination and travel information |
| Itinerary | Proposed day-wise schedule |
| Budget Analysis | Cost estimates and breakdown |
| Review Findings | Quality assessment and corrective feedback |
| Approval Status | Human decision and approval information |
| Retry Information | Failure and retry tracking |
| Final Plan | Validated travel output |

The exact state schema will be defined using Python TypedDict or another compatible structured state representation when implementation begins.

## 5. Dynamic Task Planning and Delegation

The Supervisor Agent determines which tasks are necessary for a particular request.

For example:

- A user who already knows the destination may not need destination discovery.
- A user requesting destination recommendations needs research before choosing a destination.
- A user with strict budget constraints may require additional cost optimization.
- A user with incomplete travel details may need clarification before planning.

The Supervisor creates and delegates tasks based on the current requirements and workflow state.

This allows VoyageAI to support different planning scenarios without forcing every request through an identical sequence.

## 6. Conditional Routing

Conditional routing determines the next workflow node based on the current state.

Important routing decisions include:

### Clarification Routing

If essential travel details are missing, the workflow pauses for additional user input.

### Research Routing

If research findings are insufficient, the Supervisor can request additional research or report unavailable information.

### Planning Routing

When sufficient information is available, the workflow proceeds to itinerary construction.

### Review Routing

The Review Agent evaluates the generated plan and returns a structured decision.

### Refinement Routing

If the plan requires revision, the Supervisor identifies the relevant specialist and delegates corrective work.

### Completion Routing

Once the required checks and approvals are satisfied, the workflow proceeds to finalization.

## 7. Review and Refinement Loop

The Review Agent provides an independent quality assessment.

Possible outcomes:

- **APPROVED:** The plan satisfies the review criteria.
- **NEEDS_REVISION:** One or more issues require correction.
- **NEEDS_HUMAN_INPUT:** A decision or clarification is required from the traveler.

When revision is necessary:

1. The Review Agent returns structured findings.
2. The Supervisor interprets the findings.
3. The Supervisor assigns corrective tasks to relevant specialist agents.
4. The updated plan is generated.
5. The Review Agent evaluates the revised plan.

The refinement process must have a configurable maximum iteration limit to prevent endless loops.

If the limit is reached, the system should report unresolved issues rather than repeatedly invoking agents.

## 8. Human-in-the-Loop Execution

Human-in-the-loop functionality allows travelers to participate in important decisions.

Potential interaction points include:

- Providing missing travel information.
- Selecting a destination from recommendations.
- Confirming significant budget trade-offs.
- Approving the proposed itinerary.
- Accepting or rejecting suggested modifications.

LangGraph interruption and checkpointing mechanisms will support pausing and resuming the workflow.

The system should preserve the relevant workflow state while waiting for user input.

## 9. Error Handling and Retry Strategy

External APIs and agent executions may fail.

The workflow will distinguish between recoverable and non-recoverable failures.

### Recoverable failures

Examples:
- Temporary external API failures.
- Network timeouts.
- Transient rate limits.

Possible handling:
- Bounded retries.
- Alternative information sources where available.
- Graceful partial completion.

### Non-recoverable failures

Examples:
- Invalid travel requirements.
- Repeatedly invalid structured outputs.
- Missing essential information.
- Unavailable required functionality.

Possible handling:
- Structured error reporting.
- Request clarification where appropriate.
- Stop the affected workflow branch safely.
- Preserve useful partial results when possible.

Retry limits and refinement limits should be tracked separately.

## 10. Checkpointing and Resumption

LangGraph checkpointing will support workflow persistence.

It is especially important for human-in-the-loop execution.

A workflow may be interrupted while waiting for:
- User clarification.
- Destination selection.
- Itinerary approval.
- Budget-related decisions.

Checkpointing allows execution to resume from the saved workflow state instead of restarting the entire planning process.

SQLite will be used initially for application persistence. The checkpoint storage implementation will be selected and configured during development.

## 11. Workflow Observability

LangSmith will be used to inspect:

- Agent execution traces.
- Workflow transitions.
- Tool calls.
- LLM interactions.
- Conditional routing decisions.
- Execution failures.
- Retry and refinement behavior.

This will help identify bottlenecks, debugging issues, and opportunities to improve agent performance.

## 12. Design Principles

- Dynamic orchestration instead of rigid sequential execution.
- Explicit conditional routing.
- Shared structured state.
- Independent quality review.
- Bounded retries and refinement.
- Human oversight at important decision points.
- Resumable workflows.
- Observable and testable agent execution.
- Graceful handling of incomplete information.