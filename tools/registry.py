import re


class ToolRegistryError(Exception):
    """Raised when a tool cannot be registered or executed."""


class ToolRegistry:

    TOOL_NAME_PATTERN = re.compile(r"[a-z][a-z0-9_]*")

    SUPPORTED_TYPES = {
        "string",
        "integer",
        "number",
        "boolean",
        "object",
        "array",
    }

    def __init__(self):
        self._tools = {}

    def register(self, tool) -> None:
        name = getattr(tool, "name", None)
        description = getattr(tool, "description", None)
        execute = getattr(tool, "execute", None)

        if (
            not isinstance(name, str)
            or not self.TOOL_NAME_PATTERN.fullmatch(name)
        ):
            raise ToolRegistryError("Tool must have a valid name.")

        if not isinstance(description, str) or not description.strip():
            raise ToolRegistryError(
                f"Tool '{name}' must have a description."
            )

        if not callable(execute):
            raise ToolRegistryError(
                f"Tool '{name}' must have a callable execute method."
            )

        if name in self._tools:
            raise ToolRegistryError(
                f"Tool '{name}' is already registered."
            )

        schema = vars(tool).get(
            "input_schema",
            getattr(type(tool), "input_schema", None),
        )

        if schema is not None:
            self._validate_schema_definition(name, schema)

        self._tools[name] = tool

    def validate(self, name: str, arguments: dict) -> None:
        """Validate a tool request without executing the tool."""
        if name not in self._tools:
            raise ToolRegistryError(f"Unknown tool: {name}")

        if not isinstance(arguments, dict):
            raise ToolRegistryError(
                "Tool arguments must be provided as a dictionary."
            )

        tool = self._tools[name]
        schema = vars(tool).get(
            "input_schema",
            getattr(type(tool), "input_schema", None),
        )

        if schema is not None:
            self._validate_arguments(name, schema, arguments)

    def execute(self, name: str, arguments: dict):
        self.validate(name, arguments)
        return self._tools[name].execute(arguments)

    def list_tools(self) -> list[dict]:
        return [
            {
                "name": tool.name,
                "description": tool.description,
                **(
                    {"input_schema": schema}
                    if (schema := vars(tool).get(
                        "input_schema",
                        getattr(type(tool), "input_schema", None),
                    )) is not None
                    else {}
                ),
            }
            for tool in self._tools.values()
        ]

    @classmethod
    def _validate_schema_definition(cls, name: str, schema) -> None:
        if not isinstance(schema, dict):
            raise ToolRegistryError(
                f"Tool '{name}' has an invalid input schema."
            )

        allowed_keys = {"properties", "required", "additionalProperties"}

        if set(schema) - allowed_keys:
            raise ToolRegistryError(
                f"Tool '{name}' schema contains unsupported keywords."
            )

        properties = schema.get("properties", {})
        required = schema.get("required", [])
        additional = schema.get("additionalProperties", True)

        if not isinstance(properties, dict):
            raise ToolRegistryError(
                f"Tool '{name}' schema properties must be a dictionary."
            )

        if not isinstance(required, list) or any(
            not isinstance(item, str) for item in required
        ):
            raise ToolRegistryError(
                f"Tool '{name}' schema required must be a list of strings."
            )

        if len(required) != len(set(required)):
            raise ToolRegistryError(
                f"Tool '{name}' schema contains duplicate required fields."
            )

        if not isinstance(additional, bool):
            raise ToolRegistryError(
                f"Tool '{name}' additionalProperties must be a boolean."
            )

        unknown_required = set(required) - set(properties)

        if unknown_required:
            raise ToolRegistryError(
                f"Tool '{name}' requires undefined properties: "
                f"{', '.join(sorted(unknown_required))}."
            )

        for property_name, definition in properties.items():
            if (
                not isinstance(property_name, str)
                or not isinstance(definition, dict)
                or set(definition) != {"type"}
                or definition["type"] not in cls.SUPPORTED_TYPES
            ):
                raise ToolRegistryError(
                    f"Tool '{name}' has an invalid definition "
                    f"for property '{property_name}'."
                )

    @classmethod
    def _validate_arguments(cls, name: str, schema, arguments: dict) -> None:
        properties = schema.get("properties", {})
        required = schema.get("required", [])
        additional = schema.get("additionalProperties", True)

        missing = set(required) - set(arguments)

        if missing:
            raise ToolRegistryError(
                f"Tool '{name}' is missing required arguments: "
                f"{', '.join(sorted(missing))}."
            )

        unexpected = set(arguments) - set(properties)

        if not additional and unexpected:
            raise ToolRegistryError(
                f"Tool '{name}' received unexpected arguments: "
                f"{', '.join(sorted(unexpected))}."
            )

        for property_name, value in arguments.items():
            definition = properties.get(property_name)

            if definition is None:
                continue

            expected_type = definition["type"]

            if not cls._matches_type(value, expected_type):
                raise ToolRegistryError(
                    f"Tool '{name}' argument '{property_name}' "
                    f"must be of type '{expected_type}'."
                )

    @staticmethod
    def _matches_type(value, expected_type: str) -> bool:
        if expected_type == "string":
            return isinstance(value, str)

        if expected_type == "integer":
            return isinstance(value, int) and not isinstance(value, bool)

        if expected_type == "number":
            return (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
            )

        if expected_type == "boolean":
            return isinstance(value, bool)

        if expected_type == "object":
            return isinstance(value, dict)

        if expected_type == "array":
            return isinstance(value, list)

        return False
