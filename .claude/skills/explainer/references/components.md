# Theme parts

All parts live in `site/assets/theme.css` and `site/assets/theme.js`. Use them as they are. `site/2026-11-21-riemann-hypothesis-claim/index.html` shows every part in use. That page has German text, so its elements carry `data-i18n` keys. An English page has none.

Contents: Page frame · What the build adds · Colours · Text parts (with term tips and links) · Learning parts · Figures · Chart helpers · Rules for graphics · Pitfalls · A second language · Review mode · Cover

## Page frame

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Title in English</title>
<script type="application/json" id="explainer-meta">{ ... }</script>
<!-- learn:head -->
<style>/* only what this page needs */</style>
</head>
<body>
<!-- learn:header -->
<main class="explainer">
  <header> ... <h1>...</h1> <!-- learn:byline --> ... </header>
  <section> ... </section>
</main>
<!-- learn:footer -->
<script>/* page script */</script>
</body>
</html>
```

The build replaces the four `learn:` markers. The viewport tag, font links, site bar and footer come from the build.

## What the build adds

- **Section ids and anchors.** Write each section exactly as `<section>` followed by `<span class="num">01</span>` and one `<h2>`. The build turns this into `<section id="s01">` and makes the number a link. Write no ids yourself. Every section has its own number.
- **Text size.** The buttons "A−" and "A+" in the site bar set `--fs` on `<html>`, from 0.875 to 1.5, and every size in `rem` or `em` follows. So give HTML text and its spacing a size in `rem` or `em`. `check` rejects a text size in px in the `<style>` of a page, except for text in an SVG chart (a rule with `fill`), which keeps its size. For a width or a position that must not grow with the text, use `calc(N*var(--u))`: `--u` is one rem at the normal size.
- **Section navigation.** With three or more sections, the current section shows under the site bar, and on a wide screen all sections show in the left margin. The text is the `<h2>`, so keep headings short.
- **Wide figures.** On a desktop, a `<figure>` that is a direct child of a section is 10 rem wider than the text.
- **"Read next"** cards for up to three other pages.
- **`share.png`** from the English title, the tags and `cover.svg`. Chat programs show it for a link. The cover appears large on white there.

## Colours

Use the variables and write no colour values in a page, because the dark mode swaps the variables.

| Variable | Use |
|---|---|
| `--paper`, `--surface` | page background (sand), background of cards and figures (lighter than the page) |
| `--ink` | text, and all that the reader can click: links, buttons, the pressed button of a group |
| `--muted`, `--rule` | secondary text and labels, lines |
| `--c1` | main series of a chart (teal) |
| `--c2` | second series (plum) |
| `--c3` | highlight: the thing the reader must look at (terracotta) |
| `--c4` | a third series, only where a chart needs one, and the edge or label of a permitted range (`--band` is its transparent fill) (green) |
| `--sun` | the top edge of the status box, nothing else |
| `--good`, `--warn` | state only (passed, open), never decoration |
| `--tint` | quiet background for small boxes |

Give each colour one meaning per page and keep it. A colour in the text never means "link": a link is dark and underlined. The summary cards take `--c1`, `--c4` and `--c2` as "first, second, third" from the theme. Do not name a colour in the page text ("the green zone"). Name the thing ("the shaded zone", "the dashed line"), because a new look changes the colours: the first Riemann page says "green zone" and "red line", so the theme must keep `--band` green and `--c3` reddish.

Fonts: the page text is a serif font (`--font-text`), also in cards and boxes. The sans font (`--font-ui`) is for labels, controls, tables and everything inside a figure except its title, and the theme sets it there. In the `<style>` of a page, text in a chart and a small label use `var(--font-ui)`. Reason: the reader asked why two boxes of a draft used two fonts, so the font must follow the kind of text and not the box.

The fixed-width font (`--font-mono`) means code: a code block, terminal output, a log, and a code word with the class `mono`. Do not use it as a style for labels, dates, numbers or chart text, and not for a formula. `check` rejects it in the `<style>` of a page.

## Text parts

```html
<span class="eyebrow">Physics</span>             <!-- topic line above the title -->
<p class="lead">...</p>                          <!-- opening paragraph -->
<span class="num">01</span>                      <!-- section number, above each h2 -->
<p class="aside">...</p>                         <!-- a comparison, or a limit of the page -->
<p class="small">...</p>                         <!-- a less important note -->
<span class="mono">canvas.rs</span>              <!-- code word inside a sentence: a file, a command, an identifier -->
<ul class="plain"> <li>...</li> </ul>            <!-- normal list -->
<p class="page-note">...</p>                     <!-- last element in main: limits, date of the facts -->
```

### Code block

Escape `<`, `>` and `&`. A phone shows 37 characters per line and hides the rest of a longer line until the reader scrolls the block. `try` reports such a block with its longest line. Put a comment where the reader should look.

```html
<pre class="code" data-lang="cpp"><code>// C++20
std::span&lt;const int&gt; s{v};
</code></pre>
```

`data-lang` switches on syntax colours: `cpp`, `c`, `js`, `py`, `sh` or `rust`. `theme.js` colours comments, strings, numbers and keywords when the page loads. Write plain text inside `<code>`, with no `<span>` of your own. Leave `data-lang` out for output, pseudocode or any other language. A new language needs its keyword list in `KEYWORDS` in `theme.js`.

### Formula

Write mathematics as MathML, which browsers draw without a library. `writing.md` says when a formula is the right form. Inline: `<math>` inside the sentence, also for a single symbol, so that a symbol looks the same in the text and in the formula. On its own line:

```html
<div class="formula"><math display="block">
  <mi>D</mi><mo stretchy="false">(</mo><mi>z</mi><mo stretchy="false">)</mo><mo>=</mo>
  <mfrac><mi>c</mi><msub><mi>H</mi><mn>0</mn></msub></mfrac>
  <msubsup><mo>&int;</mo><mn>0</mn><mi>z</mi></msubsup>
  <mfrac><mrow><mi>d</mi><mi>x</mi></mrow><mrow><mi>E</mi><mo stretchy="false">(</mo><mi>x</mi><mo stretchy="false">)</mo></mrow></mfrac>
