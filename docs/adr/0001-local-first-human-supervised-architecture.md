# ADR-001: Local-First, Human-Supervised Agent Architecture

- **Status:** Accepted
- **Date:** 2027-01-02

## Context

LOC'D Agent Studio is a learning and development project for building an agentic workflow that can support research and development of the LOC'D.ke portfolio website.

The project is being developed on hardware with limited memory and computational resources. It must also remain usable without paid AI subscriptions or dependence on hosted model providers.

Agent-generated information may influence project documentation, brand direction, and eventual website content. Automatically allowing an agent to modify persistent project files would introduce risks, particularly when using small local models whose outputs may be incomplete or inaccurate.

The architecture therefore needs to balance local execution, limited resources, and human oversight.

## Decision

The project will follow a local-first architecture.

- Ollama provides the local model runtime.
- Agents receive project context through the project memory system.
- Research outputs are treated as proposals rather than authoritative project decisions.
- Persistent research writes require explicit human approval.
- Project memory is separated into core project documents and individual research documents.
- Research documents are loaded explicitly rather than automatically added to every agent prompt.

The human approval boundary is enforced by the research approval workflow and research save tool.

## Consequences

### Positive

- The workflow can operate without paid model API subscriptions.
- Project information remains available locally.
- Human approval reduces the risk of unreviewed model output becoming persistent project knowledge.
- Separating research from core memory helps control prompt size.
- The architecture supports incremental development and testing.

### Trade-offs

- Local inference is constrained by available hardware.
- Small models may produce inaccurate, incomplete, or malformed outputs.
- Human approval adds an interaction step to persistent research operations.
- Local execution does not eliminate the need to validate model output.

## Scope

This decision establishes the project's local-first and human-supervised approach. It does not imply that the agent can autonomously execute every registered tool or complete the website without human involvement.
