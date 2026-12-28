# LOC'D Agent Studio

**A local-first, human-supervised multi-agent workflow for creative research and software development.**

LOC'D Agent Studio is an experimental agent orchestration project built around locally hosted language models, specialist agents, shared project memory, and explicitly registered tools.

The project is being developed to support the research, planning, and eventual development of a premium service portfolio website for **LOC'D.ke**, a bespoke dreadlock artistry brand.

Beyond the website itself, the project is an exploration of building practical agentic systems that can operate on modest hardware without depending on paid AI subscriptions.

The central engineering principle is simple:

**Models propose. Application code validates. Tools execute. Humans retain authority.**

---

## 1. Project objectives

LOC'D Agent Studio aims to provide a lightweight foundation for a human-supervised agent workflow.

The primary objectives are:

- Run language models locally through Ollama.
- Build specialist agents with clearly defined responsibilities.
- Give agents access to shared, persistent project context.
- Separate project memory from individual agent instructions.
- Allow agents to request application capabilities through registered tools.
- Validate model-generated tool requests before execution.
- Protect persistent project data through explicit human approval.
- Keep the system modular, testable, and understandable.
- Avoid unnecessary infrastructure and paid dependencies.
- Establish a foundation for controlled multi-agent collaboration.

The project prioritizes reliability and explicit control over unrestricted autonomy.

## 2. Project philosophy

### Local-first

Inference should happen on the developer's machine wherever practical.

This reduces recurring service costs, provides greater control over data, and allows experimentation without depending on hosted model subscriptions.

### Human-supervised

Agents are assistants, not authorities.

They can research, propose, organize information, and request actions. Operations that modify persistent project state must remain subject to application-level controls and human approval where required.

### Small components

The system should be understandable without requiring a large agent framework.

Core functionality is implemented using Python components with explicit responsibilities.

### Test-first development

Features are developed using a red-green-refactor workflow:

1. Write tests describing the intended behavior.
2. Run them and confirm that they fail for the expected reason.
3. Implement the smallest solution.
4. Run the focused tests.
5. Run the complete test suite.
6. Review the changes before committing.

### Explicit contracts

Agents should not receive unrestricted access to application capabilities.

Tools expose explicit names, descriptions, and input schemas. Requests must satisfy those contracts before execution.

---

## 3. Technology stack

| Technology | Responsibility |
|---|---|
| Python 3.10+ | Application and orchestration logic |
| Ollama | Local model inference |
| Qwen3 1.7B | Primary experimental local model |
| DeepSeek Coder | Secondary coding experiment |
| Python unittest | Automated testing |
| Python standard library | HTTP communication, JSON handling, filesystem operations |

The project intentionally avoids introducing unnecessary frameworks at this stage.

The architecture should remain flexible enough to accommodate alternative inference providers or larger models later.

### Hardware considerations

Development is being performed on a modest laptop:

- Intel Core i5-8250U.
- 7.6 GiB RAM.
- 7.6 GiB swap.
- Fedora Linux.

These constraints influence model selection and orchestration decisions.

The system should prefer sequential specialist execution over loading several models simultaneously.

Small local models have limitations. Their outputs must be treated as potentially incorrect, incomplete, or malformed.

---

## 4. Architecture overview

The application is organized around several independent components.

### Agents

Location: `agents/`

Agents represent specialized responsibilities within the workflow.

The base agent provides common behavior, including:

- Agent identity and role.
- Role-specific instructions.
- Access to the Ollama client.
- Optional project memory.
- Optional registered tool discovery.

Specialist agents extend this foundation with domain-specific instructions and responsibilities.

Current specialist work includes brand research for LOC'D.ke.

### Ollama client

Location: `ollama_client.py`

The Ollama client provides communication with the locally running Ollama service.

It is responsible for:

- Constructing chat requests.
- Sending requests to the local API.
- Configuring model inference parameters.
- Handling communication failures.
- Returning model-generated responses.

Model inference is kept separate from agent orchestration so the application can evolve without coupling every agent to the underlying HTTP implementation.

### Project memory

Location: `memory/`

Project memory contains shared information that agents can use when performing tasks.

The memory system distinguishes between core project context and individual research documents.