</math></div>
```

- `<mi>` variable or function name, `<mn>` number, `<mo>` operator or bracket. `<msub>`, `<msup>`, `<msubsup>`, `<mfrac>`, `<msqrt>` take their parts as children. Group several elements into one part with `<mrow>`.
- Put `stretchy="false"` on every bracket around flat content. Without it, a bracket grows to the height of the tallest element in the row, for example a fraction next to it.
- Write a sign as `<mo form="prefix">&minus;</mo>` when it follows another operator, as in "= −1". Without it the minus gets the wide spacing of a subtraction.
- Set a symbol as `<math>` in every HTML text: headings, labels, legends, number boxes, cards and the glossary. For a value that the script writes, set `innerHTML` with `<math>`. Text inside an SVG chart stays plain, because MathML does not work there.
- Do not write `xmlns` on `<math>`. HTML does not need it.
- A power of ten in the text is a formula too: `<math><msup><mn>10</mn><mrow><mo form="prefix">&minus;</mo><mn>15</mn></mrow></msup></math>`. `check` rejects `<sup>` and `<sub>`, because they lift the line. A line can break between a formula and its unit, so keep them together: `<span class="nw">1.7 &times; <math>...</math>&nbsp;m</span>`. The theme joins a formula with the sign directly after it and with the bracket directly before it when the page loads, so write no span for these. It does not join text that the page script writes later: `try` reports a break there at 390 px, and `nw` joins it. Text in an SVG chart uses the Unicode signs (10⁻¹⁵).
- A formula wider than a phone scrolls inside its block, and `try` reports it. Aim for under about 330 px at 390 px width: name a long term in the text and use the name.
- The formula uses a math font of the device and loads none. A device without one shows plainer signs, and a tall root or bracket does not grow there. So keep the content of `<msqrt>` and of stretching brackets flat.

### Term tip

A term in the text shows its glossary entry in a small box: on hover with a mouse, on a tap, and on keyboard focus. Without script, the term is a link to the entry. The text of the box lives only in the glossary, so the page explains each term once, and the glossary is the version for print and for screen readers.

```html
<p>... the <a class="term" href="#t-cmb">CMB</a> fixes the far end ...</p>

