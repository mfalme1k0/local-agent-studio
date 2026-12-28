import unittest

from agents.tool_call_parser import ToolCallParser
from agents.tool_call_validator import (
    ToolCallValidationError,
    ToolCallValidator,
)
from tools.registry import ToolRegistry


class FakeTool:
    name = "read_research"
    description = "Read a research document."
    input_schema = {
        "properties": {
            "filename": {"type": "string"}
        },
        "required": ["filename"],
        "additionalProperties": False,
    }

    def execute(self, arguments):
        raise AssertionError("Validation must not execute tools.")


class ToolCallValidatorTests(unittest.TestCase):
    def setUp(self):
        self.registry = ToolRegistry()
        self.registry.register(FakeTool())
        self.validator = ToolCallValidator(
            ToolCallParser(), self.registry
        )

    def test_accepts_valid_request(self):
        response = (
            '{"tool_call":{"name":"read_research",'
            '"arguments":{"filename":"research.md"}}}'
        )
        self.assertEqual(
            self.validator.validate(response),
            {
                "name": "read_research",
                "arguments": {"filename": "research.md"},
            },
        )

    def test_returns_none_for_ordinary_response(self):
        self.assertIsNone(
            self.validator.validate("Research complete.")
        )

    def test_rejects_unknown_tool(self):
        response = (
            '{"tool_call":{"name":"unknown_tool","arguments":{}}}'
        )
        with self.assertRaises(ToolCallValidationError):
            self.validator.validate(response)

    def test_rejects_invalid_argument_type(self):
        response = (
            '{"tool_call":{"name":"read_research",'
            '"arguments":{"filename":123}}}'
        )
        with self.assertRaises(ToolCallValidationError):
            self.validator.validate(response)

    def test_rejects_unexpected_arguments(self):
        response = (
            '{"tool_call":{"name":"read_research",'
            '"arguments":{"filename":"research.md",'
            '"approved":true}}}'
        )
        with self.assertRaises(ToolCallValidationError):
            self.validator.validate(response)


if __name__ == "__main__":
    unittest.main()
