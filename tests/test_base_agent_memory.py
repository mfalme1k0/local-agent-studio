import unittest
from unittest.mock import Mock

from agents.base_agent import BaseAgent


class BaseAgentMemoryTests(unittest.TestCase):

    def setUp(self):
        self.client = Mock()
        self.client.chat.return_value = "Research completed."

        self.memory = Mock()
        self.memory.load.return_value = (
            "# LOC'D.ke Project Memory\n"
            "The website is a premium service portfolio."
        )

        self.agent = BaseAgent(
            name="Test Agent",
            role="Testing",
            instructions="Follow the project requirements.",
            client=self.client,
            project_memory=self.memory,
        )

    def test_run_includes_project_memory_in_system_prompt(self):
        self.agent.run("Research the website.")

        system_prompt = self.client.chat.call_args.kwargs["system"]

        self.assertIn("LOC'D.ke Project Memory", system_prompt)
        self.assertIn(
            "premium service portfolio",
            system_prompt,
        )

    def test_run_loads_project_memory(self):
        self.agent.run("Research the website.")

        self.memory.load.assert_called_once_with()

    def test_project_memory_is_loaded_for_each_run(self):
        self.agent.run("First task.")
        self.agent.run("Second task.")

        self.assertEqual(self.memory.load.call_count, 2)


if __name__ == "__main__":
    unittest.main()
