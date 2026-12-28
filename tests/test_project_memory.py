import tempfile
import unittest
from pathlib import Path

from memory.project_memory import ProjectMemory, ProjectMemoryError


class ProjectMemoryTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.memory_dir = self.root / "memory"
        self.research_dir = self.memory_dir / "research"
        self.research_dir.mkdir(parents=True)

        documents = {
            "PROJECT.md": "# Project\nLOC'D.ke portfolio.",
            "BRAND.md": "# Brand\nBespoke dreadlock artistry.",
            "PRODUCT.md": "# Product\nPremium service portfolio.",
            "CONSTRAINTS.md": "# Constraints\nNo invented claims.",
            "OPEN_QUESTIONS.md": "# Questions\nConfirm WhatsApp number.",
            "DECISIONS.md": "# Decisions\nMarkdown memory.",
        }

        for filename, content in documents.items():
            (self.memory_dir / filename).write_text(
                content,
                encoding="utf-8",
            )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_loads_all_core_documents(self):
        memory = ProjectMemory(self.root)

        context = memory.load()

        expected_content = [
            "LOC'D.ke portfolio.",
            "Bespoke dreadlock artistry.",
            "Premium service portfolio.",
            "No invented claims.",
            "Confirm WhatsApp number.",
            "Markdown memory.",
        ]

        for content in expected_content:
            with self.subTest(content=content):
                self.assertIn(content, context)

    def test_loads_core_documents_in_defined_order(self):
        memory = ProjectMemory(self.root)

        context = memory.load()

        positions = [
            context.index("# Project"),
            context.index("# Brand"),
            context.index("# Product"),
            context.index("# Constraints"),
            context.index("# Questions"),
            context.index("# Decisions"),
        ]

        self.assertEqual(positions, sorted(positions))

    def test_core_memory_excludes_archived_research(self):
        research_file = self.research_dir / "research-brief.md"
        research_file.write_text(
            "# Research Brief\nArchived research content.",
            encoding="utf-8",
        )

        memory = ProjectMemory(self.root)

        context = memory.load()

        self.assertNotIn("Archived research content.", context)

    def test_loads_an_explicitly_requested_research_document(self):
        research_file = self.research_dir / "brand-research.md"
        research_file.write_text(
            "# Brand Research\nPremium positioning.",
            encoding="utf-8",
        )

        memory = ProjectMemory(self.root)

        context = memory.load_research("brand-research.md")

        self.assertIn("Brand Research", context)
        self.assertIn("Premium positioning.", context)
        self.assertIn("research/brand-research.md", context)

    def test_missing_research_document_raises_error(self):
        memory = ProjectMemory(self.root)

        with self.assertRaises(ProjectMemoryError):
            memory.load_research("missing.md")

    def test_rejects_research_path_traversal(self):
        memory = ProjectMemory(self.root)

        with self.assertRaises(ProjectMemoryError):
            memory.load_research("../PROJECT.md")

    def test_missing_core_document_raises_error(self):
        (self.memory_dir / "BRAND.md").unlink()

        memory = ProjectMemory(self.root)

        with self.assertRaises(ProjectMemoryError):
            memory.load()


if __name__ == "__main__":
    unittest.main()