Core documents:

- `PROJECT.md`
- `BRAND.md`
- `PRODUCT.md`
- `CONSTRAINTS.md`
- `OPEN_QUESTIONS.md`
- `DECISIONS.md`

Research documents are stored under:

`memory/research/`

The `ProjectMemory` component loads core project context and supports explicitly retrieving individual research documents.

This separation prevents every agent invocation from automatically loading every research document.

### Tool registry

Location: `tools/registry.py`

The tool registry provides an explicit mechanism for registering and managing application capabilities.

Each tool can declare:

- A unique name.
- A description.
- An input schema.
- An execution method.

The registry is responsible for:

- Registering tools.
- Rejecting invalid or duplicate registrations.
- Listing available tools.
- Validating tool arguments.
- Executing registered tools after validation.

The registry is the application's authority over which capabilities are available.

### Tool-call parser

Location: `agents/tool_call_parser.py`

The parser interprets model responses and identifies structured tool-call requests.

The current request format is:

    {
      "tool_call": {
        "name": "read_research",
        "arguments": {
          "filename": "research.md"
        }
      }
    }

Ordinary text responses are treated as final responses rather than tool requests.

Malformed tool-call requests are rejected.

The parser does not execute tools.

### Tool-call validator

Location: `agents/tool_call_validator.py`

The validator connects the parser to the tool registry.

It checks:

1. Whether the model returned a valid tool-call request.
2. Whether the requested tool is registered.
3. Whether the supplied arguments satisfy the registered schema.

Invalid requests raise `ToolCallValidationError`.

The validator does not execute tools.

### Research tools

Location: `tools/`

Current research tools include:

- `ResearchReadTool`
- `ResearchSaveTool`

The read tool retrieves an explicitly requested research document.

The save tool submits research for human approval before persisting it.

### Approval workflows

Location: `workflows/`

Approval workflows coordinate operations requiring explicit human authorization.

The research approval workflow ensures that model-generated research is not automatically added to persistent project memory.

The model cannot approve its own research.

---

## 5. Current project structure

    locd-agent-studio/
    ├── agents/
    │   ├── __init__.py
    │   ├── base_agent.py
    │   ├── brand_researcher.py
    │   ├── tool_call_parser.py
    │   └── tool_call_validator.py
    │
    ├── config/
    │
    ├── memory/
    │   ├── BRAND.md
    │   ├── CONSTRAINTS.md
    │   ├── DECISIONS.md
    │   ├── OPEN_QUESTIONS.md
    │   ├── PRODUCT.md
    │   ├── PROJECT.md
    │   ├── project_memory.py
    │   └── research/
    │
    ├── tools/
    │   ├── registry.py
    │   ├── research_read_tool.py
    │   ├── research_save_tool.py
    │   └── research_store.py
    │
    ├── workflows/
    │   └── research_approval.py
    │
    ├── tests/
    │
    ├── docs/
    │   └── adr/
    │
    ├── ollama_client.py
    ├── run_researcher.py
    └── README.md

This structure describes the intended current organization. Individual files may evolve as development continues.

---

## 6. Current implementation status

### Implemented

- [x] Local Ollama communication.
- [x] Configurable inference parameters.
- [x] Base agent abstraction.
- [x] Specialist brand researcher.
- [x] Shared project memory.
- [x] Explicit research document retrieval.
- [x] Research document storage.
- [x] Human approval before research persistence.
- [x] Tool registration.
- [x] Tool descriptions and input schemas.
- [x] Tool argument validation.
- [x] Structured tool-call parsing.
- [x] Tool-call request validation.
- [x] Unit and integration test coverage for implemented components.

### In progress

- [ ] Integrate validated tool requests into the agent execution lifecycle.
- [ ] Execute requested tools through the registry.
- [ ] Return tool execution results to the model.
- [ ] Support bounded multi-step tool interactions.
- [ ] Improve error recovery and malformed model response handling.
- [ ] Establish complete execution logging.

### Planned

- [ ] Multiple cooperating specialist agents.
- [ ] Explicit task delegation and coordination.
- [ ] Shared research and artifact workflows.
- [ ] Human review checkpoints for consequential actions.
- [ ] Better observability of agent decisions and tool activity.
- [ ] Persistent workflow state.
- [ ] More comprehensive documentation and architectural testing.

