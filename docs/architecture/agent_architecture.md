# VoyageAI — Agent Architecture

## 1. Introduction

VoyageAI uses a multi-agent architecture in which specialized agents collaborate to produce personalized, practical, and budget-aware travel plans.

Each agent has a defined responsibility, but agents do not operate as isolated components. They exchange structured information through a shared workflow state managed by LangGraph.

The Supervisor Agent coordinates the overall planning process, while specialist agents perform their respective tasks.

## 2. Agent Overview

VoyageAI consists of five specialized agents:

| Agent | Primary Responsibility |
|---|---|
| Supervisor Agent | Workflow coordination and decision-making |
| Research Agent | Travel information gathering |
| Itinerary Agent | Day-wise travel planning |
| Budget Agent | Cost estimation and optimization |
| Review Agent | Independent quality assessment |

## 3. Supervisor Agent

### Purpose

The Supervisor Agent acts as the central coordinator of the multi-agent system.

It interprets the travel request, determines what work needs to be performed, delegates tasks, and controls the workflow based on intermediate results.

### Responsibilities

- Analyze the user's travel requirements.
- Identify missing or ambiguous information.
- Determine which specialist agents are required.
- Develop and update the planning strategy.
- Delegate tasks to specialist agents.
- Monitor task completion and workflow state.
- Handle conditional routing.
- Decide whether refinement is required.
- Request human clarification or approval when necessary.
- Control retry and refinement limits.

### Inputs

- Original travel request.
- Traveler preferences.
- Current workflow state.
- Specialist agent outputs.
- Review findings.

### Outputs

- Planning strategy.
- Delegated tasks.
- Workflow routing decisions.
- Clarification or approval requests.
- Final workflow decision.

### Decision-making

The Supervisor does not simply call every agent in a fixed sequence. It evaluates the current state and chooses the next appropriate action.

For example:
- If essential travel information is missing, request clarification.
- If research is incomplete, delegate additional research.
- If the itinerary is ready for costing, invoke the Budget Agent.
- If review identifies problems, delegate corrective work.
- If the plan satisfies the required criteria, proceed towards finalization.

## 4. Research Agent

### Purpose

The Research Agent gathers relevant travel information using external tools and information sources.

Its objective is to provide reliable evidence that supports downstream planning decisions.

### Responsibilities

- Research potential destinations.
- Identify attractions and experiences.
- Gather accommodation information.
- Investigate transportation options.
- Retrieve relevant travel conditions and practical information.
- Organize findings into structured outputs.
- Identify missing, unavailable, or uncertain information.

### Inputs

- Destination or destination-discovery requirements.
- Travel dates or approximate travel period.
- Traveler preferences.
- Budget constraints.
- Research tasks assigned by the Supervisor.

### Outputs

- Destination research.
- Attraction information.
- Accommodation options.
- Transportation findings.
- Estimated prices where available.
- Source references and evidence.
- Research limitations and uncertainties.

### Tool usage

The Research Agent may use external APIs, web search, or other travel-information tools.

It must distinguish verified information from estimates and unavailable information.

## 5. Itinerary Agent

### Purpose

The Itinerary Agent converts travel requirements and research findings into a practical day-wise travel schedule.

### Responsibilities

- Organize attractions and activities by day.
- Consider geographical proximity.
- Account for estimated travel time.
- Balance sightseeing and rest.
- Respect traveler interests and preferred travel pace.
- Consider opening hours and scheduling constraints when reliable information is available.
- Incorporate accommodation and transportation considerations.
- Revise the itinerary using structured feedback.

### Inputs

- Travel requirements.
- Destination research.
- Attraction information.
- Accommodation and transportation findings.
- Trip duration.
- Traveler preferences.

### Outputs

- Day-wise itinerary.
- Activity schedules.
- Location and route information.
- Estimated activity durations.
- Planning assumptions.
- Identified scheduling conflicts.

### Planning principle

The Itinerary Agent should optimize for practical travel experiences rather than simply maximizing the number of attractions.

## 6. Budget Agent

### Purpose

The Budget Agent estimates and analyzes the financial requirements of the proposed trip.

It combines structured reasoning with deterministic Python calculations.

### Responsibilities

- Estimate accommodation expenses.
- Estimate transportation expenses.
- Estimate food expenses.
- Estimate activity and sightseeing expenses.
- Calculate additional and contingency expenses.
- Compare estimated costs with the user's budget.
- Identify expensive components.
- Suggest cost-saving alternatives.
- Recalculate costs after itinerary modifications.

