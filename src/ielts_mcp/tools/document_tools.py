"""Document management tools — list, read, search files on disk."""

from pathlib import Path
from typing import Optional

from ..config import settings


async def list_documents(folder: Optional[str] = None) -> dict:
    """List IELTS documents and folders.

    Args:
        folder: Sub-path within the documents directory (optional).
                If None, lists the root documents directory.
    """
    base = Path(settings.DOCUMENTS_DIR)
    target = (base / folder) if folder else base

    if not target.exists():
        return {"error": f"Folder not found: {folder or '/'}", "files": []}

    files = []
    for p in sorted(target.iterdir()):
        entry = {
            "name": p.name,
            "type": "folder" if p.is_dir() else "file",
            "path": str(p.relative_to(base)),
        }
        if p.is_file():
            entry["size_kb"] = round(p.stat().st_size / 1024, 1)
            entry["extension"] = p.suffix.lower()
        files.append(entry)

    return {
        "folder": str(target.relative_to(base)) if folder else "/",
        "count": len(files),
        "files": files,
    }


async def read_document(path: str) -> dict:
    """Read the text content of a document (PDF, DOCX, or TXT).

    Args:
        path: Relative path from the documents directory root.
              Example: "Cambridge/cam18_reading_test1.pdf"
    """
    full_path = Path(settings.DOCUMENTS_DIR) / path

    if not full_path.exists():
        return {"error": f"File not found: {path}"}

    size_bytes = full_path.stat().st_size
    if size_bytes > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        return {"error": f"File exceeds {settings.MAX_FILE_SIZE_MB} MB limit"}

    suffix = full_path.suffix.lower()

    # ── Plain text ────────────────────────────────────────
    if suffix == ".txt":
        content = full_path.read_text(encoding="utf-8", errors="replace")
        return {"path": path, "content": content, "format": "txt"}

    # ── PDF ───────────────────────────────────────────────
    if suffix == ".pdf":
        try:
            import pymupdf  # fitz
            doc = pymupdf.open(str(full_path))
            pages = [page.get_text() for page in doc]
            return {
                "path": path,
                "content": "\n\n".join(pages),
                "pages": len(pages),
                "format": "pdf",
            }
        except ImportError:
            return {"error": "pymupdf not installed. Run: pip install pymupdf"}

    # ── DOCX ─────────────────────────────────────────────
    if suffix == ".docx":
        try:
            from docx import Document
            doc = Document(str(full_path))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return {
                "path": path,
                "content": "\n".join(paragraphs),
                "paragraphs": len(paragraphs),
                "format": "docx",
            }
        except ImportError:
            return {"error": "python-docx not installed. Run: pip install python-docx"}

    return {"error": f"Unsupported file type: {suffix}. Supported: .txt .pdf .docx"}


async def search_documents(query: str, max_results: int = 10) -> dict:
    """Search for documents by filename.

    Args:
        query: Search string (matched against file names, case-insensitive).
        max_results: Maximum number of results to return (default 10).
    """
    base = Path(settings.DOCUMENTS_DIR)
    if not base.exists():
        return {"error": f"Documents directory not found: {settings.DOCUMENTS_DIR}", "results": []}

    q = query.lower()
    results = []

    for p in sorted(base.rglob("*")):
        if p.is_file() and q in p.name.lower():
            results.append({
                "name": p.name,
                "path": str(p.relative_to(base)),
                "size_kb": round(p.stat().st_size / 1024, 1),
                "extension": p.suffix.lower(),
            })
        if len(results) >= max_results:
            break

    return {"query": query, "count": len(results), "results": results}
