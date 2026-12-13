
# VoyageAI — Supervisor Agent Architecture

## 1. Overview

The Supervisor Agent is the central orchestration component of VoyageAI.

It coordinates the Research, Itinerary, Budget, and Review Agents.

Instead of following a fixed sequence of execution, the Supervisor evaluates the current workflow state and determines which agent should execute next.

The Supervisor uses an LLM with structured output to generate routing and delegation decisions.

## 2. Responsibilities

The Supervisor is responsible for:

- Understanding the current travel-planning requirements.
- Evaluating the current workflow state.
- Determining which tasks need to be performed.
- Delegating tasks to specialist agents.
- Selecting the next agent through conditional routing.
- Handling clarification requests.
- Managing user approval requests.
- Coordinating corrective revisions.
- Enforcing the maximum review-attempt limit.
- Determining when workflow completion is permitted.

## 3. Supervisor Decision Model

The Supervisor produces a structured decision using the `SupervisorDecision` Pydantic schema.

The decision contains:

| Field | Description |
|---|---|
| next_agent | Agent or workflow route to execute next |
| reasoning | Explanation for the routing decision |
| task_description | Instructions for the selected agent |
| requires_user_input | Indicates whether user input is needed |
| requires_user_approval | Indicates whether approval is needed |
| clarification_questions | Questions to ask the user |
| revision_target | Specialist agent selected for revision |

Supported `next_agent` values:

- research
- itinerary
- budget
- review
- finish
- ask_user

Structured output helps keep Supervisor decisions predictable and compatible with workflow routing.

## 4. Supervisor Execution Cycle

The Supervisor operates in a repeated decision-making cycle.

1. Receive the current shared workflow state.
2. Evaluate the travel request and completed agent outputs.
3. Identify the next required task.
4. Generate a structured SupervisorDecision.
5. Update workflow-control fields.
6. Allow LangGraph to route execution to the selected node.
7. Receive the updated state after that node executes.
8. Evaluate the updated state and decide what happens next.

This cycle continues until the workflow needs user interaction or reaches a valid completion route.

## 5. Dynamic Agent Delegation

The Supervisor determines which specialist agent should receive a task.

Examples:

| Situation | Supervisor Decision |
|---|---|
| Destination information is missing | Delegate to Research |
| Research is complete but no itinerary exists | Delegate to Itinerary |
| Itinerary exists but expenses are not estimated | Delegate to Budget |
| Required outputs are available | Delegate to Review |
| Review identifies itinerary issues | Delegate to Itinerary |
| Review identifies research gaps | Delegate to Research |
| Review identifies budget issues | Delegate to Budget |
| Additional user information is required | Route to Ask User |
| Review and approval conditions are satisfied | Finish |

The Supervisor can select a corrective agent based on review findings instead of automatically restarting every stage.

## 6. Conditional Routing

LangGraph conditional edges use the Supervisor's `next_agent` decision.

The routing function validates the selected route and returns the corresponding graph node.

This separates decision-making from workflow execution:

- The Supervisor decides what should happen.
- The routing function determines where execution should go.
- LangGraph executes the selected node.

## 7. Review and Revision Management

The Review Agent evaluates the generated travel plan.

If the review requires revisions, the Supervisor determines:

- Which issues need correction.
- Which specialist agent should address them.
- Whether another automatic revision is permitted.

VoyageAI uses a bounded revision mechanism.

The current configuration allows a maximum of two automatic review attempts.

If the limit is reached without resolving the review issues, the Supervisor requests user input rather than continuing indefinitely.

## 8. Handling User Rejection

User rejection is treated separately from automatic review feedback.

When the user rejects a proposed plan:

1. The workflow records the rejected approval status.
2. The Supervisor routes execution to the Ask User node.
3. The user is asked what changes are required.
4. The user's feedback is stored in the shared state.
5. The Supervisor interprets the new requirements.
6. Only the affected specialist tasks are delegated where possible.
7. The updated plan is submitted for independent review again.

A previously rejected plan is never treated as approved merely because revisions were requested.

## 9. Workflow Completion Rules

The Supervisor must enforce completion conditions.

The workflow must not finish when:

- The Review Agent has not approved the plan.
- User approval is still pending.
- The user has rejected the plan.

The finish route is permitted only when the review is approved and any required user approval conditions have been satisfied.

## 10. Error and Execution Controls

The Supervisor architecture includes:

- Structured decision validation.
- Validated routing destinations.
- Bounded automatic revision attempts.
- Explicit approval-state management.
- Workflow status updates.
- Execution logging.
- Protection against invalid completion decisions.

These controls help prevent uncontrolled execution and invalid workflow transitions.

## 11. Architectural Benefits

The Supervisor-based approach provides:

- Dynamic task delegation.
- Centralized workflow coordination.
- Conditional agent execution.
- Context-aware routing decisions.
- Targeted corrective revisions.
- Human-in-the-loop support.
- Controlled workflow completion.
- Separation between orchestration and specialist execution.

## 12. Current Implementation Scope

The current implementation includes:

- LLM-based Supervisor decision-making.
- Structured SupervisorDecision output.
- LangGraph conditional routing.
- Specialist-agent delegation.
- Clarification and approval handling.
- Rejection and post-rejection feedback handling.
- Maximum automatic revision-attempt enforcement.
- Completion-condition validation.
- Supervisor execution logging.

The Supervisor is the orchestration authority, while specialist agents remain responsible for their respective domains.
