from ollama_client import OllamaClient
from memory.project_memory import ProjectMemory


class AgentError(Exception):
    """Raised when an agent cannot complete its task."""


class BaseAgent:

    def __init__(
        self,
        name: str,
        role: str,
        instructions: str,
        client: OllamaClient,
        project_memory: ProjectMemory | None = None,
    ):
        self.name = name
        self.role = role
        self.instructions = instructions
        self.client = client
        self.project_memory = project_memory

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

        if self.project_memory is not None:
            try:
                project_context = self.project_memory.load()
            except Exception as error:
                raise AgentError(
                    f"{self.name} could not load project memory: {error}"
                ) from error

            system_prompt += (
                "\n\nPROJECT MEMORY:\n"
                "Treat this as shared project context. "
                "Distinguish verified facts from assumptions "
                "and recommendations.\n\n"
                f"{project_context}"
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
