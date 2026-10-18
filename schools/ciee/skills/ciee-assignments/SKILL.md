---
name: ciee-assignments
description: CIEE Madrid course-specific assignment facts for Amr Elhady. Use alongside canvas-workflow when working on BUSI 3017 or ANTH 3003 assignments, BUSI readings, or the BUSI syllabus at CIEE. Contains the bundled BUSI 3017 syllabus and where instructions really live in these courses.
---

# CIEE Assignment Facts

General procedure lives in the canvas-workflow skill. This skill only holds what is specific to these CIEE courses.

## BUSI 3017 readings and syllabus

For BUSI 3017 (33543), readings and page numbers are in the syllabus PDF, not on the assignments. Pages are disabled in this course (404), so do not look for course pages here.

- A saved copy of the full syllabus text is bundled with this skill at `references/busi-3017-syllabus.txt`. Read that first for any BUSI 3017 reading, schedule, or page number question. Do not pull it from Canvas again unless Amr says the syllabus changed or the bundled copy does not contain what you need.
- The original PDF is bundled too at `references/busi-3017-syllabus.pdf`. Extracted text drops hyperlinks, so the PDF is the source for links. Never web-search for a course video or reading link. Get it from the PDF: open the bundled PDF (refresh it with `download_course_file` on file 20147157 only if needed, it lands in /private/tmp, request access and stage it), pull link annotations with pypdf, and match them to the class session by page (for example Class 7A was page 15). Then run `get_transcript` on a YouTube URL you found that way.
- Source of the bundled copy: syllabus PDF, file ID 20147157 in course 33543, "Business and Sustainability_Prof_Aristides Carrillo_FA26". To refresh it from Canvas: plain text `get_syllabus` only shows the filename, so call `get_syllabus` with output_format "html" to surface the file ID, then `extract_course_file_text` on it, paging with `char_offset` past the first 30000 characters until complete.
- Look readings up by class label, for example 7A or 7B, in the schedule.
- Trust the syllabus over Canvas assignment titles. Titles are sometimes copy-pasted from the previous week, for example Discussion 7A. If a title and the syllabus disagree, say so and follow the syllabus.
- Discussion posts in this course are 100-120 words plus one reply, due 13:00 Madrid.

## BUSI 3017 textbook (local, searchable)

The course textbook "Sustainable Business: Key Issues" (Kopnina and Padfield, 3rd ed.) is indexed locally on Amr's Mac and available through the MCP book tools. It is not in this skill and must not be uploaded anywhere.

- Find relevant passages with `search_local_book` (query terms, book slug `sustainable-business-key-issues-3rd-ed`). Use `list_local_books` to confirm availability and see the slugs of any books Amr has dropped into the school books folder.
- Read the actual pages with `read_local_book_pages` (PDF page numbers, ranges allowed).
- Page offset, important: this textbook's PDF pages run 33 ahead of its printed page numbers. Printed page = PDF page - 33, PDF page = printed page + 33. Syllabus reading assignments use printed pages, so always add 33 before calling `read_local_book_pages`. Example: assigned printed pages 247-253 means PDF pages 280-286. Search results already show both numbers, use the printed one when citing.
- Prefer quoting and citing the textbook by printed page when helping with readings or discussions on topics it covers.

## ANTH 3003 instruction location

In ANTH 3003 (33563), the assignment description is a stub. The real prompt is a Page in that week's module (for example "Asynchronous learning activity"). When the description is nearly empty, check the week's module page before concluding anything.
