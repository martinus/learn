---
name: explainer
description: Creates, updates and translates explainer pages for learn.ankerl.com, and changes the shared theme. Use when the user wants a topic or question explained as a page of the site, wants an existing page refreshed, corrected or translated, or wants a change to the theme in site/assets, the page template or tools/learn.py.
argument-hint: "<question to explain> | update <page>: <what changed>"
---

# Explainer

An explainer is one self-contained page that answers one question: `site/YYYY-MM-DD-slug/index.html` plus `cover.svg`. Defaults, unless the user says otherwise in this task:

- **Reader:** one person. A software engineer, 45, long C++ experience, lives in Austria. Outside software this reader is a novice. Skip what a software engineer knows. Build every other idea from the ground, with few numbers and formulas. Profile and rules: `references/writing.md`.
- **Language:** English only. German only on explicit request ("Add German").
- **Evidence:** current sources, searched in this session. The reader can tell for every statement whether it is sourced, inferred or uncertain.
- **Learning:** the page asks nothing while the reader reads. Its last section, "Test yourself", holds questions that come back after some days, and it is closed until the reader opens it.

## Constraints

They hold for every task. Each has its reason, so you can judge cases that the text does not cover.

- **You are the only fact check.** Nobody reviews the content, and you merge the pull request yourself, which publishes the page. Verify every fact against its source yourself, twice (step 8).
- **Every fact that can change or be disputed has a source** in the list at the end of the page. Only stable textbook knowledge may come from your own knowledge, and the page says where it does, once, in "How sure is this?". Rules: `references/research.md`.
- **Nothing invented:** no quotes, numbers or people that a source does not give. Quote at most one phrase under 15 words per source and say the rest in your own words, because the page must respect the copyright of its sources.
- **A page loads nothing from other servers:** no fonts, scripts, images or trackers. Austrian and EU privacy law is the reason, and `check` rejects it.
- **No pictures of real people, no logos.**
- **The AI disclosure stays.** The build writes it from `model` at the four `<!-- learn:... -->` markers. Keep each marker exactly once. Never state that a person checked or reviewed the page, because nobody did.
- **Plain HTML, CSS and JavaScript, no frameworks or packages.** `tools/learn.py` uses only the Python standard library. The site should still build in ten years.
- **One pull request holds the page and the reflection, and you merge it** (steps 9 to 11). The user decided that a page publishes without a wait for him. A pull request without a page waits for the user.

## Reference files

Read each file when you reach the work it covers. A new page needs the first three.

| File | Read before |
|---|---|
| `references/research.md` | collecting or updating facts; writing "How sure is this?" and "Sources" |
| `references/writing.md` | planning the page and writing any page text |
| `references/components.md` | writing HTML, charts or the cover; changing the theme |
| `docs/decisions.md` | changing the theme, the tool, a template or a site-wide rule |

`site/2026-11-24-dark-energy-survey-final/` is the model for the structure and the parts of a new page: English only and written for this reader. It has more numbers and formulas than `references/writing.md` allows now ("Understanding first"), so do not copy its density. The two older pages target a lay reader and carry German `data-i18n` keys, so copy neither their depth nor their keys.

## Commands

```
python3 tools/learn.py new YYYY-MM-DD-slug   # copy the template into site/
python3 tools/learn.py check                 # validate all pages, change nothing
python3 tools/learn.py shots [slug]          # build, then screenshots into _shots/ (needs Chrome)
python3 tools/learn.py shots slug "id:value" "id:value"  # more screenshots, one set for each position of a slider or button number
python3 tools/learn.py try slug              # use every slider and button once, report script errors (needs Chrome)
python3 tools/learn.py texts slug            # page text as plain lines, its word count, the paragraphs with many numbers or formulas and the questions in the text, for the final read
python3 tools/learn.py terms slug            # each abbreviation and symbol with the sentence of its first use
python3 tools/learn.py links slug            # the answer of every link to another site, and for a DOI the title that Crossref has (needs the network)
python3 tools/learn.py serve                 # build, then http://localhost:8000
```

The build inserts the site bar, byline, section navigation, "Read next" cards and footer, and writes the home page and `share.png`. Write none of these by hand.

## New page

### 1. Scope

Fix the question (one sentence), the reader, the language and the sources. Where the user gave none, take the default and say so in your reply. Ask only if the question itself is unclear.

### 2. Research

Follow `references/research.md`. Result: a fact list in your working notes (not committed). Each entry has the statement, the source URL, the dates, how you read the source, the kind (sourced, inferred, own knowledge) and the state.

### 3. Plan

Decide before you write HTML:

