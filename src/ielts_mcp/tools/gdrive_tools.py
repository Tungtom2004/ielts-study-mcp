"""
Google Drive tools — kết nối thẳng đến Drive qua OAuth 2.0.

Lần đầu chạy: mở browser để authenticate, lưu token vào ~/.ielts_mcp/token.json
Các lần sau: tự dùng lại token (auto-refresh khi hết hạn).
"""

import io
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# ── Paths & scopes ────────────────────────────────────────────────────────────

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
MCP_DIR = Path.home() / ".ielts_mcp"
TOKEN_PATH = MCP_DIR / "token.json"
CREDS_PATH = MCP_DIR / "credentials.json"

# MIME types của Google Workspace docs
GOOGLE_MIME = {
    "application/vnd.google-apps.document":     "text/plain",
    "application/vnd.google-apps.spreadsheet":  "text/csv",
    "application/vnd.google-apps.presentation": "text/plain",
}


# ── Auth helper ───────────────────────────────────────────────────────────────

def _get_service():
    """Trả về authenticated Drive service. Mở browser auth lần đầu."""
    if not CREDS_PATH.exists():
        raise RuntimeError(
            f"Không tìm thấy credentials.json tại: {CREDS_PATH}\n"
            "Hướng dẫn:\n"
            "1. Vào https://console.cloud.google.com\n"
            "2. Tạo project → Enable 'Google Drive API'\n"
            "3. Credentials → OAuth 2.0 Client ID → Desktop app → Download\n"
            f"4. Đổi tên thành 'credentials.json' → copy vào {MCP_DIR}"
        )

    creds = None

    # Load token đã lưu
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    # Refresh hoặc auth mới
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDS_PATH), SCOPES)
            # Mở browser để user authorize
            creds = flow.run_local_server(port=0)

        # Lưu token cho lần sau
        MCP_DIR.mkdir(parents=True, exist_ok=True)
        TOKEN_PATH.write_text(creds.to_json())

    return build("drive", "v3", credentials=creds, cache_discovery=False)


def _download_bytes(service, file_id: str) -> bytes:
    """Download binary content của file về memory."""
    buf = io.BytesIO()
    request = service.files().get_media(fileId=file_id)
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    buf.seek(0)
    return buf.read()


# ── Tools ─────────────────────────────────────────────────────────────────────

async def gdrive_list_files(
    query: str = "IELTS",
    folder_id: Optional[str] = None,
    max_results: int = 20,
) -> dict:
    """Liệt kê file/folder trên Google Drive theo từ khóa tìm kiếm.

    Args:
        query: Từ khóa tìm trong tên file (mặc định "IELTS").
        folder_id: Chỉ tìm trong folder cụ thể (để trống = toàn bộ Drive).
        max_results: Số kết quả tối đa (mặc định 20).
    """
    try:
        service = _get_service()
    except RuntimeError as e:
        return {"error": str(e), "files": []}

    q_parts = [f"name contains '{query}'", "trashed = false"]
    if folder_id:
        q_parts.append(f"'{folder_id}' in parents")

    result = service.files().list(
        q=" and ".join(q_parts),
        pageSize=max_results,
        fields="files(id, name, mimeType, size, modifiedTime, parents)",
    ).execute()

    files = result.get("files", [])

    # Format output gọn hơn
    formatted = []
    for f in files:
        mime = f.get("mimeType", "")
        formatted.append({
            "id":       f["id"],
            "name":     f["name"],
            "type":     "folder" if mime == "application/vnd.google-apps.folder" else "file",
            "mimeType": mime,
            "size_kb":  round(int(f.get("size", 0)) / 1024, 1),
            "modified": f.get("modifiedTime", ""),
        })

    return {"files": formatted, "count": len(formatted), "query": query}


async def gdrive_read_file(file_id: str) -> dict:
    """Đọc nội dung text của một file từ Google Drive.

    Hỗ trợ: Google Docs, PDF, DOCX, TXT, Google Sheets (CSV), Slides.

    Args:
        file_id: ID của file (lấy từ gdrive_list_files hoặc URL Drive).
    """
    try:
        service = _get_service()
    except RuntimeError as e:
        return {"error": str(e)}

    # Lấy metadata
    meta = service.files().get(
        fileId=file_id, fields="name, mimeType, size"
    ).execute()
    name     = meta.get("name", "unknown")
    mime     = meta.get("mimeType", "")
    size_mb  = int(meta.get("size", 0)) / (1024 * 1024)

    if size_mb > 20:
        return {"error": f"File quá lớn ({size_mb:.1f} MB). Tối đa 20 MB."}

    # ── Google Workspace (Docs/Sheets/Slides) → export text ──────────────────
    if mime in GOOGLE_MIME:
        export_mime = GOOGLE_MIME[mime]
        data = service.files().export(
            fileId=file_id, mimeType=export_mime
        ).execute()
        content = data.decode("utf-8") if isinstance(data, bytes) else data
        return {"name": name, "content": content, "format": mime.split(".")[-1]}

    # ── PDF ───────────────────────────────────────────────────────────────────
    if mime == "application/pdf":
        raw = _download_bytes(service, file_id)
        try:
            import pymupdf
            doc   = pymupdf.open(stream=raw, filetype="pdf")
            pages = [page.get_text() for page in doc]
            return {
                "name": name,
                "content": "\n\n".join(pages),
                "pages": len(pages),
                "format": "pdf",
            }
        except ImportError:
            return {"error": "Cần cài pymupdf: pip install pymupdf"}

    # ── DOCX ──────────────────────────────────────────────────────────────────
    if mime == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        raw = _download_bytes(service, file_id)
        try:
            from docx import Document
            doc  = Document(io.BytesIO(raw))
            text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
            return {"name": name, "content": text, "format": "docx"}
        except ImportError:
            return {"error": "Cần cài python-docx: pip install python-docx"}

    # ── Plain text ────────────────────────────────────────────────────────────
    if mime.startswith("text/"):
        raw = _download_bytes(service, file_id)
        return {"name": name, "content": raw.decode("utf-8", errors="replace"), "format": "txt"}

    return {"error": f"Định dạng chưa hỗ trợ: {mime}", "name": name}


async def gdrive_search(query: str, max_results: int = 10) -> dict:
    """Tìm kiếm file IELTS trên Drive theo tên.

    Args:
        query: Từ khóa tìm (vd: "Cambridge 18", "writing task 2").
        max_results: Số kết quả trả về (mặc định 10).
    """
    return await gdrive_list_files(query=query, max_results=max_results)


async def gdrive_list_folder(folder_id: str) -> dict:
    """Liệt kê tất cả file bên trong một folder cụ thể.

    Args:
        folder_id: ID của folder (lấy từ gdrive_list_files).
    """
    try:
        service = _get_service()
    except RuntimeError as e:
        return {"error": str(e), "files": []}

    result = service.files().list(
        q=f"'{folder_id}' in parents and trashed = false",
        pageSize=50,
        fields="files(id, name, mimeType, size, modifiedTime)",
    ).execute()

    files = result.get("files", [])
    formatted = [
        {
            "id":       f["id"],
            "name":     f["name"],
            "type":     "folder" if f["mimeType"] == "application/vnd.google-apps.folder" else "file",
            "mimeType": f["mimeType"],
            "size_kb":  round(int(f.get("size", 0)) / 1024, 1),
        }
        for f in files
    ]

    return {"files": formatted, "count": len(formatted), "folder_id": folder_id}
