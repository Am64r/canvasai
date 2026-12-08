---
name: ciee-cinema
description: CINE 3001 Spanish Cinema at CIEE Madrid. Use when Amr asks about Spanish Cinema, which movie to watch, film summaries, scene analysis, written analyses, oral presentation films, or the comparative project in CINE 3001. Contains the full film schedule with watch dates and platforms, and the film summary workflow.
---

# CINE 3001 Spanish Cinema

Course 33565. Professor Alvarez Guillen. General Canvas procedure lives in the canvas-workflow skill. This skill holds the film schedule and how to study a film in this course.

The full syllabus text is provided locally at `references/cine-3001-syllabus.txt` (kept out of the git repo, added to the skill folder before zipping). Read it for grading, assignment requirements, or anything not covered below. Source on Canvas: file 20140265, CINESyllabus_Alvarez Guillen_F26.pdf. If the local copy is missing, extract it from that file with `extract_course_file_text`.

## Film schedule

Watch films before class unless marked screened in class. All films have English subtitles on FlixOle or Filmin. Dates are Madrid dates from the syllabus schedule; schedule changes get announced, so check recent announcements before telling Amr a film is due.

| # | Film | Watch or class date | How |
| --- | --- | --- | --- |
| 1 | Muerte de un ciclista (Bardem, 1955) | Watch before Sep 16 | FlixOle |
| 2 | Mujeres al borde de un ataque de nervios (Almodovar, 1988) | Screened Sep 21 | In class |
| 3 | El dia de la bestia (de la Iglesia, 1995) | Watch before Sep 28 | FlixOle |
| 4 | Ciudad sin sueno (2025) | Watch before Oct 5 | Filmin |
| 5 | Historias del buen valle (2025) | Watch before Oct 7 | Filmin |
| 6 | Ruido (Santos, 2025) | Screened Oct 14 | In class, rewatch on Filmin |
| 7 | La lengua de las mariposas (1999) | Watch before Oct 26 | FlixOle |
| 8 | La caza (Saura, 1966) | Watch before Nov 4 | FlixOle |
| 9 | Unicorn Wars (Vazquez, 2022) | Screened Nov 9 | Filmin |
| 10 | Pa negre (Villaronga, 2010) | Watch before Nov 25 | Filmin |
| 11 | El espiritu de la colmena (Erice, 1973) | Watch before Nov 30 | FlixOle |
| 12 | Quien puede matar a un nino? (Ibanez Serrador, 1976) | Watch before Dec 9 | FlixOle |

Sections: films 1-3 Cities of Anxiety, 4-6 Cities of Belonging, 7-9 War, Violence, and Masculinities, 10-12 Childhood, Seclusion, and the Rural.

Direct watch links and readings per film live in the Canvas modules for course 33565. Use `list_modules` with items to pull the exact link for a film instead of guessing a streaming URL.

When Amr asks what movie he needs to watch, answer with: film, director and year, watch-by date, platform, and whether it is watch-before-class or screened in class. Fold this into weekly checks too: a CINE film due that week is prep work with a date, not just an assignment title.

## Getting a summary of a film

You cannot stream the films (FlixOle and Filmin are paywalled services). Build the picture from sources, in this order:

1. Plot summary from the web. Wikipedia plot sections are the fastest reliable source for these films, most are canonical Spanish cinema. A study summary can include spoilers; do not hold back plot points needed for analysis, but warn before a twist reveal if Amr has not watched yet and only asked what to watch.
2. The course reading for that film, from the module or course files. Known pairings: La lengua de las mariposas with "Child Subjectivity in La lengua de las mariposas" (file 20134229), La caza with "Ageing and Coming of Age in La caza" (file 20134230), Quien puede matar a un nino? with "A Bloody Transition: Child Killers" (file 20134221), El espiritu de la colmena with the Erice presentation (file 20134234) and the Guardian article linked in its module. Read them with `extract_course_file_text`.
3. Course concepts: "Film Art: Narrative as a Formal System" (file 20134252), "Reading: Intro to Film Art" (file 20134251), and the Glossary of Film Terms (file 20134250) for analysis vocabulary.
4. YouTube supplements linked in modules, for example the Spanish Civil War explainer and the 2000 Erice interview in Madrid. Get those with `get_transcript` from the youtube-transcript server.

A good film briefing for this course: one paragraph plot, main themes the course section is framing (use the section titles above), 3 to 5 scenes or motifs worth noticing while watching, and the linked course reading in one line.

## Written analyses and key scenes

Two written analyses, about 1000-1200 words in class plus a 300-500 word comparative follow-up. Scenes are chosen from the list of key scenes posted on Canvas (page `list-of-key-scenes-written-analysis-i-9-slash-30` for Analysis I), with timestamps per film.

When helping with an analysis:

1. Get the key scenes list with `get_page_content` for the relevant page.
2. Use the Written Assignment Guide structure (file 20134198, Written Assignment Guide.docx): identify film, year, director, genre; diegetic context and where the scene fits; character analysis; mise-en-scene (setting, decor, space, lighting, costume, staging, acting); sound, diegetic and extradiegetic; themes, symbolism, motifs; historical and cultural context; relevance of the scene.
3. Draft in essay paragraphs, not bullets, per the guide.
