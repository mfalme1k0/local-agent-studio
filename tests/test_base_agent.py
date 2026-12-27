import unittest
from unittest.mock import Mock

from agents.base_agent import BaseAgent, AgentError


class BaseAgentTests(unittest.TestCase):

    def setUp(self):
        self.client = Mock()
        self.client.chat.return_value = "Three research considerations."

        self.agent = BaseAgent(
            name="Brand Researcher",
            role="Product researcher",
            instructions="Focus on luxury artisan service businesses.",
            client=self.client,
        )

    def test_run_returns_model_response(self):
        result = self.agent.run("Research the brand's target audience.")

        self.assertEqual(result, "Three research considerations.")

    def test_run_passes_instructions_to_client(self):
        self.agent.run("Research the target audience.")

        self.client.chat.assert_called_once()

        system_prompt = self.client.chat.call_args.kwargs["system"]

        self.assertIn("Brand Researcher", system_prompt)
        self.assertIn("Product researcher", system_prompt)
        self.assertIn("luxury artisan service businesses", system_prompt)

    def test_run_passes_task_to_client(self):
        task = "Research luxury dreadlock artisan websites."

        self.agent.run(task)

        self.assertEqual(
            self.client.chat.call_args.kwargs["user"],
            task,
        )

    def test_empty_task_is_rejected(self):
        with self.assertRaises(AgentError):
            self.agent.run("   ")

        self.client.chat.assert_not_called()

    def test_empty_model_response_is_rejected(self):
        self.client.chat.return_value = "   "

        with self.assertRaises(AgentError):
            self.agent.run("Research the target audience.")


if __name__ == "__main__":
    unittest.main()
