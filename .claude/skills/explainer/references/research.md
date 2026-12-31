# Research and sources

The reader wants to know, for every statement on a page, whether it is sourced, inferred or uncertain. Nobody checks the facts after you, so these rules are the only quality control of the content.

Contents: When to search · Which sources · Is the source current? · Read the source itself · Contested topics · Fact list · How the three kinds appear on the page · Section "How sure is this?" · Source list · Stories in progress

## When to search

Your training data ends at a cutoff and the world has moved on since. Treat what you remember as a hint where to look, not as a fact.

- Take today's date from the environment. Use it in queries and in every "status of ..." on the page.
- Search for every fact that can change or be disputed, even when you feel sure: software versions, prices, laws, records, counts, who holds a position, the state of a project, the newest study, anything from the last few years.
- For a record ("the strongest", "the largest", "the first"), open the list of records at its source and read the whole list, then search once for a newer record. The first version of the page on magnets named a record of 45.22 tesla, and the list of the laboratory that it linked had a record of 48.7 tesla in another row. A record that you take from a paper that cites it is as old as that paper: open the cited report itself and read its newest version, and if it does not open, try it once more before the hand-over. One report had a second version with a higher record, two days older than the paper that still cited the first.
- A sentence that says what the page did not find ("no person has written this step out", "nobody outside has run the proof") is a fact that can change. Before you write it, search for the thing itself by its plain name with an extended search, and for code or a proof also on GitHub. A count is such a sentence too ("one audit", "the only reply"): search for a second one, with the name of the object and the words audit, critique and replication. On one page this search came only in the second fact check: it found two write-ups with their own runs, ten days old, and the status box, two claims and three sections had to change. On another page, the search for the reply to an audit found a second audit that was four days old.
- Skip the search for stable common knowledge (mathematics, the definition of an algorithm, the text of a published standard) and for work that needs no outside facts (layout, a calculation). Searching for these wastes the session.
- Without a search tool, tell the user before you start. The page then rests on the user's sources and on stable knowledge only, and "How sure is this?" says so.

## Which sources

Use the highest level that you can read.

1. **Primary:** official data, the study itself, the standard, the guideline, the text of the law, a company filing, the documentation, the source code, release notes, the own writing of the people who did the work.
2. **Reporting:** a careful article about a primary source. Use it to find the primary source and for context. If the primary source is not readable, the page says who reports the fact.
3. **Weak:** forums, aggregators, SEO pages, pages without author or date, AI-generated summaries, Wikipedia. Use them only to find better sources.

- A statement with only a weak source is removed or labelled as weakly sourced on the page.
- A forum post is primary for what its author said, not for whether it is true. A press release is primary for what an organization claims. Read the study or the data behind it.
- Where a topic differs by country, start with Austria and the EU: RIS and EUR-Lex for law, Statistik Austria and Eurostat for data, the responsible authority for rules.

## Is the source current?

- Record two dates per source: the publication date and the date of the data in it. An article from this year can rest on data that is four years old.
- Look for a newer version: a new edition of the standard, a newer data release, a correction, a retraction, a follow-up study, the documentation of a newer release. Put the current year into the query.
- Software: read the documentation and the release notes of the current release, and name the version on the page. A "latest" link drifts, so link the specific version when the page describes its behaviour.
- A preprint is not a reviewed paper. Say which one the source is.
- For a paper, list what cites it: `curl -s 'https://api.semanticscholar.org/graph/v1/paper/arXiv:<id>/citations?fields=title,publicationDate,externalIds&limit=200'`. Later papers of the same authors show the current state. `https://api.crossref.org/works/<doi>` gives the venue, the date and the pages for a DOI, and `https://export.arxiv.org/api/query?id_list=<id>` gives the journal reference of a preprint. The first address answers 429 after a few requests in a row. For a physics paper, INSPIRE is a second record: `https://inspirehep.net/api/arxiv/<id>?fields=titles,citation_count,authors.full_name` gives the record with the count of citations, and `https://inspirehep.net/api/literature?q=refersto:arxiv:<id>&fields=titles,preprint_date&sort=mostrecent` lists the papers that cite it. A manuscript that is only in a repository or on a web page has no record there. Search arXiv for its title in the abstracts of later papers before you plan the page: `https://export.arxiv.org/api/query?search_query=abs:%22<title words>%22&sortBy=submittedDate&sortOrder=descending`. Reason: on one page this search came only in the last check, and it found a preprint that named older work behind the manuscript, so a section had to change.
- Some servers refuse automatic access, also when the link is correct: the ACM, AIP, the AMS, PNAS, the APA, the Royal Society, Sage, Wiley, JAMA, the BMJ, the NEJM, Science, Oxford University Press, Taylor & Francis and the journals of the AACR and of ASCO answer a DOI with 403, `www.ftc.gov`, `www.nih.gov`, `www.gao.gov`, `www.asco.org`, `www.spektrum.de`, `publications.ias.edu` and `www.reddit.com` answer 403 (a report of the GAO opens at `files.gao.gov/reports/<number>/index.html`), ScienceDirect and `pmc.ncbi.nlm.nih.gov` show a captcha, and `feynmanlectures.caltech.edu` blocks `curl` and the fetch tool. Do not work around a refusal. Take the fact from a source that you can read, and name the refusal in the pull request. `python3 tools/learn.py links <slug>` requests every link of the page and prints for each DOI the title that Crossref has, so it shows a refusal, a DOI that does not exist and a DOI of another paper. Copy a DOI from the record of the paper and do not build it from the pattern of the journal: one built DOI had the wrong journal code and answered 404. Do not write an arXiv id from memory either, because a wrong id opens a paper of another field with status 200: find the id with `https://export.arxiv.org/api/query?search_query=ti:%22<title>%22`, and read the title of what you saved. For a paper in the life sciences, psychology or PNAS, Europe PMC is such a source: `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:<doi>&format=json&resultType=core` returns the abstract, the PMC id and `isOpenAccess`, and `https://www.ebi.ac.uk/europepmc/webservices/rest/<PMC id>/fullTextXML` returns the full text of an open-access paper. It also lists a correction of the paper: read it. It answers 500 for an author manuscript without an open licence, although the paper has a PMC id. This answer is an HTML page: a script that saves the answers tests each one for `<front>`, or it stores ten error pages as sources. Then `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=<PMC number>&rettype=xml` returns the full text of most of them, and `db=pubmed&id=<PMID>&rettype=abstract&retmode=text` returns an abstract. This server answers `API rate limit exceeded` to more than three requests a second: call it one request after the other. Europe PMC can need 50 s for one answer: send the requests of a session together, `xargs -P 5` with `curl --max-time 100`.
- Call `curl` with its own identification and set no browser `User-Agent`. A false identification works around a refusal, and it can cause one: the Guardian answered 403 to a browser name and 200 to plain `curl`.
- In a cloud session, a refusal of every host in the first minutes can be temporary. Test one address again before you plan around it. A fetch tool or a fetch subagent that answers `getaddrinfo ENOTFOUND` there cannot resolve names, and the site did not refuse: load the page with `curl`. `github.com` pages of other repositories stay refused there: read a file at `https://raw.githubusercontent.com/<owner>/<repo>/<branch>/<path>`, and confirm a link to a folder through its `README.md` at that address. A public Zulip channel answers `curl` only at `/json/messages` and only with the extra narrow entry `{"operator":"channels","operand":"web-public"}` before the channel and the topic. Without it the answer is 401, which is no refusal of the site. To count in a public repository: `gh api -X GET search/issues -f q='repo:<owner>/<repo> is:pr is:merged' --jq .total_count` gives a number of pull requests (and without `--jq`, for each one its title, author, dates, state and the start of its text, which is the only view of a pull request of another repository there), and `git clone --depth 1` followed by `git fetch --filter=tree:0 --depth=100000 origin <branch>` gives the whole history for `git log`. Do not give `git log` a path there: it then loads every tree one by one and does not end. For counts per day, write `TZ=UTC git log --date=format-local:%Y-%m-%d --format=%cd`, because the other date formats use the time zone of each committer. `git ls-tree -r --name-only FETCH_HEAD` lists every file, and a statement that the repository has no file of some kind needs this whole list: a search in one folder missed files that another folder held.
- If the newest source is old, the page says how old.
- Every number that can change carries its date on the page.

## Read the source itself

- Read the full text. A search snippet, an abstract or a press release is not the source, because it shows a sentence without its context.
- A page that `curl` shows with headings and empty frames fills them by script. Its numbers are in data files: find their names in the scripts that the HTML loads, and read the files. They are the primary source, and a file with a hash in its name is a link that does not change.
- A summary from a fetch tool or a subagent is not the source either. It rewords the text and can change a number: in one session a table value of 6 came back as 66. Use the summary to find the passage. Then load the raw page (`curl`), search it for each number that goes on the page, and read the lines around it. For a paper on arXiv, the full text is at `https://arxiv.org/html/<id>`. For a PDF, `pdftotext -layout` gives text that `grep` can search. For a PDF with two columns, leave out `-layout`: it puts the lines of both columns side by side, and a sentence then reads on into the other column. For a post on X, `https://cdn.syndication.twimg.com/tweet-result?id=<id>&token=a` returns the text as JSON, and of a long post only the first 280 characters. A page that quotes the whole post gives the rest: compare its start with the JSON before you use it. If the address answers 403, the post is not readable: take its content from the article that reports it, name the article on the page, and leave out what only the post could confirm. For a thread of a Discourse forum (the address has the form `/t/<name>/<topic number>`), `https://<forum>/raw/<topic number>?page=<n>` gives 100 posts for each page as plain text, each with its author, its number and the time of its last edit, and `https://<forum>/t/<topic number>.json` gives the count of posts and of participants, the time of the last post and the name that each user shows. The time at which a post was written is `created_at` in `https://<forum>/posts/by_number/<topic number>/<post number>.json`: take the time for a timeline from there, because an edited post shows a later time in the raw view. Post numbers have gaps where a post was deleted, so the last number is higher than the count of posts. Write "post number 218" for a place in the thread and "216 posts" for a count. A public Zulip forum (`<name>.zulipchat.com`) returns the posts of a topic as JSON without a login: `curl -sG 'https://<name>.zulipchat.com/json/messages' --data-urlencode 'anchor=oldest' --data-urlencode 'num_before=0' --data-urlencode 'num_after=300' --data-urlencode 'apply_markdown=false' --data-urlencode 'narrow=[{"operator":"channels","operand":"web-public"},{"operator":"channel","operand":<id>},{"operator":"topic","operand":"<topic>"}]'`. The channel id is the number in a link to the forum. For the next 300 posts, set `anchor` to the last id. `curl -s 'https://<name>.zulipchat.com/json/users/me/<channel id>/topics'` lists the topics of a public channel, newest first: read the neighbours of a thread, because news about its subject often has its own topic.
- If you saw only a snippet or an abstract (paywall), record that in the fact list and show it in the source entry on the page.
- Save the text of each source as a file in your scratch folder when you first load it, one file for each source. Print only the lines around a search word, never the whole file. In the second fact check, search each file for the key word of each claim: `grep -o -i -E '.{0,150}<word>.{0,150}' <file> | head -2`. Write `.` in place of each space next to a number or a unit: a saved text has no-break and thin spaces there, and the pattern `50 %` then finds nothing. Reason: the saved text does not change between the two checks, and a long page that goes into your context costs the session its memory. On one page this search found a wrong year and three statements that no source gave.
- Read each number in context: unit, year, region, and what exactly was counted. A list that its source opens with "include" or "such as" is not complete: name its entries, and do not write their number as the count of the whole.
- Numbers from two sources may be combined only when they measure the same thing. A combined number is an inference.
- A benchmark of a library measures the library, not the algorithm of the paper behind it. Before you explain one of its numbers, read what the library adds, in its README and in the code of the measured path. In one session a fast lookup came from a filter that the library had added.
- Link the exact page, not the home page of a site. Open every link once more before the hand-over, also the links in the text and in the glossary: `curl -sIL --max-time 30 -o /dev/null -w '%{http_code} %{url_effective}\n' <url>` shows the status and where a redirect ends. A server can refuse only this kind of request: after a 400 or a 405, request again without `-I`. Give every `curl` call `--max-time`, because a server that does not answer otherwise blocks the command for minutes.

