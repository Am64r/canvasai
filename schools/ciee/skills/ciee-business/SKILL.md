---
name: ciee-business
description: BUSI 3017 Business and Sustainability at CIEE Madrid. Use when Amr asks about Business and Sustainability, BUSI readings, class sessions like 7A or 7B, the BUSI syllabus, BUSI discussions, or the Sustainable Business textbook. Points to the locally provided syllabus, how to get video links from the PDF, and the textbook page offset.
---

# BUSI 3017 Business and Sustainability

Course 33543. Professor Carrillo. General Canvas procedure lives in the canvas-workflow skill. This skill holds the syllabus, the textbook, and how this course is actually organized.

## Readings and syllabus

Readings and page numbers are in the syllabus PDF, not on the assignments. Pages are disabled in this course (404), so do not look for course pages here.

- The full syllabus text is provided locally at `references/busi-3017-syllabus.txt` (kept out of the git repo, added to the skill folder before zipping). Read that first for any reading, schedule, or page number question. Do not pull it from Canvas again unless Amr says the syllabus changed or the local copy is missing or does not contain what you need.
- Extracted text drops hyperlinks, so the PDF is the source for links. It lives in the local clone at `schools/ciee/skills/ciee-business/references/busi-3017-syllabus.pdf` (not inside the uploaded skill). Never web-search for a course video or reading link. Open that PDF, pull link annotations with pypdf, and match them to the class session by page (for example Class 7A was page 15). Then run `get_transcript` on a YouTube URL you found that way. Refresh it with `download_course_file` on file 20147157 only if Amr says the syllabus changed.
- Source of the local copy: syllabus PDF, file ID 20147157 in course 33543, "Business and Sustainability_Prof_Aristides Carrillo_FA26". To refresh it from Canvas: plain text `get_syllabus` only shows the filename, so call `get_syllabus` with output_format "html" to surface the file ID, then `extract_course_file_text` on it, paging with `char_offset` past the first 30000 characters until complete.
- Look readings up by class label, for example 7A or 7B, in the schedule.
- Trust the syllabus over Canvas assignment titles. Titles are sometimes copy-pasted from the previous week, for example Discussion 7A. If a title and the syllabus disagree, say so and follow the syllabus.
- Discussion posts in this course are 100-120 words plus one reply, due 13:00 Madrid.

## Textbook (local, searchable)

The course textbook "Sustainable Business: Key Issues" (Kopnina and Padfield, 3rd ed.) is indexed locally on Amr's Mac and available through the MCP book tools. It is not in this skill and must not be uploaded anywhere.

- Find relevant passages with `search_local_book` (query terms, book slug `sustainable-business-key-issues-3rd-ed`). Use `list_local_books` to confirm availability and see the slugs of any books Amr has dropped into the school books folder.
- Read the actual pages with `read_local_book_pages` (PDF page numbers, ranges allowed).
- Page offset, important: this textbook's PDF pages run 33 ahead of its printed page numbers. Printed page = PDF page - 33, PDF page = printed page + 33. Syllabus reading assignments use printed pages, so always add 33 before calling `read_local_book_pages`. Example: assigned printed pages 247-253 means PDF pages 280-286. Search results already show both numbers, use the printed one when citing.
- Prefer quoting and citing the textbook by printed page when helping with readings or discussions on topics it covers.
