# ADR-002: Ollama as the Local Model Runtime

- **Status:** Accepted
- **Date:** 2027-01-02

## Context

The project requires a language model runtime that supports local inference without requiring a paid hosted API subscription.

The development machine has limited resources, making model size, memory consumption, inference time, and runtime configuration important considerations.

Ollama provides a local interface for running and interacting with downloaded language models. It also allows the project to change models without coupling agent implementations directly to a particular model.

## Decision

The project will use Ollama as its local model runtime.

The application communicates with Ollama through an `OllamaClient` abstraction implemented using Python's standard library.

Model and generation settings are configurable, including:

- Model name.
- Request timeout.
- Context window size.
- Maximum generated tokens.
- Model keep-alive behaviour.

The current development configuration uses `qwen3:1.7b` as its primary model because larger models have exceeded the available hardware resources.

The client is responsible for communicating with the runtime. Agent implementations should depend on the client abstraction rather than directly managing Ollama HTTP requests.

## Consequences

### Positive

- No paid inference subscription is required.
- Models can run locally.
- The application is not tightly coupled to a single model.
- Runtime configuration can be adjusted to accommodate hardware constraints.
- The client abstraction makes the model communication layer easier to test independently.

### Trade-offs

- Inference performance depends on local hardware.
- Smaller models may have limited reasoning and instruction-following capabilities.
- Model availability and execution depend on the local Ollama installation.
- Requests may take longer or time out when prompts or generation limits are too large.
- Model output must be treated as untrusted input and validated before it is used in application operations.

## Alternatives Considered

### Hosted model APIs

Hosted APIs could provide access to more capable models and reduce local resource requirements.

They were not selected as the default because the project prioritises local execution and avoiding paid subscriptions.

### Direct model-specific integration

Integrating agent implementations directly with a specific model runtime would increase coupling and make future runtime changes more difficult.

The client abstraction was preferred to keep this dependency isolated.

## Scope

This decision establishes Ollama as the current local inference runtime. It does not prevent introducing alternative model providers or runtimes in the future.
