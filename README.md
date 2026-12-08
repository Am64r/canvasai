# canvasai

Personal Canvas setup; upstream canvas-mcp does the heavy lifting, this repo adds an assignment reader, a searchable local textbook library, and per-school profiles.

## how it fits together

- `canvas-mcp/` is vishalsachdev/canvas-mcp as a git submodule, untouched. We import it, we do not edit it
- `canvasai_server.py` registers upstream student tools, then ours on top
- `assignment_tools.py` adds assignment attachment discovery plus real text extraction for pdf/docx/pptx/xlsx (upstream only returns base64)
- `book_tools.py` adds local book search; drop a pdf in the active school's books folder, it gets indexed automatically
- `schools/` holds everything school specific; `shared/` skills work at any school, each school has its own profile and assignment skills

## setup

```bash
git clone --recurse-submodules https://github.com/Am64r/canvasai.git
cd canvasai
python3 -m venv canvas-mcp/.venv
canvas-mcp/.venv/bin/pip install -e canvas-mcp -r requirements.txt
```

Then create `schools/<school>/.env` (see `schools/cornell/env.template` for the shape). Get the token from Canvas: Account, Settings, Approved Integrations, New Access Token. Never commit that file; it is gitignored.

Point Claude Desktop or Cursor at `run-canvas-mcp.sh` as the canvas MCP server. Copy `claude_desktop_config.example.json` (Claude Desktop) or `.cursor/mcp.example.json` (Cursor) and replace `/path/to/canvasai` with your clone's absolute path. The real config files are gitignored. The youtube-transcript server is optional but recommended; if your client can't find `npx`, use its absolute path.

## switching schools

```bash
./switch-school.sh ciee
./switch-school.sh cornell
```

The wrapper reads `schools/active.txt` and loads that school's `.env`. Client configs never change.

## skills

Upload the zips to Claude in Customize, Skills:

- `schools/shared/skills/canvas-workflow.zip`, general, leave it on everywhere
- one zip per course under `schools/<school>/skills/`. At CIEE those are ciee-canvas, ciee-business, ciee-cinema, ciee-cuisine, ciee-spanish, ciee-sports

Some course skills read a syllabus from their `references/` folder. Those files are course materials, so they are gitignored and provided locally: put the syllabus text there before zipping.

Rebuild a zip after editing a skill folder; uploaded skills do not hot update.

Zip from the parent folder so the skill folder is the top level, for example `zip -r canvas-workflow.zip canvas-workflow`.

## adding a textbook

Drop the pdf into `schools/<school>/references/books/`, name the file sensibly (the slug comes from the filename). It is indexed on first use. Optional `books.json` in that folder sets a clean title and the printed page offset.

Book pdfs and indexes are gitignored; books live on the machine, not in this repo.

## safety

Student role only; write tools are off except `download_course_file`, which only saves files locally. Nothing here submits, posts, or messages as you.
