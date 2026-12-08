# canvasai

An MCP server and set of agent skills that answer "what's due, and what do I need to read?" from the actual course material in Canvas.

## The problem

I work full-time as a research engineer while finishing my degree. Too much of my time went to Canvas logistics instead of coursework. The real assignment prompt was often buried in a module page or an attached file, not the assignment itself. Readings were spread across PDFs. Every course was organized differently, so there was no single place to look.

## What this is

A layer on top of the open-source [canvas-mcp](https://github.com/vishalsachdev/canvas-mcp) server. It lets an agent (Claude Desktop or Cursor) find what's due, read the real prompt from wherever the course keeps it, and point to the exact textbook pages to read.

## What I built vs upstream

Upstream canvas-mcp provides the Canvas API tools. This repo adds:

- **Assignment reader**: finds an assignment's attachments and extracts real text from pdf, docx, pptx, and xlsx files. Upstream only returns them as base64.
- **Local textbook search**: drop a PDF into a folder and it is indexed on first use. Each book can record its printed page offset in `books.json`, and search results and page reads show both PDF and printed page numbers, so "read pages 40 to 52" maps to the right PDF pages.
- **Per-school profiles**: one setup works across Cornell and CIEE Madrid. Switching schools is one command, with no client config changes.
- **Per-course skills**: each course's skill records where that course actually hides its prompts and readings (module pages, syllabus PDFs, attached docs).
- **Read-only by design**: nothing submits, posts, or messages.

## Design decisions

- **Upstream stays untouched.** `canvas-mcp/` is a git submodule that this repo imports but never edits, so upstream updates merge cleanly. `canvasai_server.py` registers the upstream student tools, then adds these on top.
- **Read-only for safety.** An agent with write access to coursework could submit or post something by mistake. Only read tools are exposed, plus `download_course_file`, which saves files locally.
- **Books stay local.** Textbook PDFs, their search indexes, and course materials are gitignored. They live on the machine, not in the repo.
- **School-specific facts live in data, not code.** `schools/<school>/` holds each school's token, books, and skills, so adding a school doesn't touch the server.

## Example

<!-- TODO: replace with a real transcript -->

```
> What's due this week, and what do I need to read for it?

(transcript goes here: the agent's answer with the real assignment prompt
 and the exact textbook pages to read)
```

## How it fits together

- `canvas-mcp/` is vishalsachdev/canvas-mcp as a git submodule, untouched
- `canvasai_server.py` registers upstream student tools, then ours on top
- `assignment_tools.py` adds attachment discovery and text extraction
- `book_tools.py` adds local book search over the active school's books folder
- `schools/` holds everything school specific; `shared/` skills work at any school, and each school has its own profile and course skills

## Setup

```bash
git clone --recurse-submodules https://github.com/Am64r/canvasai.git
cd canvasai
python3 -m venv canvas-mcp/.venv
canvas-mcp/.venv/bin/pip install -e canvas-mcp -r requirements.txt
```

Then create `schools/<school>/.env` (see `schools/cornell/env.template` for the shape). Get the token from Canvas: Account, Settings, Approved Integrations, New Access Token. Never commit that file; it is gitignored.

Point Claude Desktop or Cursor at `run-canvas-mcp.sh` as the canvas MCP server. Copy `claude_desktop_config.example.json` (Claude Desktop) or `.cursor/mcp.example.json` (Cursor) and replace `/path/to/canvasai` with your clone's absolute path. The real config files are gitignored. The youtube-transcript server is optional but recommended; if your client can't find `npx`, use its absolute path.

## Switching schools

```bash
./switch-school.sh ciee
./switch-school.sh cornell
```

The wrapper reads `schools/active.txt` and loads that school's `.env`. Client configs never change.

## Skills

Upload the zips to Claude in Customize, Skills:

- `schools/shared/skills/canvas-workflow.zip`, general, leave it on everywhere
- one zip per course under `schools/<school>/skills/`. At CIEE those are ciee-canvas, ciee-business, ciee-cinema, ciee-cuisine, ciee-spanish, ciee-sports

Some course skills read a syllabus from their `references/` folder. Those files are course materials, so they are gitignored and provided locally: put the syllabus text there before zipping.

Rebuild a zip after editing a skill folder; uploaded skills do not hot update.

Zip from the parent folder so the skill folder is the top level, for example `zip -r canvas-workflow.zip canvas-workflow`.

## Adding a textbook

Drop the pdf into `schools/<school>/references/books/`, name the file sensibly (the slug comes from the filename). It is indexed on first use. Optional `books.json` in that folder sets a clean title and the printed page offset.

Book pdfs and indexes are gitignored; books live on the machine, not in this repo.

## Safety

Student role only; write tools are off except `download_course_file`, which only saves files locally. Nothing here submits, posts, or messages as you.
