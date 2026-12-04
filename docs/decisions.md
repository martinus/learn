# Decisions

This file lists decisions about the site and the reason for each. Read it before you change how the site works. If you change a decision, change this file in the same pull request.

## Content

- **Each page says that an AI made it.** The byline and the footer name the model and the publisher. Reason: honesty to the reader, and the transparency rules of the EU for AI text.
- **No page says that a person reviewed it.** Martin publishes the pages, but he does not check the content. For this reason the model must check each fact against its source a second time before the hand-over.
- **The pages are written for one reader: Martin.** He is a software engineer with experience in C++ and lives in Austria. A page does not explain what a software engineer knows. It explains the mechanism of its topic, and it describes Austria first if a topic is different in each country. Reason: a text for a reader without knowledge is slow to read for him, and it leaves out the part that he wants to know. The pages stay public, so they do not name him or give personal data. The two pages of November 2026 were written for a reader without knowledge.
- **Outside software, a page puts understanding before facts.** It explains few ideas in full, builds each one on the step before it, and names no idea that it does not explain. A number or a formula is in the text only where the reader needs it to understand, or where it is the answer or the news. Reason: Martin read the page on magnets as a novice in physics and found it too dense. Most paragraphs had exact values and formulas. The ideas under the topic (a quantum effect, spin, why a current and a magnet are the same thing for two observers) had one sentence each, so he could not follow. The rule "do not explain what a software engineer knows" holds for software only. `texts` reports the numbers and formulas in the paragraphs.
- **Each fact that can change or that a person could dispute has a source in the list at the end.** Stable textbook knowledge can come from the knowledge of the model. At most one short quote from each source. Reason: the reader can check the page, and the page respects the work of other authors.
- **The model searches for the current state before it states a fact.** It prefers primary sources and gives the date of each source. Reason: the knowledge of a model ends at its training, and the world changed after that.
- **Each page shows what is sourced, what is inferred and what is uncertain.** An inference and an uncertain statement are marked in their sentence. The section "How sure is this?" before the sources gives the overview. Reason: the reader must know how much weight each statement can carry.
- **A story in progress has a status box with a date and a change list.** Reason: readers must see how old the facts are, and what changed since their last visit.
- **A page is in English only.** A page gets German text only if Martin asks for it. Then English is the base language, German is a full translation, and the page starts in German for a browser with German as language. Reason: Martin reads English, and a translation makes each page two times the work to write, to check and to update. The two pages of November 2026 have German text and keep it. The home page and the privacy page stay in the two languages.
- **On a page with German text, German numbers use a dot between thousands and a comma before decimals:** 1.000.000 and 30,1. The theme formats them with the locale `de-DE`, not `de-AT`, because `de-AT` writes a space (1 000 000). Reason: the dot is the common form for readers in Austria and Germany, and the text of a page uses it too, so a page shows one format.
- **Terms are explained in a small box over the text.** Each term from outside software, each abbreviation and each symbol has an entry in the "Terms" section at the end of the page. In the text, the term shows that entry in a box: on hover, on a tap, and on keyboard focus. Without script it is a link to the entry. Reason: the reader is new to most fields of the pages, and forgets a term that the text explained three sections earlier. The text of the box is in the glossary only, so each term is explained once, and the page is complete in print and for a screen reader. The sentence where a term first occurs still says what it means, because a phone has no hover.
- **Pages link to other sites in the text.** The first mention of a project, an organisation, a paper or a tool links to its own page, and a glossary entry may link to a page that explains the concept further. The theme marks such a link with a small arrow. Reason: the reader can go one step deeper without a search. A link is not a source, so a page with many links still lists its sources at the end. A link loads nothing until the reader follows it, so it does not conflict with the privacy rules.
- **A fixed-width font is only for source code, terminal output and log files.** Labels, dates, numbers and the text in charts use the label font, and a formula uses a math font. Reason: Martin reads a fixed-width font as code, so it must not be a decoration. `check` rejects it in the style of a page.
- **Plain language** (the idea of ISO 24495 and Simplified Technical English) for pages and for documents in this repository. Reason: short and exact sentences are fast to read, also for a reader who knows the subject. Plain language is a rule for the sentences. It is not a rule to make the content simple: a page uses the exact terms of software.

