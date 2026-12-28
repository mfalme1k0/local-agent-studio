import unittest
from unittest.mock import Mock

from tools.research_save_tool import ResearchSaveTool


class ResearchSaveToolTests(unittest.TestCase):

    def setUp(self):
        self.workflow = Mock()
        self.approval_callback = Mock(return_value=True)

        self.tool = ResearchSaveTool(
            workflow=self.workflow,
            approval_callback=self.approval_callback,
        )

    def test_exposes_tool_metadata(self):
        self.assertEqual(self.tool.name, "save_research")
        self.assertTrue(self.tool.description)

    def test_passes_research_content_to_workflow(self):
        content = "# Brand Research"

        self.tool.execute({"content": content})

        self.workflow.run.assert_called_once_with(
            content=content,
            approval_callback=self.approval_callback,
        )

    def test_uses_trusted_approval_callback(self):
        self.tool.execute({"content": "# Brand Research"})

        self.assertIs(
            self.workflow.run.call_args.kwargs["approval_callback"],
            self.approval_callback,
        )

    def test_rejects_missing_content(self):
        with self.assertRaises(ValueError):
            self.tool.execute({})

        self.workflow.run.assert_not_called()

    def test_rejects_non_dictionary_arguments(self):
        with self.assertRaises(ValueError):
            self.tool.execute("# Brand Research")

        self.workflow.run.assert_not_called()

    def test_rejects_non_string_content(self):
        with self.assertRaises(ValueError):
            self.tool.execute({"content": 123})

        self.workflow.run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
