# Page text

Aim: after one reading, the reader can explain the answer of the page to a colleague, with its reasons.

Contents: The reader · Understanding first · A story, and not a list of facts · Sentences · Terms and comparisons · Links · Formulas and code · Page structure · Questions for learning · Numbers and times · Honesty in the text · German · Final read

## The reader

Write for this reader unless the user names another:

- A software engineer, 45 years old in 2026, with a long career and C++ experience. Lives in Austria.
- Intelligent, short of time, sceptical. Asks "How do they know that?" and "What does it cost?". Answer both.
- A novice outside software. Physics, chemistry, biology, medicine, law, finance and mathematics beyond the daily work of an engineer are at the level of school, many years ago.
- Reads a page once, to understand the topic. The reader does not look up values there.

This is Martin, the publisher. The page is public and others read it, so do not name or describe the reader on the page, and put no personal data there.

**Knows, so do not explain:** programming, data structures, algorithms and their cost, how a computer works (memory, caches, threads, networks), the usual tools (compiler, Git, shell), and the mathematics and logic an engineer uses. Use the exact terms.

**Does not know:** everything outside software. A term, which is a name for a thing, needs one sentence at its first use. An idea, which is a reason why something happens (spin, a quantum effect, a statistical test), needs more than one sentence: "Understanding first". Terms come from every other field (medicine, law, finance, biology, physics, history). An abbreviation and a symbol are terms too: say in words what CPL, Λ or σ stands for, and write "is proportional to" instead of ∝. The first use is where the reader meets the term, also in the opening or in a card. The term tip does not replace it: the sentence must be clear without a hover, because a phone has none. Specialist corners of software outside daily work (database internals, the inside of a machine learning model) also need an explanation, starting from what an engineer knows.

**Focus:**

- Metric units, euro, 24-hour clock.
- Where a topic differs by country (law, tax, prices, health system, energy, product availability): Austria first, then the EU, then elsewhere. Do not explain what everyone in Austria knows.
- Where a topic depends on age or life situation (health, money, work), take a person of about 45 in mid-career as the main case.

## Understanding first

The reader found a page too dense that had exact values, constants and formulas in most paragraphs. The same page named the ideas under its topic (a quantum effect, spin, a result of relativity) in one sentence each and went on, so the reader could not follow it. A page is there to be understood. It is no collection of facts.

- **Few ideas, each one explained in full.** Three to five ideas carry a page. Leave out a fact that is true and interesting if the answer does not need it.
- **Build a chain.** Each step rests on the step before it, on daily experience or on software. For each idea, ask what the reader must know before it, and put that first. Write the chain as a list before you write HTML (`SKILL.md`, step 3).
- **Explain each idea that the page names.** Say what it means in plain words, why it is so, and give one example or picture. If nobody knows why, or physics takes it as a basic fact, say that. "This is a result of special relativity" names a field and explains nothing. If the full reason needs more than the page can hold, give the core of the reason in a paragraph, say that it is the short form, and link to more. An idea that the answer does not need stays out.
- **Start with a concrete case:** an observation from daily life, an experiment, an example with small numbers. The general statement comes after it.
- **One new idea in a paragraph.** Say what follows from it before the next idea starts.
- **Words before a formula.** Say a relation in words: "at twice the distance, the force is an eighth". Show the formula only if the page works with it afterwards, in a figure or in an argument, and only after the words. A page seldom needs more than three formulas.
- **Few numbers.** A number is in the text if the reader needs it to understand the idea, or if it is the answer or the news of the page. Round it and compare it: "a few thousand times too weak", not "2,600 times". Leave out constants with their digits, and the names and years of discoverers that the story does not need. An exact value that some reader may want goes into a figure, a table or a caption.
- **Say how they know,** in one plain sentence, where a statement is surprising. Leave out the details of the measurement.
- **Keep the difficult part and give it room.** It is the reason for the page. Take the room from the facts around it.
- **In software, start where a news article stops.** Outside software, start at the beginning.
- Delete a section that tells this reader nothing new.

