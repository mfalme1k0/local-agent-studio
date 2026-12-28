from workflows.research_approval import ResearchApprovalWorkflow


class ResearchSaveTool:

    input_schema = {
        "properties": {
            "content": {"type": "string"},
        },
        "required": ["content"],
        "additionalProperties": False,
    }

    name = "save_research"
    description = (
        "Submit a research document for human approval and, "
        "if approved, save it to project research memory."
    )

    def __init__(
        self,
        workflow: ResearchApprovalWorkflow,
        approval_callback,
    ):
        if not callable(approval_callback):
            raise ValueError("A valid approval callback is required.")

        self.workflow = workflow
        self.approval_callback = approval_callback

    def execute(self, arguments: dict):
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a dictionary.")

        content = arguments.get("content")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Research content must be a non-empty string.")

        return self.workflow.run(
            content=content,
            approval_callback=self.approval_callback,
        )
