#!/usr/bin/env python3
"""Build tool for learn.ankerl.com. Python standard library only.

  python3 tools/learn.py check            examine all explainers, change nothing
  python3 tools/learn.py build            write the full site to _site/
  python3 tools/learn.py serve [port]     build, then serve _site/ on http://localhost:8000
  python3 tools/learn.py new DATE-SLUG    start a new explainer from the template,
                                          for example: new 2026-12-01-how-gps-works
  python3 tools/learn.py shots [SLUG]     write pictures of the pages into _shots/, to look at. With SLUG, the pictures of the other pages stay
                                          the result (needs Chrome). Without SLUG: all pages.
  python3 tools/learn.py shots SLUG SET [SET ...]
                                          add pictures with controls in other positions. SET is a list
                                          such as year:1950,orbitals:4 with the id of a slider and its
                                          value, or the id of a button group and the number of the button,
                                          counted from 0.
                                          The pictures of the first SET end with -set1, and so on
  python3 tools/learn.py texts SLUG       print the text of one explainer, its length and its dense paragraphs.
                                          For a page with German text: English and German, key by key
  python3 tools/learn.py terms SLUG       list each abbreviation and each Greek or mathematical symbol of one
                                          explainer with the sentence where it first occurs
  python3 tools/learn.py try SLUG         use every slider and button of one explainer once (needs Chrome)
                                          and answer every question once. Report script errors and a page wider than a phone
  python3 tools/learn.py links SLUG       request every link of one explainer to another site and print the answer
                                          (needs the network). For a DOI, also print the title that Crossref has for it

An explainer is a folder site/YYYY-MM-DD-slug/ with index.html and cover.svg.
The build puts the shared head, site bar, byline and footer into each page
(at the comment markers "learn:head", "learn:header", "learn:byline", "learn:footer")
and writes the home page, the privacy page, the review page, sitemap.xml and 404.html.
The review page holds the questions of all explainers (the blocks <div class="study">).

If Chrome or Chromium is installed, the build also writes a preview picture
(share.png) for each page. Social networks and chat programs show it for a link.
Without Chrome the build works, but writes no preview pictures.
"""
import contextlib
import datetime
import functools
import hashlib
import html
import http.server
import io
import json
import concurrent.futures
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = ROOT / "_site"
TPL = ROOT / "templates"
CFG = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))

SLUG_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*$")
MARKERS = ("head", "header", "byline", "footer")
LANGS = {"en": "English", "de": "Deutsch"}
MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
    "de": ["Jänner", "Februar", "März", "April", "Mai", "Juni", "Juli",
           "August", "September", "Oktober", "November", "Dezember"],
}
WORDS_PER_MINUTE = 200
# A page published on this day or later must have the section "Test yourself" (components.md, "Learning parts").
# An older page gets them when it is updated.
STUDY_SINCE = "2026-11-29"
QUESTION_RE = re.compile(r'<div class="ask"([^>]*)>(.*?)</div>|<details class="q"([^>]*)>(.*?)</details>', re.S)


def marker(name):
    return "<!-- learn:%s -->" % name


def fill(template, values):
    """Replace {{name}} in the template. An unknown name is an error."""
    def repl(m):
        key = m.group(1)
        if key not in values:
            raise KeyError("template value missing: " + key)
        return str(values[key])
    return re.sub(r"\{\{(\w+)\}\}", repl, template)


def tpl(name):
    return (TPL / name).read_text(encoding="utf-8")


def esc(text):
    return html.escape(text, quote=True)


def fmt_date(iso, lang):
    d = datetime.date.fromisoformat(iso)
    if lang == "de":
        return "%d. %s %d" % (d.day, MONTHS["de"][d.month - 1], d.year)
    return "%d %s %d" % (d.day, MONTHS["en"][d.month - 1], d.year)


def asset_version():
    h = hashlib.sha256()
    for p in sorted(list((SITE / "assets").glob("theme.*")) + [SITE / "assets" / "study.js"]):
        h.update(p.read_bytes())
    return h.hexdigest()[:10]


def strip_tags(fragment):
    fragment = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", fragment, flags=re.S | re.I)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return html.unescape(fragment)


