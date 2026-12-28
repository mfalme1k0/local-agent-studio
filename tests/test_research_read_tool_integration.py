import tempfile
import unittest
from pathlib import Path

from memory.project_memory import ProjectMemory
from tools.registry import ToolRegistry
from tools.research_read_tool import ResearchReadTool


class ResearchReadToolIntegrationTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        research_dir = self.root / "memory" / "research"
        research_dir.mkdir(parents=True)

        self.document = research_dir / "brand-research.md"
        self.original_content = (
            "# Brand Research\nPremium positioning."
        )
        self.document.write_text(
            self.original_content,
            encoding="utf-8",
        )

        memory = ProjectMemory(self.root)
        self.registry = ToolRegistry()
        self.registry.register(ResearchReadTool(memory))

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_reads_research_through_tool_registry(self):
        result = self.registry.execute(
            "read_research",
            {"filename": "brand-research.md"},
        )

        self.assertIn("Premium positioning.", result)

    def test_read_operation_does_not_modify_document(self):
        self.registry.execute(
            "read_research",
            {"filename": "brand-research.md"},
        )

        self.assertEqual(
            self.document.read_text(encoding="utf-8"),
            self.original_content,
        )

    def test_registry_lists_research_read_tool(self):
        registered_tools = self.registry.list_tools()

        self.assertIn(
            {
                "name": "read_research",
                "description": ResearchReadTool.description,
                "input_schema": ResearchReadTool.input_schema,
            },
            registered_tools,
        )

    def test_unknown_tool_is_rejected(self):
        with self.assertRaises(Exception):
            self.registry.execute(
                "read_unknown",
                {"filename": "brand-research.md"},
            )


if __name__ == "__main__":
    unittest.main()
