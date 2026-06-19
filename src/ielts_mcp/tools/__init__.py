from fastmcp import FastMCP

from .document_tools import list_documents, read_document, search_documents
from .analysis_tools import analyze_text, generate_questions, extract_vocabulary
from .gdrive_tools import gdrive_list_files, gdrive_read_file, gdrive_search, gdrive_list_folder


def register_tools(mcp: FastMCP) -> None:
    # ── Local file tools (cần DOCUMENTS_DIR) ─────────────────────────────────
    mcp.tool()(list_documents)
    mcp.tool()(read_document)
    mcp.tool()(search_documents)

    # ── Google Drive tools (cần credentials.json) ─────────────────────────────
    mcp.tool()(gdrive_list_files)
    mcp.tool()(gdrive_read_file)
    mcp.tool()(gdrive_search)
    mcp.tool()(gdrive_list_folder)

    # ── AI analysis tools (cần Azure OpenAI) ─────────────────────────────────
    mcp.tool()(analyze_text)
    mcp.tool()(generate_questions)
    mcp.tool()(extract_vocabulary)
