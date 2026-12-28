import re

from tools.research_store import ResearchStore


class ResearchApprovalWorkflow:

    def __init__(self, store: ResearchStore):
        self.store = store

    def run(
        self,
        content: str,
        approval_callback,
    ):
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Research content cannot be empty.")

        if not callable(approval_callback):
            raise ValueError("A valid approval callback is required.")

        approved = approval_callback(content)

        if approved is not True:
            return None

        filename = self._generate_filename(content)

        return self.store.save(
            filename=filename,
            content=content,
            approved=True,
        )

    @staticmethod
    def _generate_filename(content: str) -> str:
        heading = next(
            (
                line.lstrip("#").strip()
                for line in content.splitlines()
                if line.startswith("#")
            ),
            "research",
        )

        # Remove apostrophes, then normalize other punctuation.
        heading = re.sub(r"['’]", "", heading)
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", heading)
        slug = slug.strip("-").lower()

        if not slug:
            slug = "research"

        return f"{slug}.md"