## Privacy

- **A page loads nothing from other servers.** Fonts are files of the site. Reason: privacy law in Austria and Germany, and the page must work without other services.
- **No Google Analytics.** Reason: in Austria it needs a consent banner. Martin decided against a banner.
- **Visits are counted with Cloudflare Web Analytics.** It uses no cookies. Cloudflare adds its script when it delivers the site, so it is not in this repository. The privacy page describes it.
- **The privacy page shows a contact e-mail address and "Austria", but no home address.** Martin decides what personal data is on the site. Do not add personal data without his request.

## Look

Martin selected the look on 4 December 2026 from prototypes, in four rounds. The first theme had a grey-blue ground, a sans font for the text and one blue accent.

- **The text is in a serif font (Literata), on a sand ground, with cards that are lighter than the ground.** Reason: Martin wanted pages that feel fresh and are pleasant to read for a long time. He found a pure white ground too hard on the eyes.
- **The font follows the kind of text, not the box.** The serif font is for all text that the reader reads, also in a card. The sans font (Figtree) is for labels, controls, tables and everything inside a figure except its title. Reason: in a prototype, two boxes used two fonts without a rule, and Martin asked why.
- **Each colour has one job.** Dark ink is all that the reader can click, so a link is dark and underlined. Teal, green and plum number the summary cards, and teal and plum are the series of a chart. Terracotta is the highlight. Mustard marks the status box. Green and amber as states mean "passed" and "open". A permitted range in a chart is a green fill. Reason: Martin found one accent colour boring, and found several colours without a rule confusing.
- **The two fonts are variable fonts with an open licence, and they are files of the site.** One file holds all weights. The file with Greek letters loads only on a page that has them.

## Technology

- **No framework and no packages.** Plain HTML, CSS and JavaScript. The tool uses the Python standard library. Reason: the site must be easy to build in ten years, and an AI model can read all of it.
- **The theme joins a formula with the punctuation next to it.** When a page loads, `theme.js` puts each inline formula and the sign directly after it, or the bracket directly before it, into one element that does not break. Reason: where a line breaks depends on the width of the window and on the text size, so a check at fixed widths cannot find every lone full stop or bracket.
- **One self-contained `index.html` for each explainer,** with its own script and its German text. Reason: a page is easy to move, to review and to repair.
- **The build inserts the shared parts** (head, site bar, byline, section links, "Read next", footer). Reason: a change of the shared parts reaches all pages without an edit of each page.
- **The home page is not in git.** The build writes it. Reason: two branches with two new explainers do not conflict.
- **German text, where a page has it, is a dictionary with keys, not a second copy of the HTML.** The check compares the keys. Reason: a missing translation is an error that a program can find.
- **Chrome is an optional tool** for preview pictures (`share.png`), for review pictures (`shots`) and for the test of the controls (`try`). Reason: Python alone cannot draw a web page. GitHub has Chrome, so the live site always gets preview pictures.
- **The reader can change the text size with two buttons in the site bar.** There are six steps from 87.5% to 150%, and the browser keeps the selection (`localStorage`), like the colour mode. The text and the space around it grow. The width of the text column, the site bar and the charts keep their size. Reason: the reader can fit the text to the screen and to the eyes. The zoom of the browser changes the layout and the charts too, and it does not hold for one site only on every device. The site bar keeps its size so that it always fits a phone. The text inside a chart keeps its size, because each chart is drawn for sizes in px.
- **Addresses:** a page is `/<date>-<slug>/`. The folder name never changes after publication. `#de` and `#en` set the language. `#s03` opens a section. A link cannot have the two at the same time.

## Learning

