import io
import re

from fastmcp import FastMCP
from mcp.types import ToolAnnotations

from canvas_mcp.core.cache import get_course_id
from canvas_mcp.core.client import canvas_authenticated_client, make_canvas_request
from canvas_mcp.core.untrusted_content import fence_untrusted
from canvas_mcp.core.validation import validate_params
from canvas_mcp.tools.courses import strip_html_tags

FILE_ID_PATTERNS = [
    r"/files/(\d+)",
    r"[?&]file_id=(\d+)",
    r"instructure_file_link.*?id_(\d+)",
]

TEXT_EXTENSIONS = {".txt", ".md", ".csv", ".html", ".htm"}


def find_file_ids(html_content: str) -> list[int]:
    seen: list[int] = []
    for pattern in FILE_ID_PATTERNS:
        for match in re.finditer(pattern, html_content or "", re.IGNORECASE):
            file_id = int(match.group(1))
            if file_id not in seen:
                seen.append(file_id)
    return seen


def extract_text(data: bytes, filename: str, content_type: str) -> str | None:
    lower = (filename or "").lower()
    if lower.endswith(".pdf") or "pdf" in (content_type or ""):
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages).strip()
    if lower.endswith(".docx"):
        from docx import Document

        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.append("\t".join(cell.text for cell in row.cells))
        return "\n".join(parts).strip()
    if lower.endswith(".pptx"):
        from pptx import Presentation

        prs = Presentation(io.BytesIO(data))
        parts: list[str] = []
        for index, slide in enumerate(prs.slides, start=1):
            parts.append(f"[Slide {index}]")
            for shape in slide.shapes:
                if shape.has_text_frame:
                    parts.append(shape.text_frame.text)
                if shape.has_table:
                    for row in shape.table.rows:
                        parts.append("\t".join(cell.text for cell in row.cells))
        return "\n".join(parts).strip()
    if lower.endswith(".xlsx"):
        from openpyxl import load_workbook

        wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        parts = []
        for sheet in wb.worksheets:
            parts.append(f"[Sheet: {sheet.title}]")
            for row in sheet.iter_rows(values_only=True):
                values = ["" if v is None else str(v) for v in row]
                if any(values):
                    parts.append("\t".join(values))
        return "\n".join(parts).strip()
    ext = "." + lower.rsplit(".", 1)[-1] if "." in lower else ""
    if ext in TEXT_EXTENSIONS or (content_type or "").startswith("text/"):
        text = data.decode("utf-8", errors="ignore")
        if ext in {".html", ".htm"}:
            text = strip_html_tags(text)
        return text.strip()
    return None


async def fetch_file(course_id: str, file_id: str | int) -> tuple[dict, bytes | str]:
    info = await make_canvas_request("get", f"/courses/{course_id}/files/{file_id}")
    if isinstance(info, dict) and "error" in info:
        return info, f"Error getting file info: {info['error']}"
    url = info.get("url")
    if not url:
        return info, "Error: No download URL available for this file."
    buffer = bytearray()
    async with canvas_authenticated_client() as client:
        async with client.stream("GET", url, follow_redirects=True) as response:
            response.raise_for_status()
            async for chunk in response.aiter_bytes(chunk_size=8192):
                buffer.extend(chunk)
    return info, bytes(buffer)


def chunk(text: str, max_chars: int, char_offset: int) -> str:
    total = len(text)
    piece = text[char_offset : char_offset + max_chars]
    note = f"\n\n[Showing chars {char_offset}-{char_offset + len(piece)} of {total}."
    if char_offset + len(piece) < total:
        note += f" Call again with char_offset={char_offset + len(piece)} to continue.]"
    else:
        note += "]"
    return piece + note