## Contested topics

- Check more than one side. Read each side in its own words and in its strongest form.
- The page says who holds which position and what evidence each side gives, and separates what all sides accept from what is disputed.
- Do not settle on the page what the sources do not settle. Reporting what most experts think is fine, with a source for that.

## Fact list

Keep it while you collect. It stays in your working notes. Its content goes into the page and the pull request.

| Field | Content |
|---|---|
| Statement | one fact, number, name or date |
| Source | URL of the exact page |
| Dates | published, date of the data, day you read it |
| Read as | full text, abstract only, snippet only |
| Kind | sourced, inferred, own knowledge |
| State | confirmed by a primary source, single source, disputed, unresolved, weak |

## How the three kinds appear on the page

**Sourced:** a source says it and you read the source. Name the source in the sentence when the statement is important or surprising, with the date when timing matters: "Eurostat counts ... (data of 2025)".

**Inferred:** you conclude it and no source says it, for example a result computed from two numbers, a comparison, a cause, a forecast. Mark it in the sentence ("This page infers ...", "No source says this directly. It follows from ...") and show the calculation or the steps, so the reader can check it.

**Uncertain:** disputed, unresolved, or weakly supported (single source, weak source, abstract only). Say it in the same sentence and say why. If you cannot say why it is uncertain, you do not know enough about it: search more or remove it.

**Own knowledge:** stable textbook knowledge may be explained without a source (how a hash table works, what a derivative is). If a main statement of the page rests on your own knowledge, find a source for it anyway. Say what comes from your own knowledge once, as a list in "How sure is this?". Do not say it in the text: six sentences such as "this is textbook physics from the knowledge of the model" interrupted the reader on one page.

## Section "How sure is this?"

It comes directly before "Sources" and gives the overview in three rows (markup in `components.md`):

- **Sourced:** which main statements rest on primary sources, and which only on reporting.
- **Inferred:** every important inference of the page, and what comes from the model's own knowledge.
- **Uncertain:** what is disputed, unresolved or weakly sourced, and which sources were read only as a snippet or an abstract.

Write the true state. For an empty group, say so: "This page makes no inferences beyond its sources."

If the page is about the company that made the model that writes it, or about a model of that company, the row "Uncertain" says so, and it names each source that comes from this company. Reason: the reader weighs a text about a company differently when a product of the company wrote it.

## Source list

One entry per source, primary sources first: who, what, then kind and date. Append "abstract only" or "reported by ..." where it applies.

```html
<ul class="sources">
  <li><a href="https://...">Eurostat: Electricity prices for household consumers</a> &middot; official data, second half of 2025</li>
  <li><a href="https://...">Miller et al.: Name of the study</a> &middot; reviewed paper, March 2026, abstract only</li>
  <li><a href="https://...">Der Standard: Name of the article</a> &middot; reporting, 3 November 2026</li>
</ul>
```

## Stories in progress

- The page starts with a status box that carries a date. Write the time of the last update of a source into the text. "Now" is not a time.
- When the state changes, every place that repeats it must change too. See "Update a page" in `SKILL.md`.