- **Each page has questions, and the reader decides whether to answer them.** The last section, "Test yourself", asks questions from memory, asks for an explanation of the page in the reader's own words, and gives a position to argue against. Reason: Martin wants to learn from the pages and noticed that he hands more and more thinking to AI tools. Reading a clear text feels like learning, but a reader keeps more after producing an answer and after meeting a question again some days later.
- **A page asks nothing while the reader reads, and hides nothing.** "Test yourself" comes after the sources and the page note, and it is closed until the reader presses "Show the questions". The first version asked for a guess before the summary, hid two figures behind a prediction, and put "Test yourself" before the terms and the sources. Martin found this annoying after six pages. Most of the time, the aim is only to read the text. Reason: a question helps only a reader who wants it. A reader who must skip a question on every page learns to skip.
- **A question that the reader knew comes back after 3, 7, 30, 90 and 180 days. After "Partly" it comes back after the gap of the step before (2 days at the start) and keeps its step. After "No" or a wrong answer it comes back on the next day and starts again.** So each of the three answers gives a different date from the first time on. The first version gave the same date for "Yes" and "Partly", and the answer seemed to have no effect. The site bar shows the number of due questions on every page and links to `/review/`. Reason: fixed steps need no tuning and no data from other readers.
- **Explanations, answers and dates stay in the browser** (`localStorage`). There is no server and no account. The review page has a button that deletes them. Reason: the same as for the comments.
- **The page calls no AI service.** For feedback on an explanation and for a debate, it copies a prompt that the reader pastes into an AI tool of their choice. Reason: a page loads nothing from other servers, and a key for an AI service cannot be in a public page.
- **Without script, a page shows each question with its answer.** Reason: the page stays complete in print and for a screen reader.
- **Each answer states only what the page states,** and the fact check of the model covers it. Reason: nobody reviews the content, and a wrong answer key teaches a false fact with authority.
- **`check` requires the section "Test yourself" on a page published from 29 November 2026 on.** An older page gets it with a larger update or on request. The review page shows the questions in English only. Reason: writing questions for a page needs a full read of that page, and a translation doubles the work.

## Comments from the reader

- **The reader can write comments on a page, and the comments stay in the browser** (`localStorage`). There is no server and no account. The panel copies the comments as one prompt for an AI agent, or opens a GitHub issue with the prompt. Reason: the site has no backend, and the reader is the only reviewer, so a short way from a comment to an updated page is useful. The browser keeps the comments until the reader deletes them, so a comment does not get lost before it reaches the agent.
- **The button is in the footer, and comments are off until the reader presses it.** Reason: most readers do not need it, and the page stays clean for them. A GitHub issue needs a GitHub account and is public, so a visitor who sends one makes a public comment by their own action.
- **The prompt points to the skill instead of repeating the rules.** The rules for answering comments are in `SKILL.md` ("Comments from the reader"). Reason: the rules can change without a change of the script, and one place holds them.

## Work on the repository

- **All changes go through a pull request.** A rule on GitHub blocks a direct push to `main`. Merge method: squash.
- **The AI model merges the pull request of a page itself,** when the automatic check has passed. Martin decided this on 4 December 2026, because he did not review the content before a merge, and the wait added no check. Before that date, the model merged only on his request. A pull request without a page (theme, tool, templates, agent files) still waits for his request. A merge is a decision to publish. It is not a review of the facts.
- **A merge to `main` deploys the site** with GitHub Actions. If the check fails, the old site stays online.
- **`CLAUDE.md` and the files of the skill are written for AI agents only.** They are short and specific, each rule has its reason, and the skill loads a reference file only when the work needs it. They follow the guidelines of Anthropic for skills and for `CLAUDE.md`: `SKILL.md` has fewer than 500 lines, `CLAUDE.md` has fewer than 200 lines. Reason: no person reads these files, and an agent follows short and specific instructions better. There is no separate list of lessons.
- **Each task of an agent ends with a reflection.** The agent goes through its session and changes the tool, the theme or the agent files so that the next session needs less work. It prefers a check in the tool to a new rule, and it removes rules that did not help. The changes are part of the pull request of the task, and its description lists them. Reason: an agent starts each session without the last one, so these files and the tool are its only memory. Until 4 December 2026 the reflection had its own pull request. These pull requests waited, and they blocked each other when two of them changed the same file.
- **Licences:** MIT for code, CC BY 4.0 for text and graphics, SIL OFL for the fonts.

## Hosting

- GitHub Pages, source "GitHub Actions", custom domain `learn.ankerl.com`.
- DNS at Cloudflare: `CNAME learn -> martinus.github.io`, proxied.
- An AI model in a cloud session cannot change GitHub settings. Martin changes them.
