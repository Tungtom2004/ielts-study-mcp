"""
IELTS MCP Server — entry point.

Run modes:
  stdio (Claude Desktop):  python -m ielts_mcp.server --stdio
  SSE   (Claude.ai / HTTP): python -m ielts_mcp.server
"""

import sys
from fastmcp import FastMCP

from .config import settings
from .tools import register_tools
from .resources import register_resources
from .prompts import register_prompts

# ── Server instance ───────────────────────────────────────────────────────────

mcp = FastMCP(
    name="IELTS Study Server",
    instructions=(
        "An MCP server for IELTS study materials. "
        "Provides tools for reading documents, generating practice questions, "
        "and extracting vocabulary from IELTS resources."
    ),
)

# ── Register all capabilities ─────────────────────────────────────────────────

register_tools(mcp)
register_resources(mcp)
register_prompts(mcp)


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    if "--stdio" in sys.argv:
        # For Claude Desktop (local)
        mcp.run(transport="stdio")
    else:
        # For Claude.ai / remote HTTP (SSE)
        # Connect URL will be: http://<host>:<port>/sse
        mcp.run(
            transport="sse",
            host=settings.HOST,
            port=settings.PORT,
        )


if __name__ == "__main__":
    main()