On a story in progress, the state of each claim and the timeline carry the counts and dates of the news. These rules hold for the sections that explain.

`texts` counts the numbers and formulas in the paragraphs and lists each paragraph with many of them. Give each listed paragraph a reason, or change it. The two pages for a lay reader have about 2 numbers for each 100 words.

## A story, and not a list of facts

The reader said of a page that explained every idea: it feels like a list of facts, with no story and nothing that makes it interesting. A page needs a thread that pulls the reader from the first paragraph to the last.

- **Open with the puzzle.** Find what is strange about the topic: something that should not be possible, that nobody could explain for a long time, or that goes against what the reader expects. The opening states it. The cards below still give the answer, for the reader who stops there.
- **One thread through all sections.** A section starts with the question that the section before it left open, and it ends with what is open now. A section that only adds a fact to the last one breaks the thread.
- **Show the search.** Say who was stuck on the question, what they tried, and what went wrong: a doubt, an error, an accident, a right result with a wrong reason. Take a person or an episode only if it carries an idea of the chain. An episode is a fact, so it needs a source. If the source doubts the episode, say so.
- **Say what is surprising,** in a plain sentence, at the place where the reader can see it: "the compass showed an effect of relativity on a desk".
- **Close the circle.** The last section before "Terms" comes back to the puzzle of the opening and says what is still open.
- The facts carry the interest. Do not add it with adjectives ("amazing"), with a tease or with a joke. "Sentences" and "Honesty in the text" still hold.
- A story costs words. Take them from captions and from facts beside the thread.

## Sentences

The page text uses plain language: short, exact sentences are fast to read, also for an expert. Plain sentences do not mean simple content.

- One statement per sentence, mostly under 20 words. Active voice.
- One word for one thing across the page. If it is "zone", it stays "zone".
- Verbs instead of nouns built from verbs: "check", not "perform a verification". The simple word: "use", not "utilize".
- No idioms, irony or wordplay. They slow reading and invite misreading.
- No phrase that the reader can take for a term of the field. In a text on physics, "the problem is deeper than one weak force" reads as a statement about the weak force of nuclear physics. Read each pair of adjective and noun once for this: weak force, strong field, dark matter, free energy, normal form.
- Negate with "not": "a nail is not a magnet". The form "a nail is no magnet" is rare in English and slows the reader.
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
- Order the sentence so that a word follows a link to another server, and no comma or full stop. The theme draws the icon after such a link as a box of its own, so the line can break after it, and the comma then starts the next line. Remove this rule when the theme keeps the icon and the next character together.
- Use a comparison only where it speeds up a new idea, and prefer an exact one from software (a cache, a queue, a checksum, interface and implementation). Say where it stops holding. One comparison per idea.

## Formulas and code

- "Understanding first" says when a page shows a formula. Markup: "Formula" in `components.md`. Do not write an equation as code: a function that only evaluates a formula says less than the formula and takes longer to read.
- Use the same notation in the formula and in the text around it, and say in words what each symbol stands for where it first occurs.
- Say in one sentence which principle the formula follows from. This reader asks "How do they know that?" of a formula too.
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

Length: as a rough guide, 1,500 to 3,000 words from the title to the section "Terms". `texts` prints this number. It is no limit. A page may be longer if each section still tells the reader something new, and no fact is cut to reach a number. A page outside software that follows "Understanding first" gets long, because each idea needs its paragraphs: the page on magnets has 5,200 words with its story. If a page passes 3,000 words, first test whether it needs each of its ideas, and say the number in the pull request.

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

- "Understanding first" says which numbers a page needs. Round a number to what the idea needs: "about 770 °C". Give the exact value, with its unit and with what was measured and when, only where it is the result that the page reports.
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

Then test every section: can the reader say in two sentences what it showed and why? Does each idea that it names have its explanation on the page?
