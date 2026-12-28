from pathlib import Path
import re


class ProjectMemoryError(Exception):
    """Raised when project memory cannot be loaded."""


class ProjectMemory:

    CORE_DOCUMENTS = (
        "PROJECT.md",
        "BRAND.md",
        "PRODUCT.md",
        "CONSTRAINTS.md",
        "OPEN_QUESTIONS.md",
        "DECISIONS.md",
    )

    RESEARCH_FILENAME_PATTERN = re.compile(
        r"[a-z0-9][a-z0-9._-]*\.md"
    )

    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.memory_dir = self.project_root / "memory"

    def load(self) -> str:
        """Load only the core project documents."""
        sections = []

        for filename in self.CORE_DOCUMENTS:
            document_path = self.memory_dir / filename

            if not document_path.is_file():
                raise ProjectMemoryError(
                    f"Required memory document is missing: {document_path}"
                )

            content = document_path.read_text(
                encoding="utf-8"
            ).strip()

            sections.append(
                f"<!-- Source: {filename} -->\n{content}"
            )

        return "\n\n---\n\n".join(sections)

    def load_research(self, filename: str) -> str:
        """Load one explicitly requested research document."""
        if (
            not isinstance(filename, str)
            or not self.RESEARCH_FILENAME_PATTERN.fullmatch(filename)
        ):
            raise ProjectMemoryError(
                "Research filename must be a simple lowercase Markdown filename."
            )

        research_dir = self.memory_dir / "research"
        document_path = research_dir / filename

        try:
            resolved_research_dir = research_dir.resolve(strict=True)
            resolved_document = document_path.resolve(strict=True)

            if not resolved_document.is_relative_to(
                resolved_research_dir
            ):
                raise ProjectMemoryError(
                    "Research document resolves outside the research directory."
                )

            if not resolved_document.is_file():
                raise ProjectMemoryError(
                    f"Research document is not a file: {filename}"
                )

            content = resolved_document.read_text(
                encoding="utf-8"
            ).strip()

        except ProjectMemoryError:
            raise
        except OSError as error:
            raise ProjectMemoryError(
                f"Could not load research document '{filename}': {error}"
            ) from error

        if not content:
            raise ProjectMemoryError(
                f"Research document is empty: {filename}"
            )

        return (
            f"<!-- Source: research/{filename} -->\n"
            f"{content}"
        )
