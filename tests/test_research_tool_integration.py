import tempfile
import unittest
from pathlib import Path

from tools.registry import ToolRegistry
from tools.research_save_tool import ResearchSaveTool
from tools.research_store import ResearchStore
from workflows.research_approval import ResearchApprovalWorkflow


class ResearchToolIntegrationTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_root = Path(self.temp_dir.name)

        self.store = ResearchStore(self.project_root)
        self.workflow = ResearchApprovalWorkflow(self.store)
        self.registry = ToolRegistry()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_approved_research_is_saved_through_registry(self):
        approval_callback = lambda content: True

        tool = ResearchSaveTool(
            workflow=self.workflow,
            approval_callback=approval_callback,
        )
        self.registry.register(tool)

        content = "# LOC'D.ke Brand Research\n\nInitial findings."

        saved_path = self.registry.execute(
            "save_research",
            {"content": content},
        )

        expected_path = (
            self.project_root
            / "memory"
            / "research"
            / "locd-ke-brand-research.md"
        )

        self.assertEqual(saved_path, expected_path)
        self.assertEqual(
            saved_path.read_text(encoding="utf-8"),
            content,
        )

    def test_rejected_research_is_not_saved(self):
        tool = ResearchSaveTool(
            workflow=self.workflow,
            approval_callback=lambda content: False,
        )
        self.registry.register(tool)

        result = self.registry.execute(
            "save_research",
            {"content": "# Rejected Research"},
        )

        self.assertIsNone(result)

        research_dir = (
            self.project_root / "memory" / "research"
        )

        self.assertFalse(
            research_dir.exists()
            and any(research_dir.iterdir())
        )


if __name__ == "__main__":
    unittest.main()
