import json


class ToolCallParseError(Exception):
    """Raised when a model returns an invalid tool-call request."""


class ToolCallParser:

    def parse(self, response: str) -> dict | None:
        if not isinstance(response, str) or not response.strip():
            raise ToolCallParseError(
                "Model response must be a non-empty string."
            )

        try:
            payload = json.loads(response)
        except json.JSONDecodeError:
            # Ordinary text is a final response, not a tool call.
            if '"tool_call"' in response:
                raise ToolCallParseError(
                    "Tool-call response contains invalid JSON."
                )
            return None

        if not isinstance(payload, dict):
            return None

        if "tool_call" not in payload:
            return None

        if set(payload) != {"tool_call"}:
            raise ToolCallParseError(
                "Response must contain only the tool_call field."
            )

        tool_call = payload["tool_call"]

        if not isinstance(tool_call, dict):
            raise ToolCallParseError(
                "Tool call must be an object."
            )

        if set(tool_call) != {"name", "arguments"}:
            raise ToolCallParseError(
                "Tool call must contain only name and arguments."
            )

        name = tool_call["name"]
        arguments = tool_call["arguments"]

        if not isinstance(name, str) or not name.strip():
            raise ToolCallParseError(
                "Tool call name must be a non-empty string."
            )

        if not isinstance(arguments, dict):
            raise ToolCallParseError(
                "Tool call arguments must be an object."
            )

        return {
            "name": name,
            "arguments": arguments,
        }
