import unittest
from unittest.mock import Mock

from tools.registry import ToolRegistry, ToolRegistryError


class FakeTool:
    name = "fake_tool"
    description = "A test tool."

    def execute(self, arguments):
        return arguments


class ToolRegistryTests(unittest.TestCase):

    def setUp(self):
        self.registry = ToolRegistry()

    def test_registers_a_tool(self):
        tool = Mock()
        tool.name = "example"
        tool.description = "An example tool."
        tool.execute.return_value = "success"

        self.registry.register(tool)

        self.assertEqual(
            self.registry.execute("example", {}),
            "success",
        )

    def test_passes_arguments_to_registered_tool(self):
        tool = Mock()
        tool.name = "example"
        tool.description = "An example tool."

        self.registry.register(tool)

        arguments = {"content": "Research findings"}

        self.registry.execute("example", arguments)

        tool.execute.assert_called_once_with(arguments)

    def test_rejects_duplicate_tool_names(self):
        first = Mock()
        first.name = "example"
        first.description = "First tool."

        second = Mock()
        second.name = "example"
        second.description = "Second tool."

        self.registry.register(first)

        with self.assertRaises(ToolRegistryError):
            self.registry.register(second)

    def test_rejects_unknown_tools(self):
        with self.assertRaises(ToolRegistryError):
            self.registry.execute("unknown", {})

    def test_rejects_tools_without_valid_names(self):
        tool = Mock()
        tool.name = ""
        tool.description = "Invalid tool."

        with self.assertRaises(ToolRegistryError):
            self.registry.register(tool)

    def test_rejects_tools_without_descriptions(self):
        tool = Mock()
        tool.name = "example"
        tool.description = ""

        with self.assertRaises(ToolRegistryError):
            self.registry.register(tool)

    def test_rejects_tools_without_execute_methods(self):
        tool = Mock(spec=["name", "description"])
        tool.name = "example"
        tool.description = "Invalid tool."

        with self.assertRaises(ToolRegistryError):
            self.registry.register(tool)

    def test_lists_registered_tools(self):
        tool = Mock()
        tool.name = "example"
        tool.description = "An example tool."

        self.registry.register(tool)

        self.assertEqual(
            self.registry.list_tools(),
            [
                {
                    "name": "example",
                    "description": "An example tool.",
                }
            ],
        )

    def test_rejects_missing_required_arguments(self):
        tool = FakeTool()
        tool.input_schema = {
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
            "additionalProperties": False,
        }

        registry = ToolRegistry()
        registry.register(tool)

        with self.assertRaises(ToolRegistryError):
            registry.execute("fake_tool", {})

    def test_rejects_incorrect_argument_types(self):
        tool = FakeTool()
        tool.input_schema = {
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
            "additionalProperties": False,
        }

        registry = ToolRegistry()
        registry.register(tool)

        with self.assertRaises(ToolRegistryError):
            registry.execute("fake_tool", {"filename": 123})

    def test_rejects_unexpected_arguments(self):
        tool = FakeTool()
        tool.input_schema = {
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
            "additionalProperties": False,
        }

        registry = ToolRegistry()
        registry.register(tool)

        with self.assertRaises(ToolRegistryError):
            registry.execute(
                "fake_tool",
                {"filename": "brief.md", "path": "/tmp/file"},
            )

    def test_accepts_valid_arguments(self):
        tool = FakeTool()
        tool.input_schema = {
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
            "additionalProperties": False,
        }

        registry = ToolRegistry()
        registry.register(tool)

        result = registry.execute(
            "fake_tool",
            {"filename": "brief.md"},
        )

        self.assertEqual(result, {"filename": "brief.md"})

    def test_rejects_invalid_schema(self):
        tool = FakeTool()
        tool.input_schema = {
            "properties": {"filename": {"type": "unknown"}},
            "required": ["filename"],
            "additionalProperties": False,
        }

        registry = ToolRegistry()

        with self.assertRaises(ToolRegistryError):
            registry.register(tool)

if __name__ == "__main__":
    unittest.main()
