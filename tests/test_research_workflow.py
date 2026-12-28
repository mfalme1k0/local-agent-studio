import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from tools.research_store import ResearchStore, ResearchStoreError
from workflows.research_approval import ResearchApprovalWorkflow


class ResearchApprovalWorkflowTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_root = Path(self.temp_dir.name)

        self.store = Mock(spec=ResearchStore)
        self.workflow = ResearchApprovalWorkflow(
            store=self.store,
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_approved_research_is_saved(self):
        content = "# LOC'D.ke Brand Research\n\nInitial findings."
        expected_path = (
            self.project_root
            / "memory"
            / "research"
            / "locd-ke-brand-research.md"
        )

        self.store.save.return_value = expected_path

        result = self.workflow.run(
            content=content,
            approval_callback=lambda _: True,
        )

        self.assertEqual(result, expected_path)
        self.store.save.assert_called_once_with(
            filename="locd-ke-brand-research.md",
            content=content,
            approved=True,
        )

    def test_rejected_research_is_not_saved(self):
        result = self.workflow.run(
            content="# Brand Research",
            approval_callback=lambda _: False,
        )

        self.assertIsNone(result)
        self.store.save.assert_not_called()

    def test_approval_callback_receives_research_content(self):
        content = "# Brand Research\n\nFindings."
        approval_callback = Mock(return_value=False)

        self.workflow.run(
            content=content,
            approval_callback=approval_callback,
        )

        approval_callback.assert_called_once_with(content)

    def test_rejects_empty_research_content(self):
        with self.assertRaises(ValueError):
            self.workflow.run(
                content="   ",
                approval_callback=lambda _: True,
            )

        self.store.save.assert_not_called()

    def test_rejects_missing_approval_callback(self):
        with self.assertRaises(ValueError):
            self.workflow.run(
                content="# Brand Research",
                approval_callback=None,
            )

        self.store.save.assert_not_called()

    def test_storage_failure_is_not_suppressed(self):
        self.store.save.side_effect = ResearchStoreError(
            "Storage failed."
        )

        with self.assertRaises(ResearchStoreError):
            self.workflow.run(
                content="# Brand Research",
                approval_callback=lambda _: True,
            )


if __name__ == "__main__":
    unittest.main()
