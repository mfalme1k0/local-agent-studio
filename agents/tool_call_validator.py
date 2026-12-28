from agents.tool_call_parser import (
    ToolCallParseError,
    ToolCallParser,
)
from tools.registry import ToolRegistry, ToolRegistryError


class ToolCallValidationError(Exception):
    """Raised when a tool request violates its registered contract."""


class ToolCallValidator:

    def __init__(
        self,
        parser: ToolCallParser,
        registry: ToolRegistry,
    ):
        if not isinstance(parser, ToolCallParser):
            raise ValueError("A valid ToolCallParser is required.")

        if not isinstance(registry, ToolRegistry):
            raise ValueError("A valid ToolRegistry is required.")

        self.parser = parser
        self.registry = registry

    def validate(self, response: str) -> dict | None:
        try:
            request = self.parser.parse(response)

            if request is None:
                return None

            self.registry.validate(
                request["name"],
                request["arguments"],
            )

            return request

        except (ToolCallParseError, ToolRegistryError) as error:
            raise ToolCallValidationError(str(error)) from error
