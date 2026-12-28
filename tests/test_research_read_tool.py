import tempfile
import unittest
from pathlib import Path

from memory.project_memory import ProjectMemory, ProjectMemoryError
from tools.research_read_tool import ResearchReadTool


class ResearchReadToolTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        self.research_dir = self.root / "memory" / "research"
        self.research_dir.mkdir(parents=True)

        self.document = self.research_dir / "brand-research.md"
        self.document.write_text(
            "# Brand Research\nPremium positioning.",
            encoding="utf-8",
        )

        self.memory = ProjectMemory(self.root)
        self.tool = ResearchReadTool(self.memory)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_has_expected_tool_metadata(self):
        self.assertEqual(self.tool.name, "read_research")
        self.assertTrue(self.tool.description.strip())

    def test_reads_requested_research_document(self):
        result = self.tool.execute({
            "filename": "brand-research.md"
        })

        self.assertIn("# Brand Research", result)
        self.assertIn("Premium positioning.", result)

    def test_returns_source_information(self):
        result = self.tool.execute({
            "filename": "brand-research.md"
        })

        self.assertIn("research/brand-research.md", result)

    def test_rejects_non_dictionary_arguments(self):
        with self.assertRaises(ValueError):
            self.tool.execute("brand-research.md")

    def test_rejects_missing_filename(self):
        with self.assertRaises(ValueError):
            self.tool.execute({})

    def test_rejects_non_string_filename(self):
        with self.assertRaises(ValueError):
            self.tool.execute({"filename": 123})

    def test_propagates_missing_document_error(self):
        with self.assertRaises(ProjectMemoryError):
            self.tool.execute({
                "filename": "missing.md"
            })

    def test_propagates_unsafe_filename_error(self):
        with self.assertRaises(ProjectMemoryError):
            self.tool.execute({
                "filename": "../PROJECT.md"
            })


if __name__ == "__main__":
    unittest.main()