A listed planned feature should not be interpreted as an implemented capability.

---

## 7. Tool execution lifecycle

The intended tool execution lifecycle is:

    User task
       |
       v
    Base Agent
       |
       v
    Local Model
       |
       v
    Model response
       |
       v
    Tool-call parser
       |
       v
    Tool-call validator
       |
       v
    Tool registry
       |
       v
    Permission / approval checks
       |
       v
    Tool execution
       |
       v
    Tool result
       |
       v
    Model receives result
       |
       v
    Final response

The complete lifecycle is not yet integrated.

The current implementation has the parsing, validation, registry, and approval components, but still needs the orchestration layer that connects them.

### Execution limits

The eventual execution loop must have:

- A configurable maximum number of tool calls.
- Explicit handling of unknown tools.
- Argument validation before execution.
- Clear error reporting.
- Protection against repeated identical tool calls.
- A distinction between successful results and failed execution.
- No mechanism for model output to bypass application permissions.

---

## 8. Security and trust boundaries

Model output must always be treated as untrusted input.

### Tool permissions

Only explicitly registered tools should be available to agents.

The model must not be allowed to invent new tool names or execute arbitrary Python code.

### Input validation

Every tool request must be checked against the corresponding tool schema.

Unknown tools, missing arguments, incorrect types, and unexpected arguments must be rejected.

### Human approval

Persistent research writes require explicit human approval.

The approval callback belongs to application code, not the model.

A model-generated field such as `approved: true` must never be accepted as proof of human authorization.

### Filesystem access

Agents should interact with project files through explicitly registered application tools.

They should not receive unrestricted filesystem access.

### Failure handling

A tool failure must not silently be interpreted as successful execution.

Errors should be returned through controlled application interfaces.

---

## 9. Development workflow

Development follows a small-step process.

### Before implementation

- Inspect the current code.
- Understand the existing architecture.
- Identify the component responsible for the behavior.
- Define the expected behavior through tests.

### During implementation

- Implement one logical change at a time.
- Avoid unnecessary abstractions.
- Preserve existing working functionality.
- Keep responsibilities clearly separated.

### Before committing

Run the focused tests:

    python3 -m unittest tests.test_tool_call_parser -v

Run the complete test suite:

    python3 -m unittest discover -s tests -v

Check whitespace and patch formatting:

    git diff --check

Inspect the working tree:

    git status --short

Review the changes:

    git diff

Stage and commit only the intended files.

---

## 10. Running the project

### Requirements

- Fedora or another supported Linux environment.
- Python 3.10 or newer.
- Ollama installed and running.
- The configured model downloaded locally.

### Check Ollama

    ollama list

### Run tests

    python3 -m unittest discover -s tests -v

### Run the research agent

    python3 run_researcher.py

The research runner is an experimental entry point, not a production agent orchestration service.

---

## 11. Design principles and architectural decisions

Important architectural decisions should be recorded under:

`docs/adr/`

Each Architecture Decision Record should include:

- Context.
- Problem being addressed.
- Decision.
- Alternatives considered.
- Consequences and trade-offs.

Initial decisions to document include:

1. Local model inference through Ollama.
2. Explicit tool registration and validated input contracts.
3. Human approval for persistent research writes.
4. Separation of parsing, validation, and execution.

These records should reflect decisions actually made, not decisions merely being considered.

---

## 12. Project direction

LOC'D Agent Studio is intended to grow into a practical, local-first agent development environment.

The immediate engineering priority is completing a reliable tool execution lifecycle before introducing more agents or complex orchestration.

The long-term direction is a collection of cooperating specialist agents capable of performing bounded research and development tasks through shared memory and controlled application tools.

The objective is not unrestricted autonomy.

It is a system where useful work can be delegated to local agents while application code maintains control over permissions, persistence, and execution.

---

## 13. License and project status

**Project status:** Experimental / Active Development.

A license has not yet been specified. No permission to reuse or redistribute the project should be inferred from this README.

---

*Built as an exploration of local-first AI engineering, agent orchestration, and human-supervised automation.*