<dl class="gloss">
  <div id="t-cmb"><dt>CMB</dt><dd>Cosmic microwave background: ... <a href="https://...">ESA: Planck and the CMB</a></dd></div>
</dl>
```

- The glossary is the section with the heading "Terms", before "How sure is this?". `terms` skips a section with this heading, because it defines the terms.
- The id of an entry starts with `t-`. `check` rejects a term without an entry and a link to a missing id.
- A symbol in a formula: `<mi data-term="t-w" tabindex="0">w</mi>`. The `tabindex` lets the keyboard reach it, and `check` requires it. Put it on the `<mi>` itself, not on `<msub>`.
- Mark the first use of a term on the first screen, in each section, and in each display formula. The reader then finds the tip in the part being read. More marks make the text restless: at most about three marks and one link per paragraph. Drop the marks of the most familiar terms first.
- A mark may hold the word and its symbol together: `<a class="term" href="#t-tau">optical depth <math><mi>τ</mi></math></a>`.
- No link and mark on the same word. A project with an abbreviation: the mark goes on the abbreviation, and its entry ends with the link to the project site.
- Symbols that an engineer knows (∫, ≥, Σ) need no mark. Neither does a term in a heading: the navigation copies the `<h2>`, and a card heading has the term in its text.
- The `<dt>` is the term as the reader sees it, with its full name: `CMB (cosmic microwave background)`. The `<dd>` has one to three sentences and may end with one link to read more. A term inside a `<dd>` stays plain text in the box, so do not mark terms there.
- On a page with German text, the German value of a key holds the same `<a class="term">` as the English. Where German uses another word (MEZ for UTC), the mark goes on that word and the German entry explains both. `check` tests the links in both languages.
- `python3 tools/learn.py terms <slug>` shows `tip` for each abbreviation and symbol that has one. `try` opens and closes every tip once.

### Link to another site

A normal `<a href="https://...">` in the text. The theme adds a small arrow, so the reader sees that the link leaves the page. The source list has no arrows. `check` rejects `http://`.

### Status box

For a story in progress or one important limit. At most one per page, directly under the lead.

```html
<div class="status">
  <b>Status: first checks passed, one check open</b>
  <span>Two or three sentences with a date.</span>
</div>
```

### Change list

For a story in progress, directly under the status box. Closed at the start, newest entry first. Each entry says in one or two sentences what changed for the reader.

```html
<details class="changes">
  <summary><span>What changed on this page</span></summary>
  <ol>
    <li><time>22 Nov 2026</time><span>New section 06 about the second proof.</span></li>
    <li><time>21 Nov 2026</time><span>First version.</span></li>
  </ol>
</details>
```

### Summary cards

Three cards under the lead, or two, one under the other. The theme gives each a number and a colour, and it has three. So `check` rejects a fourth. Keep each heading to one or two short words: it stands in a narrow column beside the text.

```html
<div class="short">
  <div><h3>The riddle</h3><span>Two sentences.</span></div>
  ...
</div>
```

### Comparison cards

Two things side by side. `done` and `open` show a state, `a` and `b` show two equal sides.

```html
<div class="worlds">
  <div class="world a">
    <span class="tag">Proof 1</span>
    <h3>Name</h3>
    <dl><dt>Form</dt><dd>computer file</dd></dl>
  </div>
  <div class="world b"> ... </div>
</div>
```

### Boxes for people or roles

```html
<div class="who">
  <div><strong>Name</strong> did this.</div>
</div>
```

### Check list with state pills

```html
<ul class="checks">
  <li><span class="pill done">Passed</span>
      <span><span>What was checked.</span><span class="d">Detail and source.</span></span></li>
</ul>
```

Pills: `done` (passed), `rep` (reported, not confirmed), `prog` (in progress or open), `no` (not yet). The word in the pill carries the state. The colour only supports it.

### "How sure is this?"

The section directly before "Sources". It uses the check list with three fixed pills. `research.md` says what each row contains. A group may have more than one row.

```html
<ul class="checks">
  <li><span class="pill done">Sourced</span>
      <span><span>Main statements that rest on primary sources.</span><span class="d">What rests only on reporting.</span></span></li>
  <li><span class="pill rep">Inferred</span>
      <span><span>Every important inference of the page.</span></span></li>
  <li><span class="pill prog">Uncertain</span>
      <span><span>What is disputed, unresolved or weakly sourced.</span><span class="d">Sources read only as an abstract.</span></span></li>
</ul>
```