class Explainer:
    def __init__(self, folder):
        self.folder = folder
        self.slug = folder.name
        self.errors = []
        self.source = ""
        self.meta = {}
        self.minutes = 1
        self.questions = []  # (id, HTML) of each question in <div class="study">, for the review page
        self.load()

    def err(self, text):
        self.errors.append("%s: %s" % (self.slug, text))

    def load(self):
        m = SLUG_RE.match(self.slug)
        if not m:
            self.err("folder name must be YYYY-MM-DD-slug with small letters, digits and hyphens")
        page = self.folder / "index.html"
        if not page.is_file():
            self.err("index.html is missing")
            return
        self.source = page.read_text(encoding="utf-8")
        src = self.source

        mm = re.search(r'<script type="application/json" id="explainer-meta">(.*?)</script>', src, re.S)
        if not mm:
            self.err('<script type="application/json" id="explainer-meta"> is missing')
            return
        try:
            self.meta = json.loads(mm.group(1))
        except ValueError as e:
            self.err("explainer-meta is not valid JSON: %s" % e)
            return
        meta = self.meta

        langs = meta.get("languages") or []
        if not langs or langs[0] != "en" or any(l not in LANGS for l in langs):
            self.err('"languages" must start with "en" and can contain only: %s' % ", ".join(LANGS))
            langs = ["en"]
        for field in ("title", "summary"):
            value = meta.get(field)
            if not isinstance(value, dict):
                self.err('"%s" must be an object with one text for each language' % field)
                continue
            for lang in langs:
                if not str(value.get(lang, "")).strip():
                    self.err('"%s" has no text for language "%s"' % (field, lang))
        for field in ("published", "updated"):
            try:
                datetime.date.fromisoformat(meta.get(field, ""))
            except (TypeError, ValueError):
                self.err('"%s" must be a date in the form YYYY-MM-DD' % field)
        if m and meta.get("published") and meta["published"] != m.group(1):
            self.err('the date in the folder name must be the "published" date (%s)' % meta["published"])
        if not str(meta.get("model", "")).strip():
            self.err('"model" must name the AI model that made the page')
        if not isinstance(meta.get("tags"), list) or not meta["tags"]:
            self.err('"tags" must be a list with one tag or more')

        for name in MARKERS:
            if src.count(marker(name)) != 1:
                self.err("the marker %s must be in the page exactly one time" % marker(name))
        if '<main class="explainer">' not in src:
            self.err('<main class="explainer"> is missing')
        # The build gives each section an id and builds the section navigation from the numbers.
        nums = re.findall(r'<section>\s*<span class="num">(\d+)</span>', src)
        if len(nums) != len(re.findall(r"<section\b", src)):
            self.err('each section must start with <section> and then <span class="num">01</span> (with its own number)')
        if len(set(nums)) != len(nums):
            self.err("two sections have the same number")
        if not re.search(r"<title>[^<]+</title>", src):
            self.err("<title> is missing")
        if not (self.folder / "cover.svg").is_file():
            self.err("cover.svg is missing")
        elif "TODO" in (self.folder / "cover.svg").read_text(encoding="utf-8"):
            self.err("cover.svg is still the picture of the template: draw the cover of this page and describe it in aria-label")
        if not re.search(r'class="sources"[^>]*>.*?<a\s[^>]*href="https?://', src, re.S):
            self.err('a list of sources is missing: <ul class="sources"> with one link or more')

        # The page must not load files from other servers (privacy, and the page must work offline).
        for pat, what in (
            (r'<script[^>]+src="(?:https?:)?//', "a script from a different server"),
            (r'<link[^>]+href="(?:https?:)?//', "a stylesheet or font from a different server"),
            (r'<(?:img|iframe|video|audio|source)[^>]+src="(?:https?:)?//', "media from a different server"),
            (r'url\(\s*["\']?(?:https?:)?//', "a CSS url() to a different server"),
            (r'@import', "a CSS @import"),
        ):
            if re.search(pat, src, re.I):
                self.err("the page loads %s. Put the file into the folder of the explainer." % what)
        # A picture file. Without width and height the text jumps when the picture arrives, and a reader who
        # cannot see the picture needs alt. The size limit keeps the page fast on a phone.
        for tag in re.findall(r"<img\b[^>]*>", src, re.I):
            m = re.search(r'\bsrc="([^"]*)"', tag)
            name = m.group(1) if m else ""
            if re.match(r"(?:https?:)?//|data:", name):
                continue
            file = self.folder / name
            if not name or not file.is_file():
                self.err('<img src="%s">: this file is not in the folder of the explainer' % name)
                continue
            if file.stat().st_size > 400 * 1024:
                self.err("%s has %d kB. A picture has 400 kB at most: make it smaller "
                         "(components.md, \"Photos\")" % (name, file.stat().st_size // 1024))
            if not re.search(r'\balt="[^"]{10,}"', tag):
                self.err('<img src="%s"> needs alt="..." that says what the picture shows' % name)
            if not (re.search(r'\bwidth="\d+"', tag) and re.search(r'\bheight="\d+"', tag)):
                self.err('<img src="%s"> needs width and height in pixels of the file, so that the text does not jump' % name)
        # A fixed-width font means code on this site. A page uses it through <pre class="code"> and the class "mono".
        for style in re.findall(r"<style>(.*?)</style>", src, re.S):
            if re.search(r"font-mono|monospace", style):
                self.err('the <style> of the page uses a fixed-width font. It is for code only: '
                         'use <pre class="code"> for a block and class="mono" for a code word, and the text font for all other text')
            # The buttons for the text size scale rem and em. A size in px stays as it is. Text in an SVG chart may
            # have one, because a chart is drawn for sizes in px. Such a rule has "fill".
            for rule in re.findall(r"[^{}]+\{[^{}]*\}", re.sub(r"/\*.*?\*/", "", style, flags=re.S)):
                if re.search(r"font(-size)?\s*:[^;}]*\d(px|pt)\b", rule) and "fill" not in rule:
                    self.err('the <style> of the page gives text a size in px: %s. Use rem or em, so that the buttons for '
                             'the text size change it. Only text in an SVG chart (a rule with "fill") has a size in px'
                             % " ".join(rule.split())[:70])
        # <sup> lifts its line, and a line can break between it and a unit. A formula in MathML does neither.
        if re.search(r"<su[pb]\b", src):
            self.err('the page uses <sup> or <sub>. Write a power or an index as a formula, for example '
                     '<math><msup><mn>10</mn><mn>6</mn></msup></math>, and keep it on one line with its unit: <span class="nw">')
        for bad in ("lorem ipsum", "TODO", "FIXME"):
            if bad.lower() in src.lower():
                self.err('placeholder text found: "%s"' % bad)

        self.check_links(src, nums)
        self.check_study(src)

        keys = set(re.findall(r'data-i18n="([^"]+)"', src)) | set(re.findall(r'data-i18n-aria="([^"]+)"', src))
        dm = re.search(r'<script type="application/json" id="i18n-de">(.*?)</script>', src, re.S)
        if "de" in langs:
            if not dm:
                self.err('language "de" is declared, but <script type="application/json" id="i18n-de"> is missing')
            else:
                try:
                    de = json.loads(dm.group(1))
                except ValueError as e:
                    self.err("i18n-de is not valid JSON: %s" % e)
                    de = None
                if de is not None:
                    missing = sorted(keys - set(de))
                    unused = sorted(set(de) - keys)
                    empty = sorted(k for k, v in de.items() if not str(v).strip())
                    if missing:
                        self.err("German text is missing for: %s" % ", ".join(missing))
                    if unused:
                        self.err("German text without an element in the page: %s" % ", ".join(unused))
                    if empty:
                        self.err("German text is empty for: %s" % ", ".join(empty))
        elif dm or keys:
            self.err('the page has data-i18n keys or i18n-de, but "de" is not in "languages"')

        body = re.search(r'<main class="explainer">(.*?)</main>', src, re.S)
        words = len(strip_tags(body.group(1)).split()) if body else 0
        self.minutes = max(1, math.ceil(words / WORDS_PER_MINUTE))

    def check_links(self, src, nums):
        """Term tips and links inside the page. theme.js shows the glossary entry of a term in a box, so every
        term must point to an entry. A link to a missing id does nothing, and nobody notices it on the page."""
        body = re.search(r'<main class="explainer">(.*?)</main>', src, re.S)
        if not body:
            return
        main = body.group(1)
        # The German text holds the same links, so it is checked too.
        dm = re.search(r'<script type="application/json" id="i18n-de">(.*?)</script>', src, re.S)
        text = main
        if dm:
            try:
                text += " ".join(str(v) for v in json.loads(dm.group(1)).values())
            except ValueError:
                pass  # the check of the German text reports it
        ids = re.findall(r'\bid="([^"]+)"', main)
        for i in sorted({i for i in ids if ids.count(i) > 1}):
            self.err('the id "%s" is used more than one time' % i)
        entries = set()
        for gl in re.findall(r'<dl class="gloss">(.*?)</dl>', main, re.S):
            for i in re.findall(r'<div id="([^"]+)"', gl):
                if not i.startswith("t-"):
                    self.err('the glossary entry id "%s" must start with "t-"' % i)
                entries.add(i)
        for tag in re.findall(r'<a\b[^>]*\bclass="term"[^>]*>', text):
            h = re.search(r'href="#([^"]*)"', tag)
            if not h or h.group(1) not in entries:
                self.err('the term link %s points to no glossary entry. Write <a class="term" href="#t-x"> '
                         'and give the entry <div id="t-x"> inside <dl class="gloss">' % tag)
        for tag in re.findall(r'<[a-z]+\b[^>]*\bdata-term="[^"]*"[^>]*>', text):
            if re.search(r'data-term="([^"]*)"', tag).group(1) not in entries:
                self.err("the formula term %s points to no glossary entry" % tag)
            if 'tabindex="0"' not in tag:
                self.err('the formula term %s needs tabindex="0", so that the keyboard reaches it' % tag)
        sections = {"s" + n for n in nums}
        for target in set(re.findall(r'href="#([^"]*)"', text)):
            if target not in ids and target not in sections and target not in LANGS:
                self.err('a link points to "#%s", but the page has no element with this id' % target)
        for folder in set(re.findall(r'href="\.\./([^"/#?]*)', text)):
            if not (SITE / folder / "index.html").is_file():
                self.err('a link points to "../%s/", but the site has no page with this folder name' % folder)
        for url in set(re.findall(r'href="(http://[^"]*)"', text)):
            self.err("the link %s uses http. Use https, or leave the link out if the site has no https" % url)

    def check_study(self, src):
        """The learning parts. assets/study.js reads them, and a fault in one of them shows only when a reader
        answers the question: a wrong number of the right answer would teach a false fact."""
        body = re.search(r'<main class="explainer">(.*?)</main>', src, re.S)
        if not body:
            return
        main = body.group(1)
        found = list(QUESTION_RE.finditer(main))
        if len(re.findall(r'class="(?:ask|q)"', main)) != len(found):
            self.err('write a question exactly as <div class="ask" id="a-x" data-right="N"> ... </div> or '
                     '<details class="q" id="q-x"> ... </details>, with no <div> inside')
        for m in found:
            ask = m.group(1) is not None
            attrs, inner = (m.group(1), m.group(2)) if ask else (m.group(3), m.group(4))
            i = re.search(r'\bid="([^"]*)"', attrs)
            name = i.group(1) if i else ""
            if not name.startswith("a-" if ask else "q-"):
                self.err('the question "%s" needs an id that starts with "%s". The browser stores the answer of the '
                         'reader under this id, so do not change it later' % (" ".join(strip_tags(inner).split())[:40], "a-" if ask else "q-"))
            if ask:
                n = len(re.findall(r"<li\b", inner))
                r = re.search(r'\bdata-right="(\d+)"', attrs)
                if not re.search(r"<p\b[^>]*>.*?</p>\s*<ol>.*?</ol>\s*<p class=\"why\"", inner, re.S) or not 2 <= n <= 5:
                    self.err('the question %s must hold a <p> with the question, an <ol> with 2 to 5 answers and '
                             '<p class="why"> with the explanation, in this order' % name)
                elif not r or not 1 <= int(r.group(1)) <= n:
                    self.err('the question %s needs data-right with the number of the right answer, from 1 to %d' % (name, n))
            elif not re.match(r"\s*<summary\b[^>]*>.*?</summary>\s*<", inner, re.S):
                self.err("the question %s must start with <summary> and then give the answer" % name)
        # Every question is in the block of the last section, "Test yourself". The page shows the block closed,
        # so that nothing asks the reader during the text (docs/decisions.md, "Learning").
        study = re.search(r'<div class="study">(.*?)</div>\s*</section>\s*$', main, re.S)
        if 'class="study"' in main and not study:
            self.err('<div class="study"> must be the last element of the last section, after <p class="page-note">, '
                     'and a page has one such block')
        block = study.group(1) if study else ""
        if QUESTION_RE.search(main.replace(block, " ") if block else main) or 'class="guess"' in main:
            self.err('a question is outside <div class="study">. A page asks the reader nothing before its last '
                     'section "Test yourself": no guess box, and no question in a figure or in the text')
        if QUESTION_RE.search(" ".join(re.findall(r"<figure\b.*?</figure>", block, re.S))):
            self.err('a question in <div class="study"> is inside a <figure>. Put it directly into the block')
        self.questions = [(re.search(r'\bid="([^"]*)"', m.group(1) or m.group(3) or "").group(1), m.group(0))
                          for m in QUESTION_RE.finditer(block) if re.search(r'\bid="', m.group(1) or m.group(3) or "")]
        if block and not re.search(r'<div class="debate">\s*<p\b[^>]*>.*?<q\b[^>]*>.+?</q>', block, re.S) and 'class="debate"' in block:
            self.err('<div class="debate"> must hold one <p> with the position in <q>')
        head = re.search(r"<header>(.*?)</header>", main, re.S)
        head = head.group(1) if head else ""
        if head.partition('<div class="short">')[2].count("<h3") > 3:
            self.err('more than three summary cards (<div class="short">): the theme has a number and a colour for three cards only')
        if str(self.meta.get("published", "")) < STUDY_SINCE:
            return
        if '<div class="short">' not in head:
            self.err('the summary cards (<div class="short">) are missing in <header>. "Explain it back" compares with them')
        if not re.search(r"<h2\b[^>]*>Test yourself</h2>\s*<div class=\"study\">", main):
            self.err('the section "Test yourself" is missing: <h2>Test yourself</h2> and then <div class="study">, as the last section of the page')
        kinds = [q.startswith("<details") for _, q in self.questions]
        if kinds.count(True) < 3 or kinds.count(False) < 1 or 'class="debate"' not in block:
            self.err('<div class="study"> needs 3 or more <details class="q">, 1 or more <div class="ask"> and one <div class="debate">')

    # ----- output -----
    def langs(self):
        return self.meta.get("languages") or ["en"]

    def text(self, field, lang):
        value = self.meta.get(field) or {}
        return value.get(lang) or value.get("en") or ""

    def render(self, version, others=(), share=False):
        meta = self.meta
        langs = self.langs()
        root = "../"
        url = "%s/%s/" % (CFG["url"], self.slug)
        head = fill(tpl("_head.html"), {
            "description": esc(self.text("summary", "en")), "title": esc(self.text("title", "en")),
            "site_name": esc(CFG["name"]), "og_type": "article", "url": url, "root": root, "v": version,
            "og_image": og_image_tags(url + "share.png") if share else "",
        })
        upd = meta["updated"] != meta["published"]
        byline = fill(tpl("_byline.html"), {
            "model": esc(meta["model"]), "publisher": esc(CFG["publisher"]), "minutes": self.minutes,
            "date_en": fmt_date(meta["published"], "en"), "date_de": fmt_date(meta["published"], "de"),
            "updated_en": ", updated %s" % fmt_date(meta["updated"], "en") if upd else "",
            "updated_de": ", aktualisiert am %s" % fmt_date(meta["updated"], "de") if upd else "",
        })
        src_url = "%s/tree/%s/site/%s" % (CFG["repo"], CFG["branch"], self.slug)
        issue_url = "%s/issues/new?title=%s" % (CFG["repo"], esc("Error in " + self.slug))
        nav = (
            '<a href="%s"><span class="l-en">All explainers</span><span class="l-de">Alle Erkl&auml;rst&uuml;cke</span></a>'
            '<a href="%s"><span class="l-en">Report an error</span><span class="l-de">Fehler melden</span></a>'
            '<a href="%s"><span class="l-en">Source of this page</span><span class="l-de">Quelltext dieser Seite</span></a>'
            '<a href="%sprivacy/"><span class="l-en">Privacy</span><span class="l-de">Datenschutz</span></a>'
            # theme.js loads assets/comments.js when the reader presses this button.
            '<button type="button" data-comments-on><span class="l-en">Comment on this page</span><span class="l-de">Diese Seite kommentieren</span></button>'
        ) % (root, issue_url, src_url, root)
        made_en = "An AI model (%s) made the text and graphics of this page. %s published it and is responsible for the content. AI models make mistakes." % (esc(meta["model"]), esc(CFG["publisher"]))
        made_de = "Ein KI-Modell (%s) hat Text und Grafiken dieser Seite erstellt. %s hat sie ver&ouml;ffentlicht und ist f&uuml;r den Inhalt verantwortlich. KI-Modelle machen Fehler." % (esc(meta["model"]), esc(CFG["publisher"]))
        out = self.source
        # Each numbered section gets an id, and its number becomes a link to the section.
        out = re.sub(r'<section>(\s*)<span class="num">(\d+)</span>', section_start, out)
        out = out.replace(marker("head"), head.rstrip("\n"))
        out = out.replace(marker("header"), site_header(root, langs, progress=True))
        out = out.replace(marker("byline"), byline.rstrip("\n"))
        out = out.replace(marker("footer"), read_next(others) + fill(tpl("_footer.html"), {
            "wide": "", "made_en": made_en, "made_de": made_de, "repo": CFG["repo"], "branch": CFG["branch"], "nav": nav,
        }).rstrip("\n"))
        attrs = 'lang="en" data-langs="%s"' % " ".join(langs)
        # The comment panel (assets/comments.js) writes these values into the prompt for the agent.
        attrs += ' data-repo="%s" data-src="site/%s/index.html" data-updated="%s"' % (CFG["repo"], self.slug, meta["updated"])
        for lang in langs[1:]:
            attrs += ' data-title-%s="%s"' % (lang, esc(self.text("title", lang)))
        out, n = re.subn(r"<html\b[^>]*>", "<html %s>" % attrs, out, count=1)
        if n != 1:
            raise SystemExit("%s: <html> tag not found" % self.slug)
        return out

    def card(self, root="", feature=False, heading="h2"):
        meta = self.meta
        cover = (self.folder / "cover.svg").read_text(encoding="utf-8")
        cover = re.sub(r"<\?xml.*?\?>", "", cover).strip()
        tags = "".join('<span>%s</span>' % two_lang(CFG["tags"].get(t, {"en": t, "de": t})) for t in meta["tags"])
        title = two_lang({l: esc(self.text("title", l)) for l in LANGS})
        summary = two_lang({l: esc(self.text("summary", l)) for l in LANGS})
        date = two_lang({l: fmt_date(meta["updated"], l) for l in LANGS})
        minutes = two_lang({"en": "%d min read" % self.minutes, "de": "%d Min. Lesezeit" % self.minutes})
        # A page in two languages says so in words. A page in English only says nothing.
        langs = ('<span>%s</span>' % two_lang({"en": "Also in German", "de": "Auch auf Englisch"})
                 if len(self.langs()) > 1 else "")
        return (
            '      <a class="card%s" href="%s%s/">\n'
            '        <span class="cover" aria-hidden="true">%s</span>\n'
            '        <span class="body">\n'
            '          <span class="tags">%s</span>\n'
            '          <%s>%s</%s>\n'
            '          <p>%s</p>\n'
            '          <span class="meta"><span>%s</span><span>%s</span>%s</span>\n'
            '        </span>\n'
            '      </a>'
        ) % (" feature" if feature else "", root, self.slug, cover, tags, heading, title, heading, summary, date, minutes, langs)


def section_start(m):
    num = m.group(2)
    return (
        '<section id="s%s">%s<a class="num" href="#s%s">%s<span class="hash" aria-hidden="true"> #</span>'
        '<span class="vh l-en"> Link to this section</span><span class="vh l-de"> Link zu diesem Abschnitt</span></a>'
    ) % (num, m.group(1), num, num)


def read_next(others):
    """Cards for up to three other explainers, at the end of a page."""
    others = list(others)[:3]
    if not others:
        return ""
    return (
        '<aside class="next">\n  <div class="in">\n'
        '    <h2><span class="l-en">Read next</span><span class="l-de">Weiterlesen</span></h2>\n'
        '    <div class="cards">\n%s\n    </div>\n  </div>\n</aside>\n'
    ) % "\n".join(o.card(root="../", heading="h3") for o in others)


def review_data(items):
    """The questions of all pages as JSON, for the review page. A question stands alone there, so a term loses
    its tip, and a link into its page gets the address of the page. The review page shows the English text."""
    out = []
    for it in sorted(items, key=lambda it: it.slug):
        for qid, frag in it.questions:
            frag = re.sub(r'<a\b[^>]*\bclass="term"[^>]*>(.*?)</a>', r"\1", frag, flags=re.S)
            frag = re.sub(r'\s(?:data-term|data-i18n|tabindex)="[^"]*"', "", frag)
            frag = frag.replace('href="#', 'href="../%s/#' % it.slug)
            out.append({"slug": it.slug, "title": it.text("title", "en"), "id": qid, "html": " ".join(frag.split())})
    # "</" would end the <script> element that holds the data.
    return json.dumps(out, ensure_ascii=False).replace("</", "<\\/")


def og_image_tags(url):
    return (
        '<meta property="og:image" content="%s">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta name="twitter:card" content="summary_large_image">'
    ) % url


def find_chrome():
    names = [os.environ.get("CHROME"), "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    for name in names:
        if name and (shutil.which(name) or os.path.isfile(name)):
            return shutil.which(name) or name
    return None


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def share_card(title, tags, cover):
    """HTML of one preview picture. Chrome makes a PNG of 1200 x 630 pixels from it."""
    size = "t1" if len(title) <= 34 else "t2" if len(title) <= 60 else "t3"
    return fill(tpl("share.html"), {"title": esc(title), "size": size, "tags": tags, "cover": cover,
                                     "plain": "" if cover else "plain"})


def write_share_images(chrome, cards):
    """cards: list of (target png path, html text). Returns a list of error texts."""
    errors = []
    work = OUT / "_share"
    work.mkdir()
    with tempfile.TemporaryDirectory() as profile:
        for i, (target, text) in enumerate(cards):
            page = work / ("%d.html" % i)
            page.write_text(text, encoding="utf-8")
            cmd = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                   "--force-device-scale-factor=1", "--window-size=1200,630", "--virtual-time-budget=3000",
                   "--user-data-dir=" + profile, "--screenshot=" + str(target), page.as_uri()]
            try:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90, check=False)
            except (OSError, subprocess.TimeoutExpired) as e:
                errors.append("preview picture: Chrome did not run: %s" % e)
                break
            size = png_size(target) if target.is_file() else None
            if size != (1200, 630):
                errors.append("preview picture %s: expected 1200 x 630 pixels, got %s" % (target.relative_to(OUT), size))
    shutil.rmtree(work)
    return errors


def two_lang(value):
    en = value.get("en", "")
    de = value.get("de", en)
    if en == de:
        return en
    return '<span class="l-en">%s</span><span class="l-de">%s</span>' % (en, de)


def site_header(root, langs, progress=False, wide=False):
    buttons = "".join(
        '<button type="button" data-set-lang="%s" aria-pressed="false" lang="%s" title="%s">%s</button>'
        % (l, l, LANGS[l], l.upper()) for l in langs)
    return fill(tpl("_header.html"), {
        "root": root, "lang_buttons": buttons, "wide": " wide" if wide else "",
        "progress": '<div class="progress" aria-hidden="true"><i></i></div>' if progress else "",
    }).rstrip("\n")


def site_page(template_name, version, values, url, title, root="", title_de=None, wide=True, share=False):
    """Home page, 404 and privacy page: both languages."""
    page = fill(tpl(template_name), values)
    page = re.sub(r'<section>(\s*)<span class="num">(\d+)</span>', section_start, page)
    head = fill(tpl("_head.html"), {
        "description": esc(CFG["description"]["en"]), "title": esc(title), "site_name": esc(CFG["name"]),
        "og_type": "website", "url": url, "root": root, "v": version,
        "og_image": og_image_tags(CFG["url"] + "/share.png") if share else "",
    })
    nav = (
        '<a href="%s"><span class="l-en">All explainers</span><span class="l-de">Alle Erkl&auml;rst&uuml;cke</span></a>'
        '<a href="%s"><span class="l-en">Source on GitHub</span><span class="l-de">Quelltext auf GitHub</span></a>'
        '<a href="%sprivacy/"><span class="l-en">Privacy</span><span class="l-de">Datenschutz</span></a>'
    ) % (root or "./", CFG["repo"], root)
    made_en = "AI models made the text and graphics of this site. %s publishes it and is responsible for the content." % esc(CFG["publisher"])
    made_de = "KI-Modelle haben Text und Grafiken dieser Website erstellt. %s ver&ouml;ffentlicht sie und ist f&uuml;r den Inhalt verantwortlich." % esc(CFG["publisher"])
    page = page.replace(marker("head"), head.rstrip("\n"))
    page = page.replace(marker("header"), site_header(root, list(LANGS), wide=wide))
    page = page.replace(marker("footer"), fill(tpl("_footer.html"), {
        "wide": " wide" if wide else "", "made_en": made_en, "made_de": made_de, "repo": CFG["repo"], "branch": CFG["branch"], "nav": nav,
    }).rstrip("\n"))
    attrs = 'lang="en" data-langs="%s" data-title-de="%s"' % (" ".join(LANGS), esc(title_de or title))
    return re.sub(r"<html\b[^>]*>", "<html %s>" % attrs, page, count=1)


def load_all():
    items = []
    for folder in sorted(SITE.iterdir()):
        if folder.is_dir() and folder.name != "assets":
            items.append(Explainer(folder))
    # The home page inlines every cover into one document, so an id in two covers takes the wrong gradient.
    owner = {}
    for it in items:
        cover = it.folder / "cover.svg"
        if cover.is_file():
            for i in set(re.findall(r'\bid="([^"]+)"', cover.read_text(encoding="utf-8"))):
                if i in owner:
                    it.err('cover.svg uses the id "%s", and the cover of %s uses it too. Start each id with a prefix for the page.' % (i, owner[i]))
                owner.setdefault(i, it.slug)
    return items


def report(items):
    errors = [e for it in items for e in it.errors]
    for e in errors:
        print("ERROR  " + e, file=sys.stderr)
    return errors


def cmd_check():
    items = load_all()
    if report(items):
        return 1
    print("OK: %d explainer(s), no errors." % len(items))
    return 0


def cmd_build():
    items = load_all()
    if report(items):
        print("Build stopped. Correct the errors first.", file=sys.stderr)
        return 1
    version = asset_version()
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SITE, OUT)
    items.sort(key=lambda it: (it.meta["updated"], it.slug), reverse=True)
    chrome = find_chrome()
    share = bool(chrome)
    if not share:
        if os.environ.get("CI"):
            print("ERROR  Chrome is necessary for the preview pictures, but the build did not find it.", file=sys.stderr)
            return 1
        print("Note: Chrome not found. The build writes no preview pictures (share.png).")
    for it in items:
        others = [o for o in items if o is not it]
        (OUT / it.slug / "index.html").write_text(it.render(version, others, share), encoding="utf-8")
    n = len(items)
    count = two_lang({"en": "%d explainer%s" % (n, "" if n == 1 else "s"),
                      "de": "%d Erkl&auml;rst&uuml;ck%s" % (n, "" if n == 1 else "e")})
    feature = items[0].card(feature=True) if items else ""
    cards = '    <div class="cards">\n%s\n    </div>' % "\n".join(it.card() for it in items[1:]) if n > 1 else ""
    home = site_page("home.html", version, {"feature": feature, "cards": cards, "count": count},
                     CFG["url"] + "/", CFG["name"], share=share)
    (OUT / "index.html").write_text(home, encoding="utf-8")
    # 404 page: GitHub Pages serves it for all unknown paths, so its links must start at the root.
    (OUT / "404.html").write_text(site_page("404.html", version, {}, CFG["url"] + "/404.html", "Page not found", root="/"), encoding="utf-8")
    (OUT / "privacy").mkdir()
    privacy = site_page("privacy.html", version, {"publisher": esc(CFG["publisher"]), "email": esc(CFG["contact_email"])},
                        CFG["url"] + "/privacy/", "Privacy", root="../", title_de="Datenschutz", wide=False)
    (OUT / "privacy" / "index.html").write_text(privacy, encoding="utf-8")
    (OUT / "review").mkdir()
    review = site_page("review.html", version, {"data": review_data(items)}, CFG["url"] + "/review/", "Review",
                       root="../", title_de="Wiederholen", wide=False)
    (OUT / "review" / "index.html").write_text(review, encoding="utf-8")
    urls = [(CFG["url"] + "/", max([it.meta["updated"] for it in items] or [datetime.date.today().isoformat()]))]
    urls += [("%s/%s/" % (CFG["url"], it.slug), it.meta["updated"]) for it in items]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "".join("  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % u for u in urls) + "</urlset>\n"
    (OUT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % CFG["url"], encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if share:
        def tag_spans(tags):
            return "".join("<span>%s</span>" % esc(CFG["tags"].get(t, {"en": t})["en"]) for t in tags)
        cards = [(OUT / "share.png", share_card(CFG["description"]["en"].split(". ")[0] + ".", "", ""))]
        for it in items:
            cover = re.sub(r"<\?xml.*?\?>", "", (it.folder / "cover.svg").read_text(encoding="utf-8")).strip()
            cards.append((OUT / it.slug / "share.png", share_card(it.text("title", "en"), tag_spans(it.meta["tags"]), cover)))
        errors = write_share_images(chrome, cards)
        for e in errors:
            print("ERROR  " + e, file=sys.stderr)
        if errors:
            return 1
    print("Built %d explainer(s) into %s" % (n, OUT.relative_to(ROOT)))
    return 0


def cmd_serve(port):
    if cmd_build():
        return 1
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as srv:
        print("Open http://localhost:%d/  (Ctrl+C stops the server. Run again after a change.)" % port)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


SHOTS = ROOT / "_shots"


def report_changed_pictures(before, targets):
    """before: {name: (size, hash)} of the pictures of the last run. Print which of the new pictures differ.
    For a change of the theme: run "shots" on main, then on the branch. A picture with another size has a part that
    moved. A picture with the same size and other content has a part that looks different."""
    both = [t for t in targets if str(t.relative_to(SHOTS)) in before]
    if not both:
        return
    resized, repainted = [], []
    for t in both:
        size, digest = before[str(t.relative_to(SHOTS))]
        if png_size(t) != size:
            resized.append("%s: %s, was %s" % (t.relative_to(SHOTS), "x".join(map(str, png_size(t))), "x".join(map(str, size))))
        elif hashlib.sha256(t.read_bytes()).hexdigest() != digest:
            repainted.append(str(t.relative_to(SHOTS)))
    print("Compared with the last run: %d of %d picture(s) have another size, %d more have other content, %d are the same."
          % (len(resized), len(both), len(repainted), len(both) - len(resized) - len(repainted)))
    for line in resized:
        print("  other size     " + line)
    for name in repainted[:40]:
        print("  other content  " + name)
    if len(repainted) > 40:
        print("  ... and %d more with other content" % (len(repainted) - 40))
VARIANTS = ((390, "light", "en"), (390, "dark", "de"), (1440, "light", "en"))


def chrome_run(chrome, args, url, profile):
    cmd = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
           "--force-device-scale-factor=1", "--virtual-time-budget=4000", "--user-data-dir=" + profile] + args + [url]
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=120, check=False)


MEASURE = """<!DOCTYPE html><html><body style="margin:0">
<iframe id="f" width="%d" height="200" style="border:0" src="%s"></iframe>
<script>
var n = 0, timer = setInterval(function () {
  try {
    var h = document.getElementById('f').contentDocument.documentElement.getAttribute('data-review-height');
    if (h) document.documentElement.setAttribute('data-review-height', h);
  } catch (e) {}
  if (++n > 35) clearInterval(timer);
}, 100);
</script></body></html>"""


def take_shot(chrome, job):
    """job: (page file, query, width, target png). First measure the height of the content, then make the picture.

    The measurement loads the page in a frame of the exact width. Without the frame, Chrome lays out a window
    narrower than 500 px at 500 px for --dump-dom, but at the real width for the picture. The height was then
    too small, and the picture of a long section at 390 px lost its lower end."""
    page, query, width, target = job
    url = page.as_uri() + "?review=1&" + query
    with tempfile.TemporaryDirectory() as profile, tempfile.TemporaryDirectory() as work:
        wrap = Path(work) / "measure.html"
        wrap.write_text(MEASURE % (width, html.escape(url)), encoding="utf-8")
        dom = chrome_run(chrome, ["--allow-file-access-from-files", "--window-size=%d,400" % max(width, 800), "--dump-dom"],
                         wrap.as_uri(), profile).stdout.decode("utf-8", "replace")
        m = re.search(r'data-review-height="(\d+)"', dom)
        height = min(max(int(m.group(1)) if m else 1600, 300), 9000)
        chrome_run(chrome, ["--window-size=%d,%d" % (width, height), "--screenshot=" + str(target)], url, profile)
    return target if target.is_file() else None


def button_count(text, ident):
    """The number of buttons in the button group (<div class="seg">) with this id. None for every other element:
    a slider, a single button, or a question, whose buttons assets/study.js builds in the browser.
    theme.js presses nothing for a number outside the range, and the picture then shows the page at rest."""
    m = re.search(r'<div\b[^>]*\bid="%s"[^>]*>' % re.escape(ident), text)
    if not m or not re.search(r'class="[^"]*\bseg\b', m.group(0)):
        return None
    end = text.find("</div>", m.end())
    return text[m.end():end if end >= 0 else len(text)].count("<button")


def cmd_shots(slug, settings=()):
    """settings: one or more of "id:value,id:value". Then the pictures show these controls in the given positions,
    only for the sections that contain one of them, and the pictures at rest stay in the folder. The pictures of the
    first position end with -set1, those of the second with -set2. A run at rest also takes the home page, because
    the card of a page shows its cover, and no picture of the page itself does."""
    chrome = find_chrome()
    if not chrome:
        print("Chrome or Chromium is necessary for pictures, but it was not found. Set the variable CHROME to its path.", file=sys.stderr)
        return 1
    if cmd_build():
        return 1
    items = [it for it in load_all() if slug in (None, it.slug)]
    if slug and not items:
        print("No explainer with the name %s." % slug, file=sys.stderr)
        return 1
    # Remember the pictures of the last run, to say afterwards which ones are different now.
    # With a slug, only the folder of this page is replaced, so the pictures of a second page stay for review.
    before = {}
    if not settings:
        for folder in ([SHOTS / it.slug for it in items] + [SHOTS / "home"] if slug else [SHOTS]):
            if not folder.exists():
                continue
            for old in folder.rglob("*.png"):
                before[str(old.relative_to(SHOTS))] = (png_size(old), hashlib.sha256(old.read_bytes()).hexdigest())
            shutil.rmtree(folder)
    jobs = []
    for it in items:
        folder = SHOTS / it.slug
        folder.mkdir(parents=True, exist_ok=True)
        built = OUT / it.slug / "index.html"
        text = built.read_text(encoding="utf-8")
        groups = [(["top"] + re.findall(r'<section id="(s\d+)">', text), "", "")]
        if settings:
            groups = []
            bodies = re.split(r'<section id="(s\d+)">', text)
            for n, setting in enumerate(settings, 1):
                ids = [kv.split(":")[0] for kv in setting.split(",")]
                missing = [i for i in ids if 'id="%s"' % i not in text]
                if missing:
                    print("No element with the id %s in %s." % (", ".join(missing), it.slug), file=sys.stderr)
                    return 1
                for kv in setting.split(","):
                    ident, _, value = kv.partition(":")
                    count = button_count(text, ident)
                    if count is not None and not (value.isdigit() and int(value) < count):
                        print("The button group %s in %s has %d buttons, with the numbers 0 to %d. There is no button %s."
                              % (ident, it.slug, count, count - 1, value or "without a number"), file=sys.stderr)
                        return 1
                # Only the sections that contain one of the controls.
                parts = [bodies[k] for k in range(1, len(bodies), 2) if any('id="%s"' % i in bodies[k + 1] for i in ids)]
                groups.append((parts, "&set=" + urllib.parse.quote(setting, safe=":,"), "-set%d" % n))
        for width, theme, lang in VARIANTS:
            lang = lang if lang in it.langs() else "en"
            for parts, extra, mark in groups:
                for part in parts:
                    jobs.append((built, "only=%s&theme=%s&lang=%s%s" % (part, theme, lang, extra), width,
                                 folder / ("%d-%s-%s-%s%s.png" % (width, theme, lang, part, mark))))
    if not settings:
        (SHOTS / "home").mkdir(parents=True, exist_ok=True)
        for width, theme, lang in VARIANTS:
            jobs.append((OUT / "index.html", "theme=%s&lang=%s" % (theme, lang), width,
                         SHOTS / "home" / ("%d-%s-%s.png" % (width, theme, lang))))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        done = list(pool.map(lambda job: take_shot(chrome, job), jobs))
    failed = [str(job[3].relative_to(ROOT)) for job, ok in zip(jobs, done) if not ok]
    for f in failed:
        print("ERROR  no picture: " + f, file=sys.stderr)
    print("Wrote %d picture(s) into %s/. One file for each section: width, colour mode, language, section.%s"
          % (len(jobs) - len(failed), SHOTS.relative_to(ROOT), "" if settings else " The folder home/ holds the home page with the cover of each page."))
    report_changed_pictures(before, [job[3] for job, ok in zip(jobs, done) if ok])
    for n, setting in enumerate(settings, 1):
        print("The pictures that end with -set%d show the controls at: %s" % (n, setting))
    if not settings:
        print('These pictures show the page at rest. For other positions of the controls, for example both ends of a slider: '
              'shots SLUG "id:value,id:value" "id:value,id:value".')
    return 1 if failed else 0


TRY = """<!DOCTYPE html><html><body style="margin:0">
<iframe id="f" width="390" height="800" style="border:0" src="%s"></iframe><pre id="out"></pre>
<script>
/* Runs inside a wrapper page. Uses each control of the page in the frame and writes one line for each action. */
setTimeout(function () {
  var f = document.getElementById('f'), w = f.contentWindow, d = f.contentDocument, log = [];
  function state(e) {
    var fig = e.closest('figure');
    if (!fig) return '(not in a figure)';
    var text = [].map.call(fig.querySelectorAll('output, .stats b'), function (x) { return x.textContent.trim(); }).join(' | ');
    return text + ' [' + fig.querySelectorAll('svg *').length + ' chart parts]';
  }
  function name(e) { return (e.id ? '#' + e.id : '') + ' "' + e.textContent.trim().slice(0, 40) + '"'; }
  try {
    /* Before any control moves: a number in the page source that the script replaces at once is stale. */
    if (/[?&]lang=en/.test(f.src)) {
      var x = new XMLHttpRequest(), sel = 'main figure output, main figure .stats b';
      x.open('GET', f.src.split('?')[0], false); x.send();
      var old = new DOMParser().parseFromString(x.responseText, 'text/html').querySelectorAll(sel), now = d.querySelectorAll(sel);
      if (old.length === now.length) [].forEach.call(old, function (e, i) {
        var a = e.textContent.replace(/\\s+/g, ' ').trim(), b = now[i].textContent.replace(/\\s+/g, ' ').trim();
        if (a !== b) log.push('WARNING the page source says "' + a + '" where the script writes "' + b + '" at the start' + (e.id ? ' (#' + e.id + ')' : '') + ': write the value of the script into the source');
      });
    }
    /* A line can break between a formula and the sign after it or the bracket before it. */
    [].forEach.call(d.querySelectorAll('main math:not([display="block"])'), function (m) {
      if (m.closest('.nw, .formula, figure svg')) return;
      var r = m.getBoundingClientRect(), p = m.parentNode, inTerm = p.matches && p.matches('a.term');
      if (!r.width) return;
      function apart(node, at) {
        var g = d.createRange(); g.setStart(node, at); g.setEnd(node, at + 1);
        var c = g.getBoundingClientRect();
        return c.width && (c.top >= r.bottom - 2 || c.bottom <= r.top + 2);
      }
      var after = (inTerm && p.lastChild === m ? p : m).nextSibling, before = (inTerm && p.firstChild === m ? p : m).previousSibling;
      if (after && after.nodeType === 3 && /^[.,;:)!?]/.test(after.data) && apart(after, 0))
        log.push('WARNING a line breaks between the formula "' + m.textContent.trim().slice(0, 20) + '" and the "' + after.data[0] + '" after it: put both into <span class="nw">');
      if (before && before.nodeType === 3 && /\\($/.test(before.data) && apart(before, before.data.length - 1))
        log.push('WARNING a line breaks between a bracket and the formula "' + m.textContent.trim().slice(0, 20) + '" after it: put both into <span class="nw">');
    });
    /* A label of a chart that lies under a line of the chart, or under another label. The pictures show this only
       to a careful eye, and only in the position of the controls that the picture has. */
    var seen = {};
    function labels(fig, when) {
      if (!fig) return;
      [].forEach.call(fig.querySelectorAll('svg'), function (svg) {
        var probe = d.createElementNS('http://www.w3.org/2000/svg', 'line');
        probe.setAttribute('style', 'stroke:var(--rule)'); svg.appendChild(probe);
        var grid = w.getComputedStyle(probe).stroke; svg.removeChild(probe);
        var texts = [];
        [].forEach.call(svg.querySelectorAll('text'), function (t) {
          var cs = w.getComputedStyle(t), r = t.getBoundingClientRect(), s = t.textContent.trim();
          if (s && r.width && cs.visibility !== 'hidden' && +cs.opacity > 0.05)
            texts.push({t: t, s: s.slice(0, 30), halo: /stroke/.test(cs.paintOrder), hw: /stroke/.test(cs.paintOrder) ? (parseFloat(cs.strokeWidth) || 0) / 2 * ((t.getScreenCTM() || {a: 1}).a) : 0,
              l: r.left + 1, r: r.right - 1, u: r.top + 3, b: r.bottom - 3});
        });
        /* filled shapes: a line that runs under one of them is not visible there */
        var covers = [];
        [].forEach.call(svg.querySelectorAll('circle, rect, ellipse, polygon, path'), function (c) {
          var cs = w.getComputedStyle(c);
          if (cs.fill !== 'none' && +cs.opacity > 0.9 && +cs.fillOpacity > 0.9) covers.push({e: c, r: c.getBoundingClientRect()});
        });
        function hidden(line, label, x, y) {
          return covers.some(function (c) {
            return x > c.r.left && x < c.r.right && y > c.r.top && y < c.r.bottom &&
              (line.compareDocumentPosition(c.e) & 4) && (c.e.compareDocumentPosition(label) & 4);
          });
        }
        function warn(key, msg) {
          if (seen[svg.id + key]) return;
          seen[svg.id + key] = 1;
          log.push('WARNING in the chart #' + svg.id + ' ' + msg + ' (' + when + '): move one of them');
        }
        texts.forEach(function (a, i) {
          texts.slice(i + 1).forEach(function (b) {
            if (a.l < b.r - 1 && b.l < a.r - 1 && a.u < b.b - 1 && b.u < a.b - 1) warn(a.s + '|' + b.s, 'the labels "' + a.s + '" and "' + b.s + '" overlap');
            /* two labels in one row with less than 3 px between them read as one word */
            else if (a.u < b.b - 1 && b.u < a.b - 1 && a.l < b.r + 5 && b.l < a.r + 5) warn(a.s + '|' + b.s, 'the labels "' + a.s + '" and "' + b.s + '" touch');
            /* b is drawn after a, so the halo of b (half of its stroke width) lies on the letters of a in the row above or below */
            else if (b.hw && a.l < b.r - 1 && b.l < a.r - 1 && a.u < b.b + b.hw + 1 && b.u - b.hw - 1 < a.b) warn(a.s + '|' + b.s, 'the halo of the label "' + b.s + '" covers a part of the label "' + a.s + '"');
          });
        });
        /* a label that runs over the border of the figure lies on the page margin, and a phone cuts it off */
        var box = fig.getBoundingClientRect();
        texts.forEach(function (a) {
          if (a.l < box.left || a.r > box.right) warn(a.s + '|out', 'the label "' + a.s + '" crosses the edge of the figure');
        });
        /* A label with a halo (paint-order: stroke) is made to lie on a line, and a line in the colour of the grid may cross a label. */
        var open = texts.filter(function (a) { return !a.halo; });
        [].forEach.call(open.length ? svg.querySelectorAll('path, line, polyline') : [], function (e) {
          var cs = w.getComputedStyle(e);
          if (e.closest('.ax') || (cs.fill !== 'none' && e.tagName !== 'line') || cs.stroke === 'none' || cs.stroke === grid || +cs.opacity < 0.05) return;
          var m = e.getScreenCTM(), n = e.getTotalLength();
          if (!m || !n) return;
          for (var s = 0, step = Math.max(2, n / 1500); s <= n; s += step) {
            var p = e.getPointAtLength(s), x = p.x * m.a + p.y * m.c + m.e, y = p.x * m.b + p.y * m.d + m.f;
            open.forEach(function (a) {
              if (x > a.l && x < a.r && y > a.u && y < a.b && !hidden(e, a.t, x, y)) warn(a.s + '|line', 'a line (class "' + (e.getAttribute('class') || 'none') + '") crosses the label "' + a.s + '"');
            });
          }
        });
      });
    }
    [].forEach.call(d.querySelectorAll('main figure'), function (g) { labels(g, 'at the start'); });
    [].forEach.call(d.querySelectorAll('main input[type=range]'), function (e) {
      [e.min, e.max, e.getAttribute('value')].forEach(function (v) {
        e.value = v;
        e.dispatchEvent(new w.Event('input', {bubbles: true}));
        e.dispatchEvent(new w.Event('change', {bubbles: true}));
        log.push('slider #' + e.id + ' = ' + e.value + ': ' + state(e));
        labels(e.closest('figure'), 'slider #' + e.id + ' = ' + e.value);
      });
    });
    [].forEach.call(d.querySelectorAll('main select'), function (e) {
      [].forEach.call(e.options, function (o) {
        e.value = o.value;
        e.dispatchEvent(new w.Event('change', {bubbles: true}));
        log.push('select #' + e.id + ' = ' + o.value + ': ' + state(e));
        labels(e.closest('figure'), 'select #' + e.id + ' = ' + o.value);
      });
    });
    /* The learning parts (assets/study.js): answer each question once. A question whose right answer is not marked
       afterwards has a wrong data-right, or the script did not build it. */
    [].forEach.call(d.querySelectorAll('main .ask'), function (a) {
      var opts = a.querySelectorAll('.ask-opt'), level = a.querySelector('.ask-level'), why = a.querySelector('.why');
      if (!opts.length || !level) { log.push('ERROR the question #' + a.id + ' has no buttons: the script did not build it'); return; }
      opts[0].click(); level.click();
      var right = a.querySelectorAll('.ask-opt.is-right');
      if (right.length !== 1 || !why || why.hidden) log.push('ERROR the question #' + a.id + ' does not show its answer after a click');
      else log.push('question #' + a.id + ': answered, "' + right[0].textContent.trim().slice(0, 40) + '" is marked as right');
      labels(a.closest('figure'), 'after the question #' + a.id);
    });
    /* Each question gets a different one of the answers "Yes", "Partly", "No". Each answer must give its own date:
       two answers with the same date look to the reader as if the answer had no effect. */
    var dates = {};
    [].forEach.call(d.querySelectorAll('main details.q'), function (q, i) {
      q.open = true;
      var bs = q.querySelectorAll('.q-rate button');
      if (!bs.length) { log.push('ERROR the question #' + q.id + ' has no buttons under its answer'); return; }
      var said = bs[i %% bs.length].textContent.trim();
      bs[i %% bs.length].click();
      dates[said] = q.querySelector('.q-rate').textContent.trim();
      log.push('question #' + q.id + ': answered "' + said + '": ' + dates[said]);
    });
    var said = Object.keys(dates);
    said.forEach(function (a, i) {
      said.slice(i + 1).forEach(function (b) {
        if (dates[a] === dates[b]) log.push('ERROR the answers "' + a + '" and "' + b + '" give the same result: ' + dates[a]);
      });
    });
    [].forEach.call(d.querySelectorAll('main .study > .st-box button, main .debate button'), function (e) { e.click(); });
    [].forEach.call(d.querySelectorAll('main figure button, main input[type=checkbox], main details > summary'), function (e) {
      if (e.closest('.ask, details.q')) return;
      e.click();
      log.push((e.tagName === 'SUMMARY' ? 'list' : e.tagName === 'INPUT' ? 'checkbox' : 'button') + name(e) + ': ' + state(e));
      labels(e.closest('figure'), 'after ' + name(e));
    });
    var terms = d.querySelectorAll('main a.term, main [data-term]'), tipBad = 0;
    function tap(e) { e.dispatchEvent(new w.MouseEvent('click', {bubbles: true, cancelable: true})); }
    [].forEach.call(terms, function (e) {
      tap(e);
      var b = d.getElementById('tip-pop');
      if (!b || b.hidden || !b.textContent.trim()) { tipBad++; log.push('ERROR the term tip does not open: ' + name(e)); }
      else { var r = b.getBoundingClientRect(); if (r.left < 0 || r.right > d.documentElement.clientWidth) { tipBad++; log.push('ERROR the term tip is wider than the window: ' + name(e)); } }
      tap(e);
      if (b && !b.hidden) { tipBad++; log.push('ERROR a second tap does not close the term tip: ' + name(e)); }
    });
    if (terms.length) log.push('term tips: ' + terms.length + ' used, ' + (terms.length - tipBad) + ' opened and closed');
    var bad = [].filter.call(d.querySelectorAll('main figure'), function (g) { return /NaN|undefined|Infinity/.test(g.textContent); });
    bad.forEach(function (g) { log.push('ERROR a figure shows NaN, undefined or Infinity: ' + g.textContent.trim().slice(0, 60)); });
    [].forEach.call(d.querySelectorAll('main .formula'), function (e) {
      if (e.scrollWidth > e.clientWidth + 1) log.push('WARNING a formula is ' + e.scrollWidth + ' px wide in a block of ' + e.clientWidth + ' px, so the reader must scroll it: ' + e.textContent.trim().slice(0, 40));
    });
    /* A code line or a table column beyond the right edge is hidden until the reader scrolls sideways. */
    [].forEach.call(d.querySelectorAll('main pre.code, main .scroll-x'), function (e) {
      if (e.scrollWidth <= e.clientWidth + 1) return;
      var code = e.tagName === 'PRE', longest = '';
      if (code) e.textContent.split('\\n').forEach(function (l) { if (l.length > longest.length) longest = l; });
      log.push('WARNING a ' + (code ? 'code block' : 'table') + ' is ' + e.scrollWidth + ' px wide in a block of ' + e.clientWidth + ' px, so its right part is hidden until the reader scrolls: '
        + (code ? 'longest line of ' + longest.length + ' characters, "' + longest.trim().slice(0, 40) + '"' : e.textContent.trim().replace(/\\s+/g, ' ').slice(0, 50)));
    });
    var wide = d.documentElement.scrollWidth, win = d.documentElement.clientWidth;
    log.push((wide > win ? 'ERROR the page is wider than the window: ' : 'width: ') + wide + ' px of content in ' + win + ' px');
  } catch (e) { log.push('ERROR while using the controls: ' + e.message); }
  document.getElementById('out').textContent = log.join('\\n');
}, 1500);
</script></body></html>"""


def cmd_try(slug):
    """Use every control of one built page once, in a frame of 390 px, and print what the page then shows.
    The pictures from "shots" show the page at rest. This command finds what they cannot show, or show only to a
    careful eye: a script error, a control without effect, a result that is not a number, a formula, a code block
    or a table that is too wide,
    a question that does not show its answer,
    a number in the page source that differs from what the script writes, a line that breaks next to a formula,
    and a chart label under a line, under another label or under its halo, next to another label without a gap, or over the
    border of its figure, at the start and in each position of a control."""
    chrome = find_chrome()
    if not chrome:
        print("Chrome or Chromium is necessary for this command, but it was not found. Set the variable CHROME to its path.", file=sys.stderr)
        return 1
    if cmd_build():
        return 1
    items = [it for it in load_all() if it.slug == slug]
    if not items:
        print("No explainer with the name %s." % slug, file=sys.stderr)
        return 1
    built = OUT / slug / "index.html"
    failed = False
    for lang in items[0].langs():
        with tempfile.TemporaryDirectory() as profile, tempfile.TemporaryDirectory() as work:
            wrap = Path(work) / "try.html"
            # study=open: the section "Test yourself" is open, and the page stores no answer.
            wrap.write_text(TRY % html.escape(built.as_uri() + "?study=open&lang=" + lang), encoding="utf-8")
            # --enable-logging sends the browser console to stderr. A script error of the page appears only there.
            run = subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--virtual-time-budget=8000",
                                  "--user-data-dir=" + profile, "--allow-file-access-from-files", "--enable-logging=stderr",
                                  "--window-size=900,900", "--dump-dom", wrap.as_uri()],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120, check=False)
        m = re.search(r'<pre id="out">(.*?)</pre>', run.stdout.decode("utf-8", "replace"), re.S)
        lines = html.unescape(m.group(1)).splitlines() if m else []
        if not lines:
            lines = ["ERROR the page did not answer. Its script stopped before the controls were ready."]
        for line in run.stderr.decode("utf-8", "replace").splitlines():
            c = re.search(r':(INFO|WARNING|ERROR):CONSOLE[^\]]*\] "(.*)", source: (\S*)', line)
            if c and (c.group(1) == "ERROR" or "Uncaught" in c.group(2)):
                lines.append("ERROR in the browser console: %s (%s)" % (c.group(2), c.group(3).rsplit("/", 1)[-1]))
        print("== %s, language %s, window of 390 px ==" % (slug, lang))
        print("\n".join(lines))
        failed = failed or any(line.startswith("ERROR") for line in lines)
    print("Errors found." if failed else "No script error. Read the lines above: each control must change what its figure shows.")
    return 1 if failed else 0


def cmd_texts(slug):
    folder = SITE / slug
    if not (folder / "index.html").is_file():
        print("No explainer with the name %s." % slug, file=sys.stderr)
        return 1
    src = (folder / "index.html").read_text(encoding="utf-8")
    dm = re.search(r'<script type="application/json" id="i18n-de">(.*?)</script>', src, re.S)
    if not dm:
        return print_plain_text(src) or print_length(src, slug)
    de = json.loads(dm.group(1))
    seen = set()
    for m in re.finditer(r'<(\w+)\b[^>]*\bdata-i18n="([^"]+)"[^>]*>(.*?)</\1>', src, re.S):
        key = m.group(2)
        if key in seen:
            continue
        seen.add(key)
        print("[%s]\n  EN: %s\n  DE: %s\n" % (key, " ".join(strip_tags(m.group(3)).split()),
                                              " ".join(strip_tags(str(de.get(key, "(missing)"))).split())))
    for m in re.finditer(r'aria-label="([^"]*)"[^>]*data-i18n-aria="([^"]+)"', src):
        print("[%s] (label for screen readers)\n  EN: %s\n  DE: %s\n" % (m.group(2), html.unescape(m.group(1)), de.get(m.group(2), "(missing)")))
    return print_length(src, slug)


def count_words(src):
    """The number of English words from the title to the section "Terms", in total and for each part.
    Captions and tables count. Code and the labels of charts for screen readers do not."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        print_plain_text(re.sub(r"<pre\b[^>]*>.*?</pre>", " ", src, flags=re.S | re.I))
    words = 0
    parts = [["top", 0]]
    for line in out.getvalue().split("\n"):
        if re.match(r"## \d+ (Test yourself|Terms|How sure is this\?|Sources)$", line):
            break
        head = re.match(r"## (\d+) ", line)
        if head:
            parts.append([head.group(1), 0])
        if not line.startswith("(label for screen readers)"):
            words += len(line.split())
            parts[-1][1] += len(line.split())
    return words, parts


def published_source(slug):
    """The page as it is on main, or None for a new page and outside a git checkout."""
    for ref in ("origin/main", "main"):
        try:
            run = subprocess.run(["git", "show", "%s:site/%s/index.html" % (ref, slug)], cwd=ROOT, stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, timeout=30, check=False)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if run.returncode == 0:
            return run.stdout.decode("utf-8", "replace")
    return None


def print_length(src, slug=None):
    """Print the number of English words from the title to the section "Terms", for the pull request."""
    words, parts = count_words(src)
    print('\n%s words from the title to the section "Terms", without code. A rough guide is 1,500 to 3,000. It is no limit (writing.md, "Page structure").' % f"{words:,}")
    # One section that is far longer than the others holds two questions, or a part that can go.
    print("Words in each part: " + ", ".join("%s %s" % (name, f"{n:,}") for name, n in parts) + ".")
    # An update that only adds makes a page long without a decision: one added 1,300 words to a page of 5,000.
    old = published_source(slug) if slug else None
    if old and old != src:
        old_words, old_parts = count_words(old)
        if (old_words, old_parts) != (words, parts):
            print("The version on main has %s words: %s. Where a part grew, shorten what the new text replaces."
                  % (f"{old_words:,}", ", ".join("%s %s" % (name, f"{n:,}") for name, n in old_parts)))
    print_density(src)
    print_questions(src)
    return 0


def print_questions(src):
    """Print each sentence with a question mark between the title and the page note. Nothing there asks the reader
    a question (writing.md, "Page structure"), and a question that the text asks itself reads the same way.
    Quotes, headings, the list of sources and "Test yourself" do not count."""
    body = re.search(r'<main class="explainer">(.*?)(?:<p class="page-note"|</main>)', src, re.S)
    if not body:
        return
    text = re.sub(r"<(pre|script|style|svg|q|h[1-6]|details)\b.*?</\1>|<ul class=\"sources\".*?</ul>", " ", body.group(1), flags=re.S | re.I)
    found = []
    for m in re.finditer(r"<(p|li|figcaption|dd|span)\b[^>]*>(.*?)</\1>", text, re.S | re.I):
        plain = " ".join(strip_tags(m.group(2)).split())
        found += [q.strip() for q in re.findall(r"[^.!?]*\?(?=\s|$)", plain) if q.strip() not in found]
    if found:
        print("Sentences with a question mark before the page note. Write each one as a statement, "
              "unless it is the title of a work or the question of a study:")
        print("\n".join("  " + q for q in found))


def print_density(src):
    """Print how many numbers and formulas the paragraphs of the sections hold, and name the densest paragraphs.
    The reader found a page with many numbers and formulas too dense to follow (writing.md, "Understanding first").
    Figures, tables, lists and code do not count: a reader who wants a value finds it there."""
    body = re.search(r'<main class="explainer">(.*?)</main>', src, re.S)
    if not body:
        return
    text = re.sub(r"<(figure|pre|script|style|svg|details|table)\b.*?</\1>", " ", body.group(1), flags=re.S | re.I)
    section, words, numbers, formulas, dense = "top", 0, 0, 0, []
    for m in re.finditer(r'<span class="num">(\d+)</span>\s*<h2\b[^>]*>(.*?)</h2>|<p\b[^>]*>(.*?)</p>', text, re.S | re.I):
        if m.group(1):
            if re.match(r"(Terms|How sure is this\?|Sources|Test yourself)$", strip_tags(m.group(2)).strip()):
                break
            section = "section " + m.group(1)
            continue
        f = len(re.findall(r"<math\b", m.group(3), re.I))
        plain = " ".join(strip_tags(re.sub(r"<math\b.*?</math>", " ", m.group(3), flags=re.S | re.I)).split())
        n = len(re.findall(r"(?<![\w-])\d[\d,.]*", re.sub(r"[Ss]ections? \d\d( and \d\d)?", "", plain)))
        words, numbers, formulas = words + len(plain.split()), numbers + n, formulas + f
        if n >= 5 or f >= 4:
            dense.append("  %s, numbers %d, formulas %d: %s ..." % (section, n, f, " ".join(plain.split()[:9])))
    if not words:
        return
    print("%d numbers and %d formulas in the paragraphs, which is %.1f numbers for each 100 words. "
          "The two pages for a lay reader have about 2 (writing.md, \"Understanding first\")." % (numbers, formulas, 100.0 * numbers / words))
    if dense:
        print("Paragraphs with 5 or more numbers, or 4 or more formulas. Each one needs a reason:")
        print("\n".join(dense))


BLOCK_TAGS = "p|h[1-6]|li|div|section|header|figure|figcaption|dt|dd|tr|summary|ul|ol|dl|table|br"


def print_plain_text(src):
    """A page in one language: print the text of <main>. One line for each block, code blocks as they are."""
    body = re.search(r'<main class="explainer">(.*?)</main>', src, re.S)
    if not body:
        print('<main class="explainer"> is missing', file=sys.stderr)
        return 1
    text = body.group(1)
    code = []

    def keep(m):
        code.append(strip_tags(re.sub(r"</?code\b[^>]*>", "", m.group(1))).strip("\n"))
        return "<p>@@code%d@@</p>" % (len(code) - 1)
    text = re.sub(r"<pre\b[^>]*>(.*?)</pre>", keep, text, flags=re.S | re.I)
    text = re.sub(r'<svg\b[^>]*?\baria-label="([^"]*)"[^>]*>.*?</svg>', r"<p>(label for screen readers) \1</p>", text, flags=re.S | re.I)
    text = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", text, flags=re.S | re.I)
    text = " ".join(text.split())
    text = re.sub(r'<span class="num">(\d+)</span>\s*<h2\b[^>]*>', r"\n## \1 ", text, flags=re.I)
    text = re.sub(r"</?(?:%s)\b[^>]*>" % BLOCK_TAGS, "\n", text, flags=re.I)
    for line in strip_tags(text).split("\n"):
        line = " ".join(line.split())
        m = re.fullmatch(r"@@code(\d+)@@", line)
        if m:
            print("\n" + code[int(m.group(1))] + "\n")
        elif line.startswith("## "):
            print("\n" + line)
        elif line:
            print(line)
    return 0


def cmd_terms(slug):
    """List each abbreviation and each Greek or mathematical symbol with the sentence where it first occurs.
    The reader does not know these terms. The sentence that brings one in must say what it means.
    A program cannot judge this, but it can show the places, so that no term is overlooked."""
    page = SITE / slug / "index.html"
    if not page.is_file():
        print("No explainer with the name %s." % slug, file=sys.stderr)
        return 1
    src = page.read_text(encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        print_plain_text(src)
    # The text of every term with a tip (<a class="term">, data-term in a formula).
    tipped = " ".join(strip_tags(m) for m in re.findall(r'<a\b[^>]*class="term"[^>]*>(.*?)</a>', src, re.S)) + " " + \
        " ".join(strip_tags(m) for m in re.findall(r'<(\w+)\b[^>]*data-term="[^"]*"[^>]*>(.*?)</\1>', src, re.S) for m in [m[1]])
    # An abbreviation has two or more capitals or digits (DES, DR2, ΛCDM), also with a plural s (LEDs). A symbol is a Greek letter or a
    # mathematical sign. The minus sign and the multiplication dot are in every text, so they are left out.
    token = re.compile(r"(?<![A-Za-z\u0370-\u03ff])[A-Z\u0391-\u03a9][A-Z0-9\u0391-\u03a9]+(?=s?(?![A-Za-z]))|[\u0370-\u03ff]|[\u2200-\u2211\u2213-\u22c4\u22c6-\u22ff]")
    tipped_terms = {m.group(0) for m in token.finditer(tipped)}  # whole terms: "DES" does not cover "DE"
    seen, section = {}, "first screen"
    for line in out.getvalue().split("\n"):
        if line.startswith("## "):
            section = "section " + line[3:5] if line[6:] not in ("Sources", "Terms") else None
            line = line[6:]
        if section is None:  # the titles of the sources are not text of the page, and the glossary defines the terms
            continue
        if line.startswith("(label for screen readers)"):
            continue
        for m in token.finditer(line):
            if m.group(0) in seen:
                continue
            dot = line.rfind(". ", 0, m.start())
            start = dot + 2 if dot >= 0 else 0
            end = line.find(". ", m.end())
            sentence = line[start:end + 1 if end >= 0 else len(line)].strip()
            seen[m.group(0)] = (section, sentence if len(sentence) <= 170 else sentence[:167] + "...")
    untipped = 0
    for term, (where, sentence) in seen.items():
        tip = "tip" if term in tipped_terms else "-"
        untipped += tip == "-"
        print("%-8s %-4s %-13s %s" % (term, tip, where, sentence))
    print("\n%d terms, %d without a tip. For each one, this sentence or the sentence before it must say what the term means. "
          "A term from outside software also gets a tip: <a class=\"term\"> to its glossary entry." % (len(seen), untipped))
    return 0


def fetch(url, read=False):
    """Request one address. Return the status code (or the text of the error) and, with read, the body."""
    req = urllib.request.Request(url, headers={"User-Agent": "learn.py link check (Python urllib)"})
    try:
        with urllib.request.urlopen(req, timeout=40) as answer:
            return answer.status, answer.read() if read else b""
    except urllib.error.HTTPError as e:
        return e.code, b""
    except (OSError, ValueError) as e:
        return type(e).__name__, b""


def crossref(doi):
    """The title, the journal and the date that Crossref has for a DOI, or a sentence that says why there is none."""
    address = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")
    status, body = fetch(address, read=True)
    for pause in (2, 6):  # Crossref answers 429 to many requests in a short time
        if status != 429:
            break
        time.sleep(pause)
        status, body = fetch(address, read=True)
    if status == 404:
        return "Crossref does not know this DOI. Look for a typing error, or for another registry (arXiv, Zenodo)."
    if status != 200:
        return "Crossref answered %s." % status
    work = json.loads(body.decode("utf-8")).get("message", {})
    date = "-".join("%02d" % n for n in ((work.get("published") or {}).get("date-parts") or [[]])[0])
    parts = [" ".join((work.get("title") or ["(no title)"])[0].split())] + (work.get("container-title") or [])[:1] + ([date] if date else [])
    return "Crossref: " + " | ".join(html.unescape(strip_tags(part)) for part in parts)


def cmd_links(slug):
    """Request every link of one explainer to another site and print the answer, with the text of the link on the page.
    For a DOI, also print what Crossref has for it: a DOI with a typing error answers 404, and a wrong DOI that
    exists shows another title than the text of the link. This is no part of check, because check must work without the network."""
    page = SITE / slug / "index.html"
    if not page.is_file():
        print("No explainer with the name %s." % slug, file=sys.stderr)
        return 1
    links = {}
    for m in re.finditer(r'<a\b[^>]*\bhref="(https?://[^"]+)"[^>]*>(.*?)</a>', page.read_text(encoding="utf-8"), re.S):
        links.setdefault(html.unescape(m.group(1)), " ".join(html.unescape(strip_tags(m.group(2))).split()))

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        codes = list(pool.map(lambda url: fetch(url)[0], links))
    # Crossref gets one request after the other, because it limits the requests of one client.
    dois = [re.match(r"https?://(?:dx\.)?doi\.org/(10\..+)", url) for url in links]
    answers = [(code, crossref(urllib.parse.unquote(doi.group(1))) if doi else None) for code, doi in zip(codes, dois)]
    good = refused = 0
    for (url, text), (status, record) in zip(links.items(), answers):
        known = record is not None and record.startswith("Crossref: ")
        good += status == 200 and (record is None or known)
        refused += status == 403 and known
        print("%-4s %s\n     page: %s" % (status, url, text if len(text) <= 110 else text[:107] + "..."))
        if record:
            print("     " + record)
    print("\n%d links: %d answer 200, %d answer 403 with a DOI that Crossref knows (the server refuses automatic access), "
          "%d need a look. For each DOI, compare the title of Crossref with the text of the link."
          % (len(links), good, refused, len(links) - good - refused))
    return 0


def cmd_new(slug):
    m = SLUG_RE.match(slug)
    if not m:
        print("The name must be YYYY-MM-DD-slug, for example 2026-12-01-how-gps-works", file=sys.stderr)
        return 1
    target = SITE / slug
    if target.exists():
        print("The folder %s exists already." % target.relative_to(ROOT), file=sys.stderr)
        return 1
    shutil.copytree(TPL / "explainer", target)
    page = target / "index.html"
    page.write_text(page.read_text(encoding="utf-8").replace("YYYY-MM-DD", m.group(1)), encoding="utf-8")
    print("Created %s. Now follow .claude/skills/explainer/SKILL.md." % target.relative_to(ROOT))
    return 0


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "check":
        return cmd_check()
    if cmd == "build":
        return cmd_build()
    if cmd == "serve":
        return cmd_serve(int(argv[2]) if len(argv) > 2 else 8000)
    if cmd == "new" and len(argv) == 3:
        return cmd_new(argv[2])
    if cmd == "shots":
        return cmd_shots(argv[2] if len(argv) > 2 else None, argv[3:])
    if cmd == "texts" and len(argv) == 3:
        return cmd_texts(argv[2])
    if cmd == "terms" and len(argv) == 3:
        return cmd_terms(argv[2])
    if cmd == "try" and len(argv) == 3:
        return cmd_try(argv[2])
    if cmd == "links" and len(argv) == 3:
        return cmd_links(argv[2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except BrokenPipeError:
        # The reader of the output stopped early, for example "| head". This is not an error.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)
