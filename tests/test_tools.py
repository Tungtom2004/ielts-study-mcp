"""Basic tests for FastMCP tools."""

import pytest
from pathlib import Path
import tempfile
import os

# Set test documents dir before importing config
os.environ["DOCUMENTS_DIR"] = str(Path(tempfile.mkdtemp()))


from ielts_mcp.tools.document_tools import list_documents, read_document, search_documents


@pytest.mark.asyncio
async def test_list_documents_empty():
    result = await list_documents()
    assert "files" in result
    assert result["files"] == []


@pytest.mark.asyncio
async def test_list_documents_with_files():
    docs_dir = os.environ["DOCUMENTS_DIR"]
    # Create a test file
    (Path(docs_dir) / "test_reading.txt").write_text("IELTS test passage.")

    result = await list_documents()
    assert result["count"] == 1
    assert result["files"][0]["name"] == "test_reading.txt"


@pytest.mark.asyncio
async def test_read_txt_document():
    docs_dir = os.environ["DOCUMENTS_DIR"]
    test_content = "The IELTS examination tests four skills."
    (Path(docs_dir) / "sample.txt").write_text(test_content)

    result = await read_document("sample.txt")
    assert "content" in result
    assert result["content"] == test_content


@pytest.mark.asyncio
async def test_read_missing_document():
    result = await read_document("nonexistent.pdf")
    assert "error" in result


@pytest.mark.asyncio
async def test_search_documents():
    docs_dir = os.environ["DOCUMENTS_DIR"]
    (Path(docs_dir) / "cambridge18_test1.txt").write_text("Cambridge IELTS 18")
    (Path(docs_dir) / "vocabulary_list.txt").write_text("vocab")

    result = await search_documents("cambridge")
    assert result["count"] >= 1
    assert any("cambridge" in r["name"].lower() for r in result["results"])
