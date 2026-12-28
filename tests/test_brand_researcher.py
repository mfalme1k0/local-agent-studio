import unittest
from unittest.mock import Mock

from agents.brand_researcher import BrandResearcher


class BrandResearcherTests(unittest.TestCase):

    def setUp(self):
        self.client = Mock()
        self.client.chat.return_value = "Research findings."

        self.agent = BrandResearcher(client=self.client)

    def test_agent_has_expected_identity(self):
        self.assertEqual(self.agent.name, "Brand Researcher")
        self.assertEqual(self.agent.role, "Brand and market research")

    def test_agent_instructions_respect_product_scope(self):
        instructions = self.agent.instructions.lower()

        self.assertIn("service portfolio", instructions)
        self.assertIn("e-commerce", instructions)
        self.assertIn("verified", instructions)

    def test_run_uses_base_agent_execution(self):
        task = "Research luxury dreadlock artisan websites."

        result = self.agent.run(task)

        self.assertEqual(result, "Research findings.")
        self.client.chat.assert_called_once()

    def test_research_task_is_passed_unchanged(self):
        task = "Identify visual trends in premium loc artistry websites."

        self.agent.run(task)

        self.assertEqual(
            self.client.chat.call_args.kwargs["user"],
            task,
        )


    def test_accepts_and_uses_project_memory(self):
        project_memory = Mock()
        project_memory.load.return_value = "# LOC'D.ke Project"

        agent = BrandResearcher(
            client=self.client,
            project_memory=project_memory,
        )

        agent.run("Prepare a brand brief.")

        project_memory.load.assert_called_once_with()

        system_prompt = self.client.chat.call_args.kwargs["system"]
        self.assertIn("LOC'D.ke Project", system_prompt)



if __name__ == "__main__":
    unittest.main()