### Timeline, glossary, sources, table

```html
<ol class="steps"><li><time>6 Oct</time><span>What occurred.</span></li></ol>

<dl class="gloss"><div id="t-term"><dt>Term</dt><dd>One sentence.</dd></div></dl>   <!-- see "Term tip" -->

<ul class="sources"><li><a href="https://...">Who: what</a> &middot; kind of source, date</li></ul>

<div class="scroll-x"><table> ... </table></div>   <!-- a table may scroll sideways, the page may not -->
```

A phone shows about four short columns. The columns beyond that are hidden until the reader scrolls, and `try` reports such a table. If the last column carries the main point, make the table narrower: put a note under the text of the first column in `<small>` and keep only a word or a pill in the other cells.

## Learning parts

All questions of a page are in the section "Test yourself", the last section. The page shows this section closed: one line with the number of questions and the button "Show the questions". Nothing else on a page asks the reader a question or hides a part, because the reader wants to read without a stop. `assets/study.js` adds the buttons and stores the answers in the browser. Write only the HTML below. `writing.md` ("Questions for learning") says what a good question is. `check` requires the section on a page published from 29 November 2026 on, and tests the form of each question on every page. The template holds one question of each kind.

**Question with one right answer** (`ask`). `data-right` is the number of the right `<li>`, counted from 1. The reader picks an answer, says how sure it is, and then sees the result and `<p class="why">`.

```html
<div class="ask" id="a-leave" data-right="2">
  <p>Before you look at the chart: what remains when the supernovae are left out?</p>
  <ol>
    <li>Less than 1σ.</li>
    <li>Between 2σ and 3σ.</li>
    <li>3.0σ or more.</li>
  </ol>
  <p class="why">Without the supernovae, 2.6σ remain.</p>
</div>
```

- No `<div>` inside. 2 to 5 answers. `<p class="why">` names the right answer in words, because without script the page shows the list and this paragraph, and nothing marks an answer.

**Question to answer from memory** (`q`). The `<summary>` is the question, the elements after it are the answer. Under the open answer, the reader says "Yes", "Partly" or "No" to "Did you know it?".

```html
<details class="q" id="q-sigma">
  <summary>What does 3.0σ mean here?</summary>
  <p>99.73&nbsp;% of the distribution lies inside the contour ...</p>
</details>
```

**The section "Test yourself",** after the page note and directly before `</main>`. The heading is exactly this, and `<div class="study">` follows it and is the last element of the section. It holds three or more `q`, one or more `ask`, and one position to argue against, in `<q>`. A question in any other place is an error of `check`:

```html
<section>
  <span class="num">11</span>
  <h2>Test yourself</h2>
  <div class="study">
    <details class="q" id="q-w"> ... </details>
    <div class="ask" id="a-false" data-right="2"> ... </div>
    <div class="debate">
      <p>A position to argue against: <q>The final DES data prove that dark energy is fading.</q></p>
    </div>
  </div>
</section>
```

The script adds to this block: the line that opens it, a box "Explain it back" that compares the text of the reader with the summary cards, two buttons that copy a prompt for an AI model (feedback on the explanation, and a debate about the position), and the record of the reader.

- **Ids.** An `ask` id starts with `a-`, a `q` id with `q-`. The browser stores the answer under the folder name and this id. Never change the id of a published question. Give a question with a new meaning a new id.
- **Repetition.** A question of the block is due again 3 days after "Yes" or a right answer, then after 7, 30, 90 and 180 days. After "Partly" it is due sooner (2 days at the start) and keeps its step. After "No" or a wrong answer it is due on the next day and starts again. The site bar shows the number of due questions on every page, with a link to `/review/`. The build writes that page from the `study` blocks of all pages, in English.
- **A term or a link in a question.** A term tip works on the page. On the review page the build removes the tip, and a link to `#s03` gets the address of the page.
- **Pictures and `try`.** `shots` and `try` show the section open and store nothing (`?review`, `?only`, `?study=open`). `try` answers each question once and prints which answer the page marks as right: compare each line with the answer that you mean. For a picture of an answered question: `shots <slug> "a-leave:0,a-leave:3"`. The numbers count the buttons of the question from 0: first the answers, then "A guess", "Fairly sure", "Sure". To see the closed section, open the page with `serve`.
- **German text.** Put `data-i18n` on the `<p>` of a question, each `<li>`, the `<summary>`, each answer paragraph and the `<q>`. Wrap the words before the `<q>` in a `<span>` with its own key. The heading "Test yourself" stays in English in the HTML and gets a key like every heading. The texts that the script adds follow the language of the page at load.

