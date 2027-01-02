# ADR-003: Validated Tool-Call Contracts

- **Status:** Accepted
- **Date:** 2027-01-02

## Context

Agents need a controlled way to request application tools.

A language model may return malformed JSON, unexpected fields, unknown tool names, or arguments that do not satisfy a tool's input requirements.

Passing model-generated requests directly to tool implementations would create an unreliable boundary between model output and application behaviour.

The project therefore needs a structured mechanism for parsing tool requests and validating them against registered tool definitions before execution.

## Decision

The project will use a separate parsing and validation layer for model-generated tool requests.

The responsibility is divided between three components:

### ToolCallParser

`agents/tool_call_parser.py` is responsible for interpreting model responses.

It:

- Parses JSON responses.
- Identifies structured tool-call requests.
- Checks the expected request structure.
- Rejects malformed tool-call payloads.
- Returns `None` when a response does not contain a tool-call request.

### ToolCallValidator

`agents/tool_call_validator.py` is responsible for validating parsed requests.

It:

- Uses the parser to obtain a structured request.
- Checks the requested tool against the registry.
- Validates the arguments against the registered input schema.
- Raises a validation error when parsing or registry validation fails.

### ToolRegistry

`tools/registry.py` is responsible for managing registered tools and their contracts.

It:

- Registers and identifies available tools.
- Exposes tool descriptions and input schemas.
- Validates tool names and arguments.
- Supports validation without executing a tool.
- Validates requests before delegating execution to a tool.

The registry remains the authority for registered tool definitions and their input contracts.

## Consequences

### Positive

- Model output is not trusted blindly.
- Parsing, validation, and execution responsibilities are separated.
- Invalid tool requests can be rejected before execution.
- Tool implementations can define explicit input contracts.
- The validation layer can be tested independently.
- Validation does not require executing a tool.

### Trade-offs

- Additional components introduce some architectural complexity.
- Tool schemas must be maintained alongside tool implementations.
- Model-generated requests may fail validation and require another model response or human intervention.
- Schema validation alone does not guarantee that a tool operation is safe or appropriate.

## Security Considerations

Tool-call validation is an application boundary, not a complete security mechanism.

Tool implementations must still enforce their own operational constraints, including file access restrictions and approval requirements for persistent changes.

Successful schema validation must not be treated as permission to perform an operation that requires additional approval.

## Current Implementation Status

The parser, validator, and registry validation functionality are implemented and covered by tests.

The current implementation establishes the parsing and validation stages. It does not yet provide a complete autonomous agent tool-execution loop.

Future execution-loop work must preserve these validation boundaries and existing human-approval requirements.

## Alternatives Considered

### Direct execution of model-generated tool requests

This would reduce implementation complexity but would allow malformed or unexpected model output to reach tool implementations without a dedicated validation stage.

It was rejected.

### Combining parsing, validation, and execution in one component

This would make the responsibilities less distinct and make independent testing more difficult.

The separate-component approach was preferred.