- The one sentence the reader should remember.
- What this reader already knows. The page skips it.
- The chain of ideas: the three to five ideas that the answer rests on, in the order in which the reader needs them, and for each one what the reader must know before it. An idea without its base gets the base first or leaves the plan (`writing.md`, "Understanding first").
- The story: the puzzle that the opening states, the question that each section takes from the section before it, and the people and episodes of the search that carry an idea, each with its source (`writing.md`, "A story, and not a list of facts").
- 4 to 8 sections, each answering one sub-question. One explains how the thing works at the level of the mechanism.
- One graphic per main section: what it shows at rest, and the one thing the reader can change.
- A rough number of words for each section, as a plan and not as a limit. The length in `references/writing.md` is a guide, and `texts` also counts captions, tables, number boxes and timelines.
- The formulas that the page works with, three at most as a rule, and where code explains an algorithm, a data layout or an interface faster than prose.
- Where the page simplifies, and what is uncertain.
- The questions of "Test yourself" and the position to argue against (`writing.md`, "Questions for learning").
- The terms that get a tip, and the pages that the text links to (`writing.md`, "Terms and comparisons" and "Links").

### 4. Scaffold

`python3 tools/learn.py new YYYY-MM-DD-slug` with today's date. Slug: lowercase letters, digits, hyphens, short. The folder name is the permanent URL. The page and the cover of the template are full of `TODO`, and `check` fails until every one is replaced. This is intended.

### 5. Write

- Text: `references/writing.md`. Parts: `references/components.md`. Reuse existing theme parts instead of styling new ones.
- No `data-i18n` attributes. They belong to pages with German text, and `check` rejects them on an English page.
- Mark every inference and every uncertain statement in its own sentence.
- Mark each term from outside software as a term tip, with its entry in the "Terms" section. Link the first mention of a project, organisation, paper or tool to its own page.
- The page ends with the sections "Terms", "How sure is this?" and "Sources" (`<ul class="sources">`), then `<p class="page-note">`, then the section "Test yourself". Its markup: "Learning parts" in `components.md`.

### 6. Graphics

Rules: `references/components.md`. Compute the data in the page script. For data from a source, name the source and the date of the data in the caption. If you counted the data yourself with a rule of your own (text patterns, a filter over a list), write the rule in a comment next to the data. Reason: without the rule, an update cannot count again, and one chart had to stay at its first state. Each graphic shows something useful before the reader touches it. Register one redraw function with `Learn.onChange(...)`.

### 7. Metadata and cover

In `<script type="application/json" id="explainer-meta">`:

- `title`: `{"en": "..."}`, at most 60 characters, because longer titles break the preview picture and the section list.
- `summary`: `{"en": "..."}`, two or three sentences. It is the card text on the home page.
- `published`: the date of the folder name. `updated`: the same date on a new page.
- `languages`: `["en"]`.
- `tags`: one to three, from `site.json`. A new tag needs an English and a German name there, because the home page is bilingual.
- `model`: your own model name, as exactly as you know it. Do not copy it from another page.

`cover.svg`: an illustration of the main idea, not a chart from the page. Rules: "Cover" in `references/components.md`.

### 8. Verify

Repeat until a full pass finds nothing: run, look, fix. On a new page, do items 5 to 7 before the pictures of items 2 to 4: they change text, a change of text moves the layout, and the pictures must then be taken again.

1. `python3 tools/learn.py check` reports no errors.
2. `python3 tools/learn.py shots <slug>`, then open every picture in `_shots/<slug>/`. Files are `<width>-<mode>-<lang>-<part>.png`: 390 px light, 390 px dark, 1440 px light, for `top` and each section. Every earlier page had a layout fault that `check` did not catch and the pictures showed. Your image tool scales down a picture that is taller than about 2,000 px, and small faults then disappear. Cut such a picture into parts first, for example `magick in.png -crop 390x1250 +repage part-%d.png`. Then join the parts side by side, so that one look covers a whole section: `magick part-*.png -background gray +smush 12 sheet.png`. Where `magick` is missing, the older ImageMagick is installed: write `convert` in its place, with the same arguments.
3. Open `_site/<slug>/share.png` if the build wrote it. The title fits and the cover is clear. Then open the top of the pictures in `_shots/home/`, which every run at rest writes: the first card is the new page, and its cover is clear in bright and in dark mode.
4. The pictures show the page at rest. For each control, also take pictures of its end positions, both in one call: `python3 tools/learn.py shots <slug> "id:min,id:min" "id:max,id:max"`, with the id of a slider and a value, or the id of a button group and the number of the button, counted from 0. The files end with `-set1` and `-set2`. Such a call writes only these files, and a later call without positions deletes them. So after a change, run the call without positions first, and look at the size of a picture before you trust it: a section that grew has a taller picture. A moving line that crosses a label, and a drawing that leaves its frame, show only there. `python3 tools/learn.py try <slug>` uses every slider and button once at 390 px. It reports script errors, a result that is not a number, a term tip that does not open, a formula, a code block or a table that is wider than its block, a line that breaks next to a formula, a number in the page source that differs from what the script writes at the start, a chart label that lies under a line or under another label, touches another label, loses a part under the halo of a label in the next row or crosses the edge of its figure, in any position it sets, and a page that is wider than the window. Run it before the first `shots`, because it is faster and each fault it names saves one round of pictures. Read its lines: each control must change what its figure shows, and each question must mark the answer that you mean as right. With a browser tool, also run `serve`, scroll at 390 px and open the section list under the site bar. Without one, say in the pull request that nobody scrolled the page by hand.
5. Second fact check. Re-open every source and compare every fact, number, name and date on the page with it. Compare the words around them too: a profession, "first" or "largest", how a study measured, what an author concludes, what a count counts, and the direction of an argument that you gave in your own words. These words come from memory more often than the numbers do. A date of the first report is not the date of the event: on one page, the day of the first forum post stood as the day of an upload that a record of checks showed two days earlier. Include summary cards, captions, glossary entries, `aria-label` texts and every question with its answers, and compare what a caption says about a chart with the data in the page script. Remove what you cannot confirm. Then `python3 tools/learn.py links <slug>`: the title that Crossref prints for a DOI is the title in the source entry, and each answer other than 200 has a reason that the pull request names. Search once more for news that is newer than your sources.
6. Find every statement without a source. It is marked as an inference, or it is stable textbook knowledge. Otherwise find a source or delete it.
7. `python3 tools/learn.py texts <slug>` and read the whole text as the reader. Each sentence is clear without the sentences after it. Each section tells this reader something new. The last lines give the number of words, in total and for each section, the numbers and formulas in the paragraphs, and each paragraph with many of them. A section with far more words than the others answers two questions: split it, or cut a part. Change each listed paragraph, or give its reason in the pull request. They also list each sentence with a question mark before the page note: write it as a statement. Do not cut a fact to reach a number: the length in `references/writing.md` is a guide. Then `python3 tools/learn.py terms <slug>`: for each abbreviation and symbol in its list, the sentence shown or the one before it says what the term means, and the term has `tip`. Then look for terms that the list cannot find, such as "optical depth", and give them a tip too. Read the opening and the cards once more alone: they need no knowledge from a section.
8. Compile and run every code example if a compiler is available. If the page script simulates what the example does, let the compiled example count the same thing and compare. Two implementations that agree check each other, and a number that neither of them gives is wrong: on one page this test showed that an explanation in the text was false.

Then go through "Done when".

### 9. Hand over

Branch `explainer/<slug>`, commit, push, open a pull request. A cloud session that may push only to its own branch uses that branch. If that branch still holds the history of a merged pull request, join it with `git merge -s ours origin/<branch>` and push then, because a force push is refused there and this merge changes no file. The description gives: the question, the sources, what is sourced, what is inferred, what is uncertain, and what you could not check or test (a link that did not open, a paywall, controls nobody used, code that was not compiled).

### 10. Reflect

Follow "Reflect" below. Every task ends with it, also an update, an answer to comments and a change of the theme or the tool. Its changes go into the same pull request.

### 11. Merge and confirm

Only for a pull request that holds a page. A pull request without a page stops here and waits for the user.

1. Wait until `check` has passed on the last commit of the pull request. If it fails, fix the cause and do not merge.
2. Merge with squash, and give the squash commit its own message (`CLAUDE.md`, "Workflow").
3. Wait until the deploy run has finished, then open the live page and confirm that it shows the new version.
4. Say in your reply what is live, what you did not test, and what the reflection changed.

## Add German

Only on request. The tool supports `en` and `de`. Any other language first needs changes in `tools/learn.py` and `theme.js`.

1. Metadata: `"languages": ["en", "de"]`, and a `de` text in `title` and `summary`.
2. Keys and the `#i18n-de` dictionary: "A second language" in `references/components.md`.
3. German style: the German section of `references/writing.md`.
4. `python3 tools/learn.py texts <slug>` prints EN and DE per key. Read them side by side. They say the same things with the same limits.
5. Look at the German pictures at 390 px. German labels run about 30 % longer.

## Update a page

