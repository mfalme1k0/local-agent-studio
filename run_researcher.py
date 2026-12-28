from pathlib import Path

from agents.brand_researcher import BrandResearcher
from memory.project_memory import ProjectMemory
from ollama_client import OllamaClient
from tools.registry import ToolRegistry
from tools.research_save_tool import ResearchSaveTool
from tools.research_store import ResearchStore
from workflows.research_approval import ResearchApprovalWorkflow


def request_human_approval(content: str) -> bool:
    print("\n" + "=" * 60)
    print("RESEARCH REVIEW")
    print("=" * 60)
    print(content)
    print("\n" + "=" * 60)

    decision = input(
        "\nType APPROVE to save this document, or anything else to reject: "
    ).strip()

    return decision == "APPROVE"


def main():
    project_root = Path(__file__).resolve().parent

    client = OllamaClient(
        model="qwen3:1.7b",
        timeout=180,
        num_predict=512,
    )

    project_memory = ProjectMemory(project_root)

    researcher = BrandResearcher(
        client=client,
        project_memory=project_memory,
    )

    research_store = ResearchStore(project_root)
    approval_workflow = ResearchApprovalWorkflow(research_store)

    research_tool = ResearchSaveTool(
        workflow=approval_workflow,
        approval_callback=request_human_approval,
    )

    tool_registry = ToolRegistry()
    tool_registry.register(research_tool)

    task = """
Prepare an initial research brief for LOC'D.ke.

Business context:
- Bespoke dreadlock artistry.
- Artist: Brighton Serem.
- Product: premium service portfolio website.
- Primary conversion: contact through email or WhatsApp.

Address these five questions:

1. What visual qualities communicate premium dreadlock artistry?
2. What evidence helps prospective clients trust an artisan?
3. How can the website differ from a generic hair salon website?
4. What information should visitors find first?
5. What must the artist confirm before publication?

For each recommendation, explain why it matters.

Separate your response into:
- Recommendations
- Assumptions
- Questions for the artist

You have no live web access. Do not invent competitor research,
credentials, statistics, testimonials, or market findings.

This is a service portfolio, not an online shop.
"""

    print("\n=== LOC'D.ke BRAND RESEARCH ===\n")
    print("Researcher is working...\n")

    research = researcher.run(task)

    saved_path = tool_registry.execute(
        "save_research",
        {"content": research},
    )

    if saved_path is None:
        print("\nResearch rejected. Nothing was saved.")
        return

    print(f"\nResearch successfully saved to:\n{saved_path}")


if __name__ == "__main__":
    main()