## Figures

Every graphic sits in a `<figure>`. The order inside is fixed: title, controls, legend, chart, numbers, caption.

```html
<figure>
  <div class="fig-title">True count and prediction</div>
  <div class="ctl">
    <label for="xs"><span>Count the primes up to X</span> <output id="xo">X = 100</output></label>
    <input type="range" id="xs" min="2" max="6" step="0.01" value="2">
  </div>
  <div class="legend">
    <span><i class="sw"></i><span>true count</span></span>
    <span><i class="sw c2"></i><span>prediction</span></span>
  </div>
  <svg class="chart" id="cA" role="img" aria-label="One sentence that says what the chart shows"></svg>
  <div class="stats">
    <div><small>Primes up to X</small><b id="rPi">25</b></div>
  </div>
  <figcaption>What the reader must see.</figcaption>
</figure>
```

- Legend marks: `sw` (line in `--c1`), `sw c2` (dashed), `sw c3`, `sw ink`, `sw band` (filled range).
- Action button: `<button type="button" class="act">`.
- Button group, to choose one of a few views: `<div class="seg" id="view" role="group" aria-label="...">` inside `<div class="ctl">`, with one `<button type="button" aria-pressed="true">` for the view at the start and `aria-pressed="false"` for the others. On a click, call `L.press(group, button)` and redraw. Each button is a pill 42 px high, and the group wraps on a phone, so keep each label short. `shots <slug> "view:2"` shows the third button.
- Small picture next to text: `<div class="split"><svg ...></svg><div class="txt">...</div></div>`. It stacks on a phone.
- Chart mark classes: lines `l-c1`, `l-c2`, `l-c3`, `l-ink`, `l-base`; filled range `f-band`; dots `d-c1`, `d-c3`; text `lbl`, `t-c2`, `t-c3`.
- A picture with a fixed layout (diagram, map) is a normal inline `<svg viewBox="...">` with `max-width` and the classes above.
- Photos: next heading.

### Photos

A page holds a photo only if the user asks for pictures or if the topic is a picture, for example an image from a telescope. A drawing of your own explains a mechanism better. Model: `site/2026-12-08-roman-webb-space-telescopes/`, with the classes `photo` and `wipe` in the `<style>` of the page. `wipe` lays two pictures of the same area over each other, and a slider moves the border with `clip-path`.

- Rights: take a picture only if its owner permits the use on a page that you read in this session. NASA and the Space Telescope Science Institute permit it with a credit. No picture of a real person and no logo.
- The caption ends with the credit in the words of the owner and with the date of the picture. The page note says that the pictures are not under the licence of the site. Reason: the footer puts all graphics under CC BY 4.0, and that is false for a picture of another owner.
- File: a JPEG in the folder of the page, 1,280 px wide at most, without metadata: `convert in.png -resize '1280x1280>' -strip -quality 85 name.jpg`. `check` rejects a file over 400 kB, a missing file, and an `<img>` without `alt`, `width` and `height`. An address of `assets.science.nasa.gov/dynamicimage/` returns a smaller copy with `?w=1280&fit=clip`.
- Open the file with your image tool before you write `alt` and the caption, and describe only what it shows. A mosaic can have dark corners without data: cut them off, or name them in the caption.
- Two pictures that the reader compares need the same cut: crop both with the same `-crop` values.

## Chart helpers in `theme.js`