### Inputs

- Travel duration.
- Number and category of travelers.
- Accommodation preferences.
- Transportation preferences.
- Itinerary activities.
- Available price information.
- User's budget.

### Outputs

- Estimated total trip cost.
- Category-wise cost breakdown.
- Per-person cost estimates where applicable.
- Budget comparison.
- Cost optimization suggestions.
- Missing-price information and assumptions.

### Calculation principle

Financial arithmetic must be performed using deterministic Python functions rather than relying on LLM-generated calculations.

The LLM may explain trade-offs and recommend alternatives, but Python is responsible for numerical calculations.

## 7. Review Agent

### Purpose

The Review Agent independently evaluates the generated travel plan before it is finalized.

Its role is to identify quality issues and provide structured feedback to the Supervisor.

### Responsibilities

- Check alignment with travel requirements.
- Evaluate itinerary completeness.
- Identify scheduling conflicts.
- Assess geographical efficiency.
- Review budget consistency.
- Identify unsupported assumptions.
- Check whether important traveler preferences have been considered.
- Recommend acceptance or corrective refinement.

### Inputs

- Original travel requirements.
- Research findings.
- Generated itinerary.
- Budget analysis.
- Relevant planning constraints.

### Outputs

- Review decision.
- Requirement alignment findings.
- Feasibility issues.
- Budget concerns.
- Evidence-related concerns.
- Structured corrective recommendations.

### Review decisions

The Review Agent can return one of the following outcomes:

1. **APPROVED:** The plan satisfies the required review criteria.
2. **NEEDS_REVISION:** The plan contains issues that should be corrected.
3. **NEEDS_HUMAN_INPUT:** A decision or clarification is required from the traveler.

The Supervisor interprets the review result and determines the next workflow action.

## 8. Agent Collaboration

The five agents collaborate through the shared LangGraph workflow state.

The Supervisor coordinates execution and determines which specialist should act next.

Example collaboration:

1. The Supervisor receives the travel request.
2. The Research Agent gathers relevant destination information.
3. The Itinerary Agent constructs the proposed schedule.
4. The Budget Agent estimates the total cost.
5. The Review Agent evaluates the complete plan.
6. The Supervisor interprets the review findings.
7. If revisions are required, the Supervisor delegates corrective tasks to the relevant specialist.
8. The updated plan is reviewed again, subject to a bounded refinement limit.
9. The workflow proceeds to approval or finalization.

This is an illustrative collaboration path. Actual execution may differ depending on the request and intermediate results.

## 9. Shared State and Structured Communication

Agents exchange information through a shared state managed by LangGraph.

The state is expected to contain:

- Travel requirements.
- Clarification responses.
- Planning strategy.
- Task assignments and execution status.
- Research results.
- Itinerary data.
- Budget analysis.
- Review findings.
- Human approval status.
- Errors and retry information.
- Final plan.

Pydantic models will define and validate important data contracts between components.

Agents should update only the state fields relevant to their responsibilities.

## 10. Agent Autonomy and Control

VoyageAI uses controlled agent autonomy.

Agents may determine how to complete assigned tasks, use available tools, and return structured results. However, their execution is constrained by explicit responsibilities, workflow rules, and validation requirements.

The Supervisor controls:

- Task delegation.
- Conditional routing.
- Retry limits.
- Refinement limits.
- Human approval checkpoints.
- Workflow completion.

This approach balances autonomous execution with predictable and observable system behavior.

## 11. Failure Handling

The system will account for failures such as:

- External API unavailability.
- Incomplete research results.
- Invalid agent output.
- Budget calculation errors.
- Itinerary feasibility problems.
- Agent execution failures.

Recoverable failures may trigger bounded retries or alternative workflows.

If complete execution is not possible, the system should communicate limitations and return useful partial results where appropriate.

## 12. Architectural Design Principle

The objective is not to maximize the number of agents or LLM calls.

Each agent must have a meaningful responsibility, produce a useful output, and contribute to the overall planning objective.

The architecture will be evaluated based on:

- Quality of agent collaboration.
- Correctness of task delegation.
- Reliability of workflow execution.
- Quality of generated travel plans.
- Effectiveness of review and refinement.
- Explainability and observability.