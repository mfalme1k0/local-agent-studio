import re
from pathlib import Path


class ResearchStoreError(Exception):
    """Raised when a research document cannot be safely stored."""


class ResearchStore:

    FILENAME_PATTERN = re.compile(
        r"[a-z0-9][a-z0-9._-]*\.md"
    )

    def __init__(self, project_root: Path):
        self.project_root = Path(project_root).resolve()

    def save(
        self,
        filename: str,
        content: str,
        approved: bool = False,
    ) -> Path:
        if approved is not True:
            raise ResearchStoreError(
                "Human approval is required before saving research."
            )

        if not isinstance(filename, str) or not filename:
            raise ResearchStoreError(
                "A valid filename is required."
            )

        if not self.FILENAME_PATTERN.fullmatch(filename):
            raise ResearchStoreError(
                "Filename must be a simple lowercase Markdown filename."
            )

        if not isinstance(content, str) or not content.strip():
            raise ResearchStoreError(
                "Research content cannot be empty."
            )

        research_dir = (
            self.project_root / "memory" / "research"
        )

        try:
            research_dir.mkdir(parents=True, exist_ok=True)

            resolved_dir = research_dir.resolve(strict=True)

            if not resolved_dir.is_relative_to(self.project_root):
                raise ResearchStoreError(
                    "Research directory resolves outside the project."
                )

            destination = resolved_dir / filename

            # Exclusive creation prevents accidental overwriting.
            with destination.open(
                mode="x",
                encoding="utf-8",
            ) as document:
                document.write(content)

            return destination

        except ResearchStoreError:
            raise
        except FileExistsError as error:
            raise ResearchStoreError(
                f"Research document already exists: {filename}"
            ) from error
        except OSError as error:
            raise ResearchStoreError(
                f"Could not save research document: {error}"
            ) from error