```js
var L = window.Learn;
L.fmt(1234567)                // "1,234,567": a whole number, so L.fmt(4.4) is "4"
L.sgn(-5.13, 1)               // "−5.1": fixed decimals, real minus sign
L.short(250000)               // "250k": short axis label
L.mk('path', {d: d, 'class': 'l-c1'}, svg)   // create an SVG element and append it
L.clear(svg)                  // remove all children

// For a drawing without axes: empty the svg, set its height, return its real width.
var w = L.frame(svg, 240);
L.label(svg, x, y, 'text', 't-c3', 'end')   // chart text; class "lbl" and anchor "start" if left out
L.press(group, button)        // mark one button of a <div class="seg"> as pressed

// Prepare a chart at its real pixel width. Draws the grid and the axis labels.
var p = L.plot(svg, {h: 220, x0: 0, x1: 100, y0: 0, y1: 30});
p.sx(x); p.sy(y);             // data value to pixel
p.w; p.h; p.m;                // width, height, margins {l, r, t, b}

L.onChange(draw);             // calls draw now, and again when the page width or the language changes
```

`L.plot` uses the real width of the element, so chart text has the same size on a phone and on a desktop. This is why a chart is redrawn through `L.onChange` when the width changes.

## Rules for graphics

1. **One graphic, one message.** The caption states it. If it does not fit into one sentence, make two graphics.
2. **Useful at rest.** The start position of each control shows the most instructive state. A caption that names a value of this position says "in the start position", because the caption stays when the reader moves the control.
3. **The reader changes one thing.** One slider or button with a clear effect beats a static picture. Three controls on one chart are too many.
4. **Real data.** Compute the values, or take them from a source and name it with the date of the data. Never draw a curve that only looks about right.
5. **Honest scales.** Bars start at zero. Charts that are compared share a scale. Say when an axis is logarithmic.
6. **Direct labels.** Names at the lines or in a legend above the chart. Axes carry units.
7. **Colour is never the only signal.** Add a dash pattern, a label or a shape.
8. **Phone first.** Readable at 340 px. Sliders work with a finger. Nothing depends on hover.
9. **Motion on request.** An animation starts with a button, and the button stops it.
10. **Numbers through the helpers:** `L.fmt` or `L.sgn` for every number the script writes.
11. **Described.** Each chart has `role="img"` and an `aria-label` that says what it shows.

## Pitfalls

Each of these happened on an earlier page.

- **A chart in a hidden element has no width.** Redraw it when it becomes visible, or do not hide it.
- **A fixed-size picture inside a wide figure does not grow.** Check it at 1440 px.
- **Sticky parts cover content.** After a jump to a section, the site bar and the section row sit above the text. The theme reserves space with `scroll-padding-top`. If you add a sticky part, test a jump to every section.
- **Pictures find what `check` cannot:** text that touches, a row that covers a heading, a menu with a transparent background. A fault can exist in one position of a control only: at the end of a slider, the line of the selected value crossed a label. Look at every picture, also those of the end positions (`shots <slug> "id:value"`).
- **A label under a line.** The name of an axis in a corner of the chart lies under a curve that reaches this corner. `try` reports a chart label that a line or another label crosses, at 390 px, at the start and in each position it sets. Move the label to a corner that the curve does not reach, or widen the range of the axis. The name of a sloped line goes 10 px above the line and not beside it: the slope is flatter at 1,440 px, where `try` does not look, and a name that is free at 390 px then lies on its line. A label that must lie on lines gets a halo in the `<style>` of the page, and `try` then accepts it: `paint-order:stroke;stroke:var(--surface);stroke-width:4`. `try` ignores a line in the colour of the grid (`--rule`). It also reports two labels in one row with less than 3 px between them, for example column heads that are wider than their columns at 390 px, and a label that runs over the border of its figure. Put heads on two alternating rows, and anchor a label at the side that has room.

## A second language

An English page has `"languages": ["en"]`, no `data-i18n` attributes and no `#i18n-de`. For German text, on request only:

- Set `"languages": ["en", "de"]`. The site bar then shows the language switch, and the page starts in German in a browser set to German.
- English stays in the HTML. Every element with text gets `data-i18n="key"`. The German text per key goes into `<script type="application/json" id="i18n-de">{ ... }</script>`, directly before the page script. Values may contain HTML such as `<strong>` and `&middot;`.
- An `aria-label` gets `data-i18n-aria="key"`, with its German text in the same JSON.
- Put the key on the smallest element that contains only text. The switch replaces the whole content of the element, so a key on an element that contains an `<output>`, a control or a chart deletes that child.
- The same key on two elements is fine when the text is the same.
- Keys are short and follow the page: `s1h`, `s1p1` for section 1, `f1t`, `f1c` for figure 1.
- `check` requires identical key sets in HTML and JSON. It cannot see a stale translation, so change both languages in the same commit.
- Text written by the script needs both languages: `L.t({en: 'tones', de: 'Töne'})`. `L.lang()` returns `"en"` or `"de"`. `L.fmt` and `L.sgn` follow the language (1,234,567 or 1.234.567). This text is the easiest to forget: chart labels, slider results, buttons that change their label.
- German labels run about 30 % longer. Check buttons, pills, legends and number boxes in German at 390 px.
- A code block gets no key and is not translated.

## Review mode

URL settings for screenshots. They apply to one page view and are not stored. Combine them with `&`. `python3 tools/learn.py shots` uses them.

| Setting | Effect |
|---|---|
| `?theme=dark` or `?theme=light` | colour mode |
| `?lang=de` or `?lang=en` | language, on a page with German text |
| `?only=s03` | show only section 03. `?only=top` shows only the page header |
| `?review=1` | the page writes its content height into `data-review-height` on `<html>` |
| `?font=1.5` | text size: 0.875, 1, 1.125, 1.25, 1.375 or 1.5. Pictures for review ignore the size that the browser stored |
| `?set=year:1950,orbitals:4` | move controls before the picture: the id of a slider or a select with its value, or the id of a button group with the number of the button, counted from 0 |
| `?study=open` | the section "Test yourself" is open, and the page stores no answer. `?review` and `?only` include this |

## Comments

`assets/comments.js` and `assets/comments.css` let the reader write comments on an explainer and turn them into a prompt for an agent ("Comments from the reader" in `SKILL.md`). A page needs nothing for this. The build writes `data-repo`, `data-src` and `data-updated` on `<html>` and the footer button `[data-comments-on]`. `theme.js` loads the two files only after the reader presses the button, and in review mode it never loads them.

- A comment finds its text again by the text itself and the number of the occurrence in its section. A change of the text, or the other language, loses the mark but keeps the comment.
- Elements with the class `cm-ui` belong to the comments. The text search skips them. Do not use the prefix `cm-` in a page.
- A page script that rewrites text with `innerHTML` removes the marks in that part until the next `Learn.onChange` call.

## Cover

`cover.svg` is the picture on the home page card and in `share.png`. It is an illustration of the main idea, not a chart: no axes, no bars, no text. A real object of the topic drawn with care works best, for example the true path of ζ(½+it) for the Riemann page or the expanding universe for the dark energy page. Look at the three existing covers before you draw one.

- Root: `<svg viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" role="img" aria-label="...">`. The card of the newest page is not 16:9, and `slice` fills it without bands.
- First element: a background rect larger than the view, `<rect x="-60" y="-40" width="440" height="260">`, filled with a radial gradient of a theme colour at low opacity. It shows on the card tint and on white in `share.png`.
- Colours only from theme variables, also in gradients: `<stop style="stop-color:var(--c1);stop-opacity:.2"/>`. Then dark mode works without a second file.
- Depth: gradient strokes across `--c1`, `--c2` and `--c3`, and a glow from a wide, blurred copy of the main line (`<feGaussianBlur stdDeviation="3"/>`) under the sharp line.
- Every `id` starts with a prefix of two letters for the page, for example `rz` for Riemann. The home page inlines all covers into one document, and two equal ids take each other's gradients.
- A filled area under a curve closes outside the view, at x below −60 or above 380. A fill that closes inside the view has a straight edge that nothing in the picture explains.
- Compute a mathematical curve with a short script and paste the path. Keep the file under about 25 kB: round to one decimal and leave out points.
- Keep the main objects between x 40 and 280 and between y 25 and 155. A script that placed them around a centre outside the view put the main object below the view, and only the picture of the home page showed it.
- Check at card size at 390 px, in both modes, and in `share.png`. `shots <slug>` also writes the home page into `_shots/home/`, with the card of the newest page at the top.
