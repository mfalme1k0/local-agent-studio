from ollama_client import OllamaClient


class AgentError(Exception):
    """Raised when an agent cannot complete its task."""


class BaseAgent:

    def __init__(
        self,
        name: str,
        role: str,
        instructions: str,
        client: OllamaClient,
    ):
        self.name = name
        self.role = role
        self.instructions = instructions
        self.client = client

    def run(self, task: str) -> str:
        if not task or not task.strip():
            raise AgentError("Agent task cannot be empty.")

        system_prompt = (
            f"You are {self.name}.\n"
            f"Your role is: {self.role}.\n\n"
            f"Your instructions:\n{self.instructions}\n\n"
            "Stay within your assigned role. "
            "Do not invent facts. "
            "Clearly identify assumptions and missing information."
        )

        try:
            response = self.client.chat(
                system=system_prompt,
                user=task,
            )
        except Exception as error:
            raise AgentError(
                f"{self.name} failed to complete its task: {error}"
            ) from error

        if not isinstance(response, str) or not response.strip():
            raise AgentError(
                f"{self.name} returned an empty response."
            )

        return response.strip()