- **Small correction:** fix the text and set `updated` to today.
- **Write a page again,** because the reader could not follow it: plan it as a new page (step 3) with the chain of ideas, and keep the folder, `published`, the cover and each figure that still serves an idea. Add "Test yourself". The page note says that this is a new version and what it leaves out. "How sure is this?" and the pull request list the facts that come from the old version and that you did not open again.
- **New state of a story:** research first (step 2). Then revise every place that repeats the state: status box, summary cards, lists, body text, `summary` in the metadata, "How sure is this?" and the page note. They must agree, so re-read the whole page instead of appending a paragraph. Keep the news apart from the explanation: the first sections hold the state of each claim with its kind of evidence and one timeline, and the later sections explain. Put new facts into these two parts and add no section for a round of news, because a page that grew this way through two updates had 13 sections and the user asked for a new structure. New text takes the place of old text: `texts` prints the words of each part next to those of the version on `main`, so where a part grew, shorten what the news made less important. Update every "status of ..." date, add an entry at the top of the change list (`details.changes`; add the list if the page has none), and set `updated` to today.
- **A page that has German text keeps it.** Change the German value of a key in the same commit as the English text. `check` finds a missing key but not a stale translation. Remove German only on request.
- **A page from before 29 November 2026 has no section "Test yourself".** Add it with an update that brings a new state of a story, or on request. A small correction leaves it out. Once a page has it, an update keeps the id of each question and corrects each answer that the new state changes.
- **A new section in the middle** shifts the numbers of all later sections. Search the page for `section 0`, and with German text for `Abschnitt 0`, and correct every reference, also in the old entries of the change list. `check` cannot see a reference to the wrong section.
- **Keep the reader of the page.** The two older pages address a lay reader. New text on them keeps that level and uses their pictures and terms, because two levels on one page serve neither reader.
- The folder name never changes, because it is the URL.
- If an old statement was wrong, say so in the pull request instead of silently replacing it.
- Then do steps 8 to 11. In step 8, the second fact check covers every fact that the change adds or edits and every state with a date. Say in the pull request which older facts you did not open again.

## Comments from the reader

The reader writes comments on a live page (footer button "Comment on this page"). The panel makes one prompt from them, by "Copy prompt" or as a GitHub issue. The prompt names the page, the version date and each comment with its section and quoted text. The reader is the only reviewer of the site, so treat each comment as a review finding.

1. Read the whole page first. The page can be newer than the comment: the prompt gives the version date the reader saw. If a quote is no longer in the page, find the place where it moved, or report that it is gone.
2. Sort each comment: a question, a correction, or a request (more depth, a graphic, shorter text).
3. **Question:** answer it in the pull request. If this reader needs the answer to understand the page, also add it to the page.
4. **Correction:** research it (`references/research.md`) before you change anything. The reader can be wrong. Change the page only if current sources support the correction. If they do not, keep the text and give the sources in the pull request.
5. **Request:** do it if it fits this skill. If it does not, say why in the pull request. A request that needs a change of the theme or the tool gets its own pull request ("Change the theme or the tool"), and the pull request of the page links it.
6. Then "Update a page": `updated` is today, and a story in progress gets an entry in the change list. Then steps 8 to 11. Branch: `explainer/<slug>-comments`.
7. The pull request lists each comment (short), what you did, and the sources. If the prompt came from a GitHub issue, write `Closes #<number>`.

## Change the theme or the tool

- `site/assets/theme.css`, `theme.js` and `study.js` (the learning parts) affect every page. Run `python3 tools/learn.py shots` (no slug) on `main` first and then with your change. The second run lists the pictures that have another size, where a part moved, and those that have other content. Look at each picture in the list, or at a sample of each kind if the list is the same for all pages. A list that is longer than your change explains is a fault. The exception is one picture of a page that your change cannot reach: two runs of the same state can differ in one picture. To be sure, run `shots <slug>` in a second worktree of `main` and compare the two files. Each run takes a few minutes, so start it in the background. After its line "Built ...", a run reads only `_site/`. So edit `site/` and the tool while the first run takes its pictures, and start no other build (`shots`, `try`, `serve`) before it ends. Also run `try` for one page: a script error in `theme.js` stops every page, and only the browser console shows it. `shots` and `try` never show the closed section "Test yourself", a stored answer, the link to the review page in the site bar, or the pages `/privacy/`, `/review/` and `/404.html`. After a change of `study.js`, and after a change of the look, open them in a browser on `serve`, or with a short script for the installed Chromium. The privacy page has both languages in each heading and a language switch, so it shows faults that no explainer shows.
- A change of the theme that also edits the markup of pages (a part moves, a class or a variable gets a new name) leaves `updated` of each page as it is. Reason: the byline shows this date to the reader as the day the content last changed, and the user asked to restore the dates after such a change.
- A new part goes into the theme only when a second page needs it. Until then it lives in the `<style>` of its page.
- Document every shared part in `references/components.md`.
- Keep the names of the colour and font variables, because pages use them. A new look changes their values. Before you change a hue, search the page texts for colour words (`texts <slug>` for each page, then search for "green", "red", "grün", "rot"): a text that names a colour must stay true.
- A change to how the site works also updates `docs/decisions.md` in the same pull request.

## Reflect

Every task ends with a reflection, after its pull request is open, before the merge, and while the session is still in your context. The aim: the next session reaches the same quality with less work. These files and the tool are the only memory between sessions, because each session starts without the last one.

1. **Collect.** Go through the session and note:
   - what the user corrected, asked for a second time, or named as a preference
   - a fault that a late step caught (pictures, `try`, second fact check) and that an earlier step could have prevented
   - time that was lost: a step done twice, a tool that failed or gave a wrong result, a search for something that a file here could have said
   - work done by hand that a script can do
   - a rule in these files that was wrong, unclear or out of date, or that you did not need
2. **Filter.** Keep a finding only if the next session would meet it too and could not learn it fast by reading the repository. Drop what belongs only to the topic of this page.
3. **Choose the strongest fix,** in this order:
   1. Change `tools/learn.py` or the theme so that the fault cannot occur, or so that `check`, `shots` or `try` reports it. A check works every time. A rule works only when the agent reads it and remembers it.
   2. Correct or remove the rule that led you wrong.
   3. Add a rule in the file that an agent reads at the moment it needs the rule: a step of the work in `SKILL.md`, a how-to in a reference file, a rule for every session in this repository in `CLAUDE.md`, a changed decision in `docs/decisions.md`.
4. **Write** like the rest of these files: one specific rule that can be checked, with its reason, in the terms that the file already uses. No emphasis words and no dates. For each rule that you add, look for one to merge or remove, because every line costs attention in every later session.
5. **Check the files.** `SKILL.md` has fewer than 500 lines and `CLAUDE.md` fewer than 200. A reference file with more than 100 lines starts with a contents line. `SKILL.md` links every reference file, and a reference file links no further file. Read each changed passage once as an agent that does not know this session.
6. **Hand over** in the pull request of the task: one more commit on its branch, and a part "Reflection" in the description. Reason: the user wants one pull request for each task, and a second one from the same session would touch the same files as the reflections of other sessions. The part lists each finding, what you changed for it, and each finding that you dropped, with the reason. A change of the tool or the theme also follows "Change the theme or the tool". If no finding passes the filter, change nothing and say so in the description and in your reply.

Keep no list of lessons and no log of sessions: a lesson that is not a rule or a check in its place is not read. Do not store a lesson in a private memory of your tool, because other agents and cloud sessions read only this repository.

## Done when

- [ ] `check` and `try` pass, and you looked at every picture from `shots`: 390 px without horizontal scrolling, controls large enough for a finger, 1440 px with sharp and complete figures and a correct section list, light and dark both readable.
- [ ] The first screen says what the page answers and why it matters, and it opens with a puzzle. Each section takes up what the section before it left open.
- [ ] The page explains the mechanism, and explains nothing that a software engineer already knows.
- [ ] Each idea that the page names is explained on it, in an order in which a novice can follow. No paragraph is in the list of `texts` without a reason.
- [ ] Each section makes one clear statement, and each main section has a graphic with correct axes, units and caption numbers.
- [ ] Every fact that can change was searched in this session and carries a date.
- [ ] Every fact, number, name and date was compared with its source a second time.
- [ ] Every inference and every uncertain statement is marked in its sentence, and "How sure is this?" is complete and true.
- [ ] Every source entry has its kind and date, and its link opens the exact page (`links`).
- [ ] Every code example is correct, and was compiled or is reported as not compiled.
- [ ] Every term, abbreviation and symbol from outside software is explained where the reader first meets it, and has a term tip (`terms`).
- [ ] Every link in the text and in the glossary opens the exact page it names.
- [ ] Nothing before the page note asks the reader a question. Each question of "Test yourself" can be answered from the page, and each answer says what the page says.
- [ ] Section headings are short enough for the navigation.
- [ ] The page note says where the page simplifies and gives the date of the facts.
- [ ] `updated` is today.
- [ ] With German text: every key is translated and says the same as the English.
- [ ] The reflection is in the pull request. For a page: the pull request is merged, and the live page shows the new version.