def register_assignment_reader_tools(mcp: FastMCP) -> None:
    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
    @validate_params
    async def get_assignment_attachments(
        course_identifier: str | int, assignment_id: str | int
    ) -> str:
        course_id = await get_course_id(course_identifier)
        response = await make_canvas_request(
            "get", f"/courses/{course_id}/assignments/{assignment_id}"
        )
        if isinstance(response, dict) and "error" in response:
            return f"Error fetching assignment: {response['error']}"
        description = response.get("description") or ""
        file_ids = find_file_ids(description)
        if not file_ids:
            return "No attached or linked files found in this assignment's description."
        lines = [f"Files linked from assignment '{response.get('name', '')}':"]
        for file_id in file_ids:
            info = await make_canvas_request(
                "get", f"/courses/{course_id}/files/{file_id}"
            )
            if isinstance(info, dict) and "error" not in info:
                name = info.get("display_name") or info.get("filename", "unknown")
                lines.append(
                    f"  File ID: {file_id} | {name} | {info.get('content-type', 'unknown')} | {info.get('size', 0)} bytes"
                )
            else:
                lines.append(f"  File ID: {file_id} | (metadata unavailable)")
        return "\n".join(lines)

    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
    @validate_params
    async def extract_course_file_text(
        course_identifier: str | int,
        file_id: str | int,
        max_chars: int = 30000,
        char_offset: int = 0,
    ) -> str:
        course_id = await get_course_id(course_identifier)
        info, data = await fetch_file(course_id, file_id)
        if isinstance(data, str):
            return data
        filename = info.get("display_name") or info.get("filename", f"file_{file_id}")
        content_type = info.get("content-type", "unknown")
        try:
            text = extract_text(data, filename, content_type)
        except Exception as e:
            return f"Error extracting text from '{filename}': {e}"
        if text is None:
            return (
                f"'{filename}' ({content_type}) is not a text-extractable type. "
                "Use download_course_file to save it locally and open it directly."
            )
        if not text:
            return (
                f"No extractable text in '{filename}'. It may be a scanned/image-based "
                "document; download it and view it directly."
            )
        header = f"Text from {filename} ({content_type}):\n\n"
        return header + fence_untrusted(chunk(text, max_chars, char_offset), "course file text")

    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
    @validate_params
    async def read_assignment_with_attachments(
        course_identifier: str | int,
        assignment_id: str | int,
        max_chars_per_file: int = 15000,
    ) -> str:
        course_id = await get_course_id(course_identifier)
        response = await make_canvas_request(
            "get", f"/courses/{course_id}/assignments/{assignment_id}"
        )
        if isinstance(response, dict) and "error" in response:
            return f"Error fetching assignment: {response['error']}"
        description_html = response.get("description") or ""
        sections = [
            f"Assignment: {response.get('name', 'Untitled')}",
            f"Due: {response.get('due_at') or 'No due date'}",
            f"Points: {response.get('points_possible', 'N/A')}",
            f"Submission types: {', '.join(response.get('submission_types') or [])}",
            "",
            "Instructions:",
            fence_untrusted(strip_html_tags(description_html) or "(no description)", "assignment description"),
        ]
        file_ids = find_file_ids(description_html)
        if not file_ids:
            sections.append("\nNo attached or linked files in the instructions.")
        for file_id in file_ids:
            info, data = await fetch_file(course_id, file_id)
            filename = info.get("display_name") or info.get("filename", f"file_{file_id}")
            sections.append(f"\n--- Attached file: {filename} (ID: {file_id}) ---")
            if isinstance(data, str):
                sections.append(data)
                continue
            try:
                text = extract_text(data, filename, info.get("content-type", ""))
            except Exception as e:
                sections.append(f"Error extracting text: {e}")
                continue
            if text:
                sections.append(fence_untrusted(chunk(text, max_chars_per_file, 0), "attached file text"))
            elif text is None:
                sections.append(
                    "Not a text-extractable type. Use download_course_file to save it locally and open it directly."
                )
            else:
                sections.append(
                    "No extractable text (possibly scanned/image-based). Download it and view it directly."
                )
        return "\n".join(sections)
