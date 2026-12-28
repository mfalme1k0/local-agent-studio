import tempfile
import unittest
from pathlib import Path

from tools.research_store import ResearchStore, ResearchStoreError


class ResearchStoreTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_root = Path(self.temp_dir.name)

        self.store = ResearchStore(self.project_root)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_saves_approved_research_document(self):
        content = "# Brand Research\n\nInitial findings."

        saved_path = self.store.save(
            filename="brand-research.md",
            content=content,
            approved=True,
        )

        self.assertEqual(
            saved_path,
            self.project_root / "memory" / "research" / "brand-research.md",
        )
        self.assertEqual(saved_path.read_text(encoding="utf-8"), content)

    def test_rejects_unapproved_document(self):
        with self.assertRaises(ResearchStoreError):
            self.store.save(
                filename="brand-research.md",
                content="# Research",
                approved=False,
            )

    def test_rejects_empty_content(self):
        with self.assertRaises(ResearchStoreError):
            self.store.save(
                filename="brand-research.md",
                content="   ",
                approved=True,
            )

    def test_rejects_empty_filename(self):
        with self.assertRaises(ResearchStoreError):
            self.store.save(
                filename="",
                content="# Research",
                approved=True,
            )

    def test_rejects_non_markdown_filename(self):
        with self.assertRaises(ResearchStoreError):
            self.store.save(
                filename="research.txt",
                content="# Research",
                approved=True,
            )

    def test_rejects_path_traversal(self):
        with self.assertRaises(ResearchStoreError):
            self.store.save(
                filename="../outside.md",
                content="# Research",
                approved=True,
            )

    def test_does_not_overwrite_existing_document(self):
        self.store.save(
            filename="brand-research.md",
            content="# Original",
            approved=True,
        )

        with self.assertRaises(ResearchStoreError):
            self.store.save(
                filename="brand-research.md",
                content="# Replacement",
                approved=True,
            )

        saved_path = (
            self.project_root
            / "memory"
            / "research"
            / "brand-research.md"
        )

        self.assertEqual(
            saved_path.read_text(encoding="utf-8"),
            "# Original",
        )

    def test_creates_research_directory_when_missing(self):
        self.store.save(
            filename="brand-research.md",
            content="# Research",
            approved=True,
        )

        research_dir = (
            self.project_root / "memory" / "research"
        )

        self.assertTrue(research_dir.is_dir())


if __name__ == "__main__":
    unittest.main()
