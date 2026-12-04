# Page text

Aim: the reader understands each sentence on the first reading and learns something from it.

Contents: The reader · Sentences · Terms and comparisons · Links · Formulas and code · Page structure · Questions for learning · Numbers and times · Honesty in the text · German · Final read

## The reader

Write for this reader unless the user names another:

- A software engineer, 45 years old in 2026, with a long career and C++ experience. Lives in Austria.
- Intelligent, short of time, sceptical. Asks "How do they know that?" and "What does it cost?". Answer both.

This is Martin, the publisher. The page is public and others read it, so do not name or describe the reader on the page, and put no personal data there.

**Knows, so do not explain:** programming, data structures, algorithms and their cost, how a computer works (memory, caches, threads, networks), the usual tools (compiler, Git, shell), and the mathematics and logic an engineer uses. Use the exact terms.

**Does not know, so explain at first use, in one sentence:** terms of other fields (medicine, law, finance, biology, physics beyond school, history). An abbreviation and a symbol are terms too: say in words what CPL, Λ or σ stands for, and write "is proportional to" instead of ∝. The first use is where the reader meets the term, also in the opening or in a card. The term tip does not replace it: the sentence must be clear without a hover, because a phone has none. Specialist corners of software outside daily work (database internals, the inside of a machine learning model) also need an explanation, starting from what an engineer knows.

**Depth:**

- Explain the mechanism: how it works, with which numbers, at what cost, within which limits, and how it fails.
- Say how a result was measured. A number without its method is worth little to this reader.
- Start where a news article stops. Skip what a headline already says.
- Keep the difficult part. It is the reason for the page.
- Delete a section that tells this reader nothing new.

**Focus:**

- Metric units, euro, 24-hour clock.
- Where a topic differs by country (law, tax, prices, health system, energy, product availability): Austria first, then the EU, then elsewhere. Do not explain what everyone in Austria knows.
- Where a topic depends on age or life situation (health, money, work), take a person of about 45 in mid-career as the main case.

## Sentences

The page text uses plain language: short, exact sentences are fast to read, also for an expert. Plain sentences do not mean simple content.

- One statement per sentence, mostly under 20 words. Active voice.
- One word for one thing across the page. If it is "zone", it stays "zone".
- Verbs instead of nouns built from verbs: "check", not "perform a verification". The simple word: "use", not "utilize".
- No idioms, irony or wordplay. They slow reading and invite misreading.
- Avoid these patterns: "not X, but Y", a colon before a surprise, rhetorical questions in a series, filler such as "it is worth noting".
- Section headings say what the section tells: "Why it took 167 years", not "Background". Keep them short, because the navigation shows them.

## Terms and comparisons

- Software terms need no explanation: "cache miss", "race condition", "amortized O(1)".
- Keep the exact term. "Latency" is better than "a kind of delay".
- Every term from outside software, every abbreviation and every symbol of the field gets a glossary entry and a term tip ("Term tip" in `components.md`). The reader is new to the field and hovers over a term that the text explained three sections earlier. This includes an advanced term of the field that the text uses without a definition, for example "optical depth", and each symbol of a formula.

## Links

- Link the first mention of a project, an organisation, an instrument, a dataset, a paper, a law or a software to its own page. The reader can then go one step deeper without a search.
- A glossary entry may end with one link to a page that explains the concept further, for a reader new to the field. An encyclopedia article (Wikipedia) is acceptable there, because it is reading help and not a source.
- A link is not a source. A fact on the page still needs its entry in "Sources".
- Link another page of this site where it explains a term that this page needs: `<a href="../<folder>/">`, with `#s02` for one section. `check` tests that the folder exists.
- Write the link on the name itself: "the [Planck satellite]", not "see [here]". At most about one link per paragraph, so the text stays readable.
- Use a comparison only where it speeds up a new idea, and prefer an exact one from software (a cache, a queue, a checksum, interface and implementation). Say where it stops holding. One comparison per idea.

## Formulas and code

- For a mathematical relation, show the formula (markup: "Formula" in `components.md`). Do not write an equation as code: a function that only evaluates a formula says less than the formula and takes longer to read.
- Use the same notation in the formula and in the text around it, and explain each symbol where it first occurs.
- Say where a formula comes from: the principle that it follows from, or who stated it and when, with a source. This reader asks "How do they know that?" of a formula too.
- For an algorithm, a data layout or an interface, show code. This reader reads ten lines of code faster than a paragraph about them.
- C++ unless the topic has its own language. Name the required standard, for example C++20.
- At most about 25 lines per example, and only the parts the idea needs.
- The code must be correct. Compile and run it when a compiler is available. Otherwise say in the pull request that it was not compiled.

