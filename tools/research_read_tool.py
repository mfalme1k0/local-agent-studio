from memory.project_memory import ProjectMemory


class ResearchReadTool:

    input_schema = {
        "properties": {
            "filename": {"type": "string"},
        },
        "required": ["filename"],
        "additionalProperties": False,
    }

    name = "read_research"
    description = (
        "Read one existing research document from project research memory. "
        "Accepts a lowercase Markdown filename, not a filesystem path."
    )

    def __init__(self, project_memory: ProjectMemory):
        if not isinstance(project_memory, ProjectMemory):
            raise ValueError(
                "A valid ProjectMemory instance is required."
            )

        self.project_memory = project_memory

    def execute(self, arguments: dict) -> str:
        if not isinstance(arguments, dict):
            raise ValueError(
                "Tool arguments must be provided as a dictionary."
            )

        filename = arguments.get("filename")

        if not isinstance(filename, str) or not filename.strip():
            raise ValueError(
                "A non-empty research filename is required."
            )

        return self.project_memory.load_research(filename)
