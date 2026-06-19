"""MCP Resources — static data Claude can read via ielts:// URIs."""

from fastmcp import FastMCP


def register_resources(mcp: FastMCP) -> None:

    @mcp.resource("ielts://band-descriptors")
    def band_descriptors() -> str:
        """IELTS band score descriptors (1–9)."""
        return """
Band 9  - Expert user: full command, accurate, fluent, appropriate
Band 8  - Very good user: occasional inaccuracies in unfamiliar situations
Band 7  - Good user: generally handles complex language, some misunderstandings
Band 6.5 - Competent user: basic command, notable inaccuracies
Band 6  - Competent user: generally effective, some inaccuracies
Band 5.5 - Modest user: partial command, handles overall meaning
Band 5  - Modest user: limited command, many mistakes
        """.strip()

    @mcp.resource("ielts://task-types")
    def task_types() -> str:
        """IELTS Academic task formats and timing."""
        return """
Reading : 3 passages · 40 questions · 60 min
Writing : Task 1 (graph/chart 150w) + Task 2 (essay 250w) · 60 min
Listening: 4 sections · 40 questions · ~30 min + 10 min transfer
Speaking : Part 1 (intro) + Part 2 (cue card) + Part 3 (discussion) · 11–14 min
        """.strip()

    @mcp.resource("ielts://writing-criteria")
    def writing_criteria() -> str:
        """IELTS Academic Writing marking criteria."""
        return """
Task Achievement (25%): addresses all parts, clear position, relevant support
Coherence & Cohesion (25%): logical structure, paragraphing, cohesive devices
Lexical Resource (25%): vocabulary range, accuracy, collocations
Grammatical Range & Accuracy (25%): sentence variety, error frequency
        """.strip()
