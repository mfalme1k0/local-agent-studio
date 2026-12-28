import unittest
from unittest.mock import Mock

from agents.base_agent import BaseAgent


class BaseAgentToolTests(unittest.TestCase):

    def setUp(self):
        self.client = Mock()
        self.client.chat.return_value = "Research completed."

        self.tools = [
            {
                "name": "read_research",
                "description": "Read an existing research document.",
                "input_schema": {
                    "properties": {
                        "filename": {"type": "string"}
                    },
                    "required": ["filename"],
                    "additionalProperties": False,
                },
            }
        ]

        self.registry = Mock()
        self.registry.list_tools.return_value = self.tools

    def test_agent_accepts_a_tool_registry(self):
        agent = BaseAgent(
            name="Researcher",
            role="Brand research",
            instructions="Research carefully.",
            client=self.client,
            tool_registry=self.registry,
        )

        self.assertIs(agent.tool_registry, self.registry)

    def test_agent_includes_registered_tools_in_system_prompt(self):
        agent = BaseAgent(
            name="Researcher",
            role="Brand research",
            instructions="Research carefully.",
            client=self.client,
            tool_registry=self.registry,
        )

        agent.run("Read the previous research.")

        system_prompt = self.client.chat.call_args.kwargs["system"]

        self.assertIn("read_research", system_prompt)
        self.assertIn(
            "Read an existing research document.",
            system_prompt,
        )

    def test_agent_includes_tool_input_schema_in_system_prompt(self):
        agent = BaseAgent(
            name="Researcher",
            role="Brand research",
            instructions="Research carefully.",
            client=self.client,
            tool_registry=self.registry,
        )

        agent.run("Read the previous research.")

        system_prompt = self.client.chat.call_args.kwargs["system"]

        self.assertIn("filename", system_prompt)
        self.assertIn("additionalProperties", system_prompt)

    def test_agent_without_registry_remains_supported(self):
        agent = BaseAgent(
            name="Researcher",
            role="Brand research",
            instructions="Research carefully.",
            client=self.client,
        )

        result = agent.run("Research the brand.")

        self.assertEqual(result, "Research completed.")
        self.client.chat.assert_called_once()


if __name__ == "__main__":
    unittest.main()
