import unittest

from agents.tool_call_parser import (
    ToolCallParseError,
    ToolCallParser,
)


class ToolCallParserTests(unittest.TestCase):

    def setUp(self):
        self.parser = ToolCallParser()

    def test_parses_a_valid_tool_call(self):
        response = """
        {
            "tool_call": {
                "name": "read_research",
                "arguments": {
                    "filename": "research.md"
                }
            }
        }
        """

        result = self.parser.parse(response)

        self.assertEqual(result, {
            "name": "read_research",
            "arguments": {"filename": "research.md"},
        })

    def test_returns_none_for_an_ordinary_response(self):
        result = self.parser.parse(
            "The research is complete."
        )

        self.assertIsNone(result)

    def test_rejects_invalid_json_tool_call(self):
        with self.assertRaises(ToolCallParseError):
            self.parser.parse(
                '{"tool_call": {"name": "read_research",'
            )

    def test_rejects_missing_tool_name(self):
        response = '{"tool_call": {"arguments": {}}}'

        with self.assertRaises(ToolCallParseError):
            self.parser.parse(response)

    def test_rejects_missing_arguments(self):
        response = '{"tool_call": {"name": "read_research"}}'

        with self.assertRaises(ToolCallParseError):
            self.parser.parse(response)

    def test_rejects_unexpected_tool_call_fields(self):
        response = """
        {
            "tool_call": {
                "name": "read_research",
                "arguments": {},
                "approved": true
            }
        }
        """

        with self.assertRaises(ToolCallParseError):
            self.parser.parse(response)

    def test_rejects_non_object_arguments(self):
        response = """
        {
            "tool_call": {
                "name": "read_research",
                "arguments": []
            }
        }
        """

        with self.assertRaises(ToolCallParseError):
            self.parser.parse(response)


if __name__ == "__main__":
    unittest.main()
