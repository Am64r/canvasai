import json
import pathlib
import re
import sqlite3

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pypdf import PdfReader

from canvas_mcp.core.untrusted_content import fence_untrusted
from canvas_mcp.core.validation import validate_params

ROOT = pathlib.Path(__file__).parent
_indexed: set[str] = set()


def library_dir() -> pathlib.Path:
    active_file = ROOT / "schools" / "active.txt"
    school = active_file.read_text().strip() if active_file.exists() else "ciee"
    return ROOT / "schools" / school / "references" / "books"


def slugify(stem: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")
    return slug[:80] or "book"


def sidecar_config(base: pathlib.Path) -> dict:
    config_path = base / "books.json"
    if config_path.exists():
        return json.loads(config_path.read_text(encoding="utf-8"))
    return {}


def discover_pdfs(base: pathlib.Path) -> dict[str, pathlib.Path]:
    found: dict[str, pathlib.Path] = {}
    if base.exists():
        for pdf in sorted(base.glob("*.pdf")):
            found[slugify(pdf.stem)] = pdf
    return found


def ensure_indexed(slug: str, pdf_path: pathlib.Path) -> dict:
    base = library_dir()
    index_dir = base / ".index" / slug
    index_dir.mkdir(parents=True, exist_ok=True)
    meta_path = index_dir / "metadata.json"
    stat = pdf_path.stat()
    if slug in _indexed and meta_path.exists():
        return json.loads(meta_path.read_text(encoding="utf-8"))
    if meta_path.exists():
        existing = json.loads(meta_path.read_text(encoding="utf-8"))
        if (
            existing.get("source_size") == stat.st_size
            and existing.get("source_mtime") == int(stat.st_mtime)
        ):
            _indexed.add(slug)
            return existing
    reader = PdfReader(str(pdf_path))
    pages = [
        {"page": i, "text": page.extract_text() or ""}
        for i, page in enumerate(reader.pages, start=1)
    ]
    with open(index_dir / "pages.jsonl", "w", encoding="utf-8") as f:
        for p in pages:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    db_path = index_dir / "index.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE VIRTUAL TABLE pages USING fts5(page UNINDEXED, text)")
    conn.executemany(
        "INSERT INTO pages (page, text) VALUES (?, ?)",
        [(str(p["page"]), p["text"]) for p in pages],
    )
    conn.commit()
    conn.close()
    overrides = sidecar_config(base).get(slug, {})
    pdf_meta = reader.metadata or {}
    metadata = {
        "slug": slug,
        "title": overrides.get("title") or pdf_meta.get("/Title") or pdf_path.stem,
        "file": pdf_path.name,
        "total_pages": len(pages),
        "total_chars": sum(len(p["text"]) for p in pages),
        "printed_page_offset": overrides.get("printed_page_offset", 0),
        "source_size": stat.st_size,
        "source_mtime": int(stat.st_mtime),
    }
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    _indexed.add(slug)
    return metadata


def resolve(slug: str | None) -> tuple[str, pathlib.Path] | None:
    pdfs = discover_pdfs(library_dir())
    if slug and slug in pdfs:
        return slug, pdfs[slug]
    if slug is None and len(pdfs) == 1:
        only = next(iter(pdfs))
        return only, pdfs[only]
    return None


def printed(page: int, offset: int) -> str:
    if offset and page > offset:
        return f" (printed p. {page - offset})"
    return ""


def register_book_tools(mcp: FastMCP) -> None:
    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
    @validate_params
    async def list_local_books() -> str:
        pdfs = discover_pdfs(library_dir())
        if not pdfs:
            return (
                "No textbooks found. Drop PDF files into the active school's "
                "references/books folder and call this again."
            )
        lines = ["Local books available to search:"]
        for slug, pdf in pdfs.items():
            meta = ensure_indexed(slug, pdf)
            lines.append(
                f"  {slug} | {meta['title']} | {meta['total_pages']} pages | file: {meta['file']}"
            )
        return "\n".join(lines)

    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
    @validate_params
    async def search_local_book(
        query: str, book_slug: str | None = None, max_results: int = 8
    ) -> str:
        resolved = resolve(book_slug)
        if resolved is None:
            return "Book not found or ambiguous. Call list_local_books to see available slugs."
        slug, pdf = resolved
        book_dir = library_dir() / ".index" / slug
        meta = ensure_indexed(slug, pdf)
        offset = meta.get("printed_page_offset", 0)
        terms = [t for t in re.findall(r"\w+", query.lower()) if len(t) > 2]
        if not terms:
            return "Query too short. Give at least one word with 3+ letters."
        limit = max(1, min(max_results, 20))
        conn = sqlite3.connect(book_dir / "index.sqlite")
        try:
            rows = conn.execute(
                "SELECT page, text FROM pages WHERE pages MATCH ? ORDER BY rank LIMIT ?",
                (" AND ".join(f'"{t}"' for t in terms), limit),
            ).fetchall()
            if not rows:
                rows = conn.execute(
                    "SELECT page, text FROM pages WHERE pages MATCH ? ORDER BY rank LIMIT ?",
                    (" OR ".join(f'"{t}"' for t in terms), limit),
                ).fetchall()
        finally:
            conn.close()
        if not rows:
            return f"No matches for '{query}' in {meta['title']}."
        out = [f"Matches for '{query}' in {meta['title']}:"]
        for page_str, text in rows:
            page = int(page_str)
            lower = text.lower()
            idx = min((lower.find(t) for t in terms if lower.find(t) >= 0), default=0)
            snippet = text[max(0, idx - 350) : idx + 650].replace("\n", " ").strip()
            out.append(f"\nPDF page {page}{printed(page, offset)}:\n{snippet}")
        out.append("\nUse read_local_book_pages to read a full page range.")
        return fence_untrusted("\n".join(out), "book search results")

    @mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
    @validate_params
    async def read_local_book_pages(
        start_page: int,
        end_page: int | None = None,
        book_slug: str | None = None,
        max_chars: int = 30000,
    ) -> str:
        resolved = resolve(book_slug)
        if resolved is None:
            return "Book not found or ambiguous. Call list_local_books to see available slugs."
        slug, pdf = resolved
        book_dir = library_dir() / ".index" / slug
        meta = ensure_indexed(slug, pdf)
        offset = meta.get("printed_page_offset", 0)
        end = end_page or start_page
        if start_page < 1 or end < start_page or end > meta["total_pages"]:
            return f"Invalid page range. Book has {meta['total_pages']} PDF pages."
        pages = {}
        with open(book_dir / "pages.jsonl", encoding="utf-8") as f:
            for line in f:
                entry = json.loads(line)
                if start_page <= entry["page"] <= end:
                    pages[entry["page"]] = entry["text"]
        parts = []
        for page in range(start_page, end + 1):
            parts.append(f"\n===== PDF page {page}{printed(page, offset)} =====\n")
            parts.append(pages.get(page, "") or "(no extractable text on this page)")
        text = "".join(parts)
        if len(text) > max_chars:
            text = text[:max_chars] + f"\n\n[Truncated at {max_chars} chars. Read a smaller page range to continue.]"
        header = f"{meta['title']} (PDF pages {start_page}-{end}):\n"
        return header + fence_untrusted(text, "book pages")
