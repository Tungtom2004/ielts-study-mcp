"""MCP Prompts — reusable prompt templates exposed to Claude."""

from fastmcp import FastMCP


def register_prompts(mcp: FastMCP) -> None:

    @mcp.prompt()
    def ielts_tutor(target_band: str = "7.0") -> str:
        """IELTS tutor persona targeting a specific band score."""
        return (
            f"You are an experienced IELTS tutor helping a student reach Band {target_band}. "
            "Provide clear, encouraging feedback. Highlight strengths before suggesting improvements. "
            "Always give concrete examples and IELTS-specific strategies. "
            "Use academic vocabulary in your explanations."
        )

    @mcp.prompt()
    def question_generator(passage: str, question_type: str = "multiple_choice") -> str:
        """Prompt for generating IELTS questions from a passage."""
        return (
            f"Generate 4 IELTS Reading '{question_type}' questions from the passage below.\n"
            "Format each question with options A–D and mark the correct answer.\n\n"
            f"Passage:\n{passage[:800]}"
        )

    @mcp.prompt()
    def essay_feedback(essay: str, task_type: str = "Task 2") -> str:
        """Prompt for detailed IELTS Writing feedback."""
        return (
            f"Evaluate this IELTS Academic Writing {task_type} essay against the 4 official criteria:\n"
            "Task Achievement, Coherence & Cohesion, Lexical Resource, Grammatical Range & Accuracy.\n"
            "Give a band estimate (0.5 increments) and specific improvement suggestions.\n\n"
            f"Essay:\n{essay}"
        )