## Page structure

1. **Opening:** topic line, title, three or four sentences on what the question is and why it matters. It says what the main term of the title is.
2. **Status box:** only for a story in progress or one important limit. A page on a story in progress also starts its sections with the state of each claim and one timeline, so that an update changes these two and not the explanation (`SKILL.md`, "Update a page").
3. **Three summary cards.** A reader who stops here has the essentials. The reader sees them before any section, so they use only terms that the opening explained. "Explain it back" shows the cards as the main points of the page, so each card is a full statement.
4. **Numbered sections,** each answering one sub-question.
5. **"What this means in practice":** if the topic affects the reader's work or life. If it does not, say so.
6. **Terms:** the glossary that the term tips show.
7. **"How sure is this?"** then **"Sources"** (`research.md`).
8. **Page note:** where the page simplifies, and the date of the facts.
9. **"Test yourself":** the questions (next heading). It is the last section, and the page shows it closed.

Nothing between the title and the page note asks the reader a question or hides a part. The reader found questions in the text annoying. Most of the time, the aim is only to read.

Length: as a rough guide, 1,500 to 3,000 words from the title to the section "Terms". `texts` prints this number. It is no limit. A page may be longer if each section still tells the reader something new, and no fact is cut to reach a number.

## Questions for learning

Reading a clear page feels like learning, but little stays. The reader keeps more after producing an answer from memory. All questions of a page are in its last section, "Test yourself". It is closed until the reader opens it, so the text must be complete without it. Markup: "Learning parts" in `components.md`.

- **Each question is clear alone.** The reader meets it at the end of the page and again on the review page, without the text or the figure that it is about. Give the values that the reader needs in the question, and name the section if the question is about one example or one chart.
- **Every answer is a fact of the page.** A question adds no fact. Its answer keeps the limits of the text: a value that the page computed is "computed on this page", and an inference stays marked. The second fact check covers each answer and each `why`.
- **Wrong answers** (of an `ask`) are errors that a careful reader could make: the reverse direction, the common misreading, a value that is off by the usual mistake. No joke answers, and about the same length for each answer. Move the right answer to a different position in each question.
- **Questions from memory** (`q`, three to five) ask for an explanation: why, how, what follows. A question for one number or one date trains nothing. Take them from different main sections. An answer has one to three sentences.
- **One `q` sends the reader to a source:** "Open ... and find ...", with the link to one source of the page and a number that is easy to find there (a table, the abstract). Use a source that opens without payment. Reason: the reader checks a fact of an AI page at its origin, one time per page.
- **One `ask` is "One of these statements is false. Which one?"** with three statements from different sections. The false one is a misreading that the page corrects. The `why` says which one is false and what the page says instead.
- **The position to argue against** is one sentence that the page shows to be wrong or too strong, and that a reasonable person could hold: the headline version of the story is often right. An AI model will defend it against the reader.

## Numbers and times

- Exact value with unit, plus what was measured and when. Round only when the exact value carries no meaning.
- Give a very large or very small number a relation: a ratio, an order of magnitude, a value the reader knows.
- Format: 1,000,000 and 30.1.
- Times with zone, in UTC. Add Austrian time (CET or CEST) when the time of day matters to the reader.

## Honesty in the text

- Keep three things apart in the wording: what a source says, what the page infers, what is uncertain (`research.md`).
- Name who says it: "Scientific American reports ...", "The author writes ...".
- Date every state that can change: "status of 21 November 2026".
- Say where you simplify and what you could not check.
- Keep the story as large as the facts. No "revolution" unless the sources use the word.
- On contested topics, present the positions fairly and give no verdict of your own.
- Build the page from the reader's question. Do not follow the structure of a source article.

## German (only on a page with German text)

- Address: "Sie", used rarely.
- German as written in Austria: "Jänner", "Bankomatkarte".
- Short main clauses with the verb early. No long noun chains.
- Use the German term where one is common ("Primzahl"). Keep English terms that German-speaking engineers use ("Cache", "Thread", "Commit") and proper names ("Lean", "GitHub").
- Quotation marks: „so“. Numbers: 1.000.000 and 30,1. Times in Austrian time with "MEZ" or "MESZ".
- Mark English sources with "(englisch)" in the source list.
- Translate the meaning, not the words. Both texts say the same things with the same limits.

## Final read

Read the whole text once as the reader and test every sentence twice:

- Would a software engineer who is new to this subject understand it now? If not, change it or add the missing step before it.
- Does it tell this reader something? If not, delete it.
