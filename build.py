"""
Build articles/*.html from articles_md/*.md docs/*.html from docs_md/*.md and
gists/*.html from gists_md/*.md with Pandoc, then refresh the lists in index.html
(latest INDEX_LIMIT articles), archive.html (everything), feed.xml (articles,
docs and gists), sitemap.xml, robots.txt and docs/search.json (the index behind
the docs search box, one project at a time).

Front matter per article:
    ---
    title: Chess in Odin
    description: Short summary for the meta tag.
    date: 2026-09-12        (YYYY-MM-DD, newest first)
    draft: true             (optional, skips the article)
    toc: true               (optional, adds a table of contents)
    series: Chess in Odin   (optional, lists the parts at the top of each one)
    part: 2                 (optional, order inside a series; default is by date)
    source: link            (optional, link to source code)
    image: ../res/cover.png (optional, link preview image; default is the
                             first image in the article, then OG_IMAGE)
    ---

Front matter per doc:
    ---
    title: Getting started
    description: Short summary for the meta tag.
    project: Mazes          (optional, groups docs; the pages of a project list each other)
    path: Core / Strings    (optional, the groups this page sits in, separated by /, any depth)
                            (a page titled like the last part of its path is the page of that
                             group: the group links to it and takes its order)
    order: 1                (optional, position among its siblings; default is by title)
    version: v0.1           (optional, shown under the title)
    updated: 2026-11-22     (optional, shown under the title; also the date in
                             feed.xml, docs without it stay out of the feed)
    source: link            (optional, link to source code)
    toc: false              (optional, the table of contents is on by default)
    draft: true             (optional, skips the doc)
    ---

Front matter per gist:
    ---
    title: Fixed timestep game loop
    description: Short summary for the meta tag and the list.
    date: 2026-11-20        (YYYY-MM-DD, newest first)
    language: Odin          (optional, shown under the title and on blocks without label)
    source: link            (optional, link to source code)
    draft: true             (optional, skips the gist)
    ---

Usage:
    python build.py
    python build.py --force
"""
import html
import json
import re
import shutil
import subprocess
import sys
from collections import namedtuple
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin

# --- Settings -------------------------------------------------------------

SITE_URL = "https://theyordanos.github.io"
SITE_TITLE = "Yordanos"
SITE_AUTHOR = "Yordanos Z."

INDEX_LIMIT = 50
DOCS_INDEX_ITEMS = 6
SEARCH_TEXT_LIMIT = 12000
FEED_LIMIT = 50

ARTICLE_OG_IMAGE = "res/article_og.png"
DOCS_OG_IMAGE = "res/docs_og.png"
GISTS_OG_IMAGE = "res/gists_og.png"
GISTS_INDEX_LIMIT = 10
NOT_PREVIEW = (".mp4", ".webm", ".mov", ".mp3", ".ogg", ".wav", ".m4a", ".svg")

PANDOC_EXTRA = [
    "--no-highlight",
]

# --- Paths ----------------------------------------------------------------

SCRIPT = Path(__file__).resolve()
ROOT = SCRIPT.parent

ARTICLES_SRC = ROOT / "articles_md"
ARTICLES_OUT = ROOT / "articles"
ARTICLES_TEMPLATE = ARTICLES_OUT / "template.txt"

DOCS_SRC = ROOT / "docs_md"
DOCS_OUT = ROOT / "docs"
DOCS_TEMPLATE = DOCS_OUT / "template.txt"

GISTS_SRC = ROOT / "gists_md"
GISTS_OUT = ROOT / "gists"
GISTS_TEMPLATE = GISTS_OUT / "template.txt"

FILTERS = ROOT / "filters.lua"
INDEX = ROOT / "index.html"
ARCHIVE = ROOT / "archive.html"
FEED = ROOT / "feed.xml"
SITEMAP = ROOT / "sitemap.xml"
ROBOTS = ROOT / "robots.txt"

# --- Markers in index.html / archive.html ---------------------------------

ARTICLES_START = "<!-- ARTICLES:START -->"
ARTICLES_END = "<!-- ARTICLES:END -->"
DOCS_START = "<!-- DOCS:START -->"
DOCS_END = "<!-- DOCS:END -->"
GISTS_START = "<!-- GISTS:START -->"
GISTS_END = "<!-- GISTS:END -->"
LIST_INDENT = "\t\t"

UNDATED = "0000-00-00"
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")

FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")
FILE_ATTR_RE = re.compile(r"""\bfile\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s}]+))""")


# --- Data -----------------------------------------------------------------

@dataclass(eq=False)
class Article:
    src: Path
    slug: str
    title: str
    date: str
    description: str
    meta: dict
    series_key: str = ""
    series_name: str = ""
    part: str = ""
    series: Optional["Series"] = None


@dataclass(eq=False)
class Series:
    key: str
    name: str
    parts: list
    numbers: dict
    newest: float

    def links(self):
        return [(a.slug, a.title) for a in self.parts]


@dataclass(eq=False)
class Doc:
    src: Path
    slug: str
    title: str
    description: str
    meta: dict
    project: str
    order: int
    updated: str
    path: tuple = ()
    node: Optional["DocNode"] = None

    @property
    def project_key(self):
        return self.project.lower()

    @property
    def project_name(self):
        return self.project or "General"


@dataclass(eq=False)
class DocNode:
    name: str
    doc: Optional[Doc] = None
    children: list = field(default_factory=list)
    order: int = 10**6
    parent: Optional["DocNode"] = None

    def pages(self):
        found = [self.doc] if self.doc else []
        for child in self.children:
            found += child.pages()
        return found

    def first(self):
        return self.pages()[0]

    def holds(self, doc):
        return any(page is doc for page in self.pages())


@dataclass(eq=False)
class DocProject:
    key: str
    name: str
    pages: list
    newest: float
    tree: list = field(default_factory=list)


@dataclass(eq=False)
class Gist:
    src: Path
    slug: str
    title: str
    date: str
    description: str
    meta: dict
    files: list
    blocks: int

    @property
    def count_label(self):
        if self.files:
            n, noun = len(self.files), "file"
        else:
            n, noun = self.blocks, "block"
        if not n:
            return ""
        return f"{n} {noun}{'' if n == 1 else 's'}"


Entry = namedtuple("Entry", "date article series")

CodeBlock = namedtuple("CodeBlock", "name text")

Job = namedtuple("Job", "src out template args stale_after")

FeedEntry = namedtuple("FeedEntry", "date url title summary")


# --- Small helpers --------------------------------------------------------

def fail(msg):
    print(f"error: {msg}")
    sys.exit(1)


def newest_mtime(*paths):
    return max(p.stat().st_mtime for p in paths)


def is_draft(meta):
    return meta.get("draft", "").lower() in ("true", "yes", "1")


def write_if_changed(path, text):
    old = path.read_bytes().decode("utf-8") if path.exists() else None
    if text != old:
        path.write_bytes(text.encode("utf-8"))


def remove_stale_pages(out_dir, keep, label):
    for old in out_dir.glob("*.html"):
        if old.stem not in keep:
            old.unlink()
            print(f"remove {label}/{old.name}")


def read_front_matter(path):
    text = path.read_text(encoding="utf-8-sig")
    m = re.match(r"---[ \t]*\r?\n(.*?)\r?\n(?:---|\.\.\.)[ \t]*(?:\r?\n|$)", text, re.DOTALL)
    meta = {}
    if not m:
        return meta
    for line in m.group(1).splitlines():
        kv = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
        if kv:
            value = kv.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            meta[kv.group(1).lower()] = value
    return meta


def file_id(name):
    return "file-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def parse_fence_file(info):
    match = FILE_ATTR_RE.search(info) if info.strip().startswith("{") else None
    return next(g for g in match.groups() if g is not None).strip() if match else ""


def scan_code_blocks(text):
    blocks, fence, name, body = [], None, "", []
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if fence is None:
            if m:
                fence, name, body = m.group(1), parse_fence_file(m.group(2)), []
        elif (m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence)
              and not m.group(2).strip()):
            blocks.append(CodeBlock(name, "\n".join(body)))
            fence = None
        else:
            body.append(line)
    return blocks


def first_image(text):
    text = re.sub(r"^(`{3,}|~{3,}).*?^\1", "", text, flags=re.DOTALL | re.MULTILINE)
    text = re.sub(r"`[^`\n]*`", "", text)
    for m in re.finditer(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)", text):
        path = m.group(1)
        if not path.lower().split("?")[0].endswith(NOT_PREVIEW):
            return path
    return ""


# --- Pandoc arguments and small HTML pieces -------------------------------

def preview_args(folder, slug, title, description, image="", fallback=ARTICLE_OG_IMAGE):
    page_url = f"{SITE_URL}/{folder}/{slug}.html"
    values = {
        "og_title": title,
        "og_description": description,
        "og_url": page_url,
        "og_image": urljoin(page_url, image) if image else f"{SITE_URL}/{fallback}",
        "og_site": SITE_TITLE,
    }
    args = []
    for key, value in values.items():
        if value:
            args += ["-V", f"{key}={html.escape(value, quote=True)}"]
    return args


def source_html(url):
    shown = re.sub(r"^https?://", "", url).rstrip("/")
    return (f'<p class="source"><span class="source-label">Source</span>'
            f'<a href="{html.escape(url, quote=True)}" rel="noopener">'
            f'{html.escape(shown)}</a></p>')


def page_args(folder, slug, title, description, meta, markdown, fallback=ARTICLE_OG_IMAGE):
    image = meta.get("image") or first_image(markdown)
    args = preview_args(folder, slug, title, description, image, fallback)
    source = meta.get("source", "").strip()
    if source:
        if not re.match(r"https?://", source):
            print(f"warning: {folder}/{slug} source '{source}' is not an http(s) URL")
        args += ["-V", "source_link=" + source_html(source)]
    return args


def series_nav_html(series, current):
    items = []
    for a in series.parts:
        title = html.escape(a.title)
        value = f' value="{series.numbers[a.slug]}"'
        if a is current:
            items.append(f'<li{value} aria-current="page">{title}</li>')
        else:
            items.append(f'<li{value}><a href="{a.slug}.html">{title}</a></li>')
    return (f'<nav class="series" aria-label="Series">'
            f'<p class="series-title">Series: {html.escape(series.name)}</p>'
            f'<ol>{"".join(items)}</ol></nav>')


def pager_html(links, current_slug):
    slugs = [slug for slug, _ in links]
    i = slugs.index(current_slug)
    boxes = []
    if i > 0:
        slug, title = links[i - 1]
        boxes.append(f'<a class="prev" rel="prev" href="{slug}.html">'
                     f'<span class="pager-label">Previous</span>'
                     f'<span class="pager-title">{html.escape(title)}</span></a>')
    if i < len(links) - 1:
        slug, title = links[i + 1]
        boxes.append(f'<a class="next" rel="next" href="{slug}.html">'
                     f'<span class="pager-label">Next</span>'
                     f'<span class="pager-title">{html.escape(title)}</span></a>')
    return ('<nav class="series-pager" aria-label="Series navigation">'
            + "".join(boxes) + '</nav>')


def docs_nav_html(project, current):
    def label(node):
        title = html.escape(node.name)
        if node.doc is None:
            return f'<span class="group-name">{title}</span>'
        mark = ' aria-current="page"' if node.doc is current else ""
        return f'<a href="{node.doc.slug}.html"{mark}>{title}</a>'

    def render(nodes):
        items = []
        for n in nodes:
            if not n.children:
                items.append(f"<li>{label(n)}</li>")
                continue
            opened = " open" if n.holds(current) else ""
            items.append(f"<li><details{opened}><summary>{label(n)}</summary>"
                         f"{render(n.children)}</details></li>")
        return f'<ul>{"".join(items)}</ul>'

    name = html.escape(project.name)
    return (f'<nav class="docs-pages" aria-label="{name} documentation">'
            f'<p class="side-label">{name}</p>{render(project.tree)}</nav>')


def docs_crumbs_html(project, doc):
    items = []
    if doc.project:
        items.append(f'<a href="{project.pages[0].slug}.html">{html.escape(project.name)}</a>')
    chain, node = [], doc.node.parent
    while node:
        chain.append(node)
        node = node.parent
    for node in reversed(chain):
        name = html.escape(node.name)
        items.append(f'<a href="{node.doc.slug}.html">{name}</a>' if node.doc
                     else f"<span>{name}</span>")
    if not items:
        return ""
    return f'<nav class="crumbs" aria-label="Breadcrumb">{"".join(items)}</nav>'


def gist_files_html(files):
    links = "".join(f'<a href="#{file_id(name)}">{html.escape(name)}</a>' for name in files)
    return (f'<nav class="gist-files" aria-label="Files">'
            f'<span class="gist-files-label">Files</span>{links}</nav>')


def raw_name(name):
    return Path(name.replace("\\", "/")).name


def write_gist_raw(g):
    if not g.files:
        return
    out = GISTS_OUT / "raw" / g.slug
    out.mkdir(parents=True, exist_ok=True)
    expected = {raw_name(f.name) + ".txt": (f.text.rstrip("\n") + "\n").encode("utf-8")
                for f in g.files}
    for old in out.iterdir():
        if old.name not in expected:
            old.unlink()
    for name, data in expected.items():
        target = out / name
        if not target.exists() or target.read_bytes() != data:
            target.write_bytes(data)


def remove_stale_raw(slugs):
    root = GISTS_OUT / "raw"
    if not root.exists():
        return
    for d in root.iterdir():
        if d.is_dir() and d.name not in slugs:
            shutil.rmtree(d)
            print(f"remove gists/raw/{d.name}")


# --- Pandoc ---------------------------------------------------------------

def is_up_to_date(job):
    if not job.out.exists():
        return False
    return job.out.stat().st_mtime >= max(job.src.stat().st_mtime, job.stale_after)


def convert(job, force):
    if not force and is_up_to_date(job):
        return job.src, "ok", ""
    result = subprocess.run(
        ["pandoc", str(job.src), "--from", "markdown", "--to", "html5",
         "--template", str(job.template),
         "--lua-filter", str(FILTERS),
         *job.args, "-o", str(job.out), *PANDOC_EXTRA],
        capture_output=True,
    )
    if result.returncode != 0:
        return job.src, "failed", result.stderr.decode("utf-8", "replace")
    return job.src, "built", ""


def run_jobs(jobs, force, label):
    built = errors = 0
    with ThreadPoolExecutor() as pool:
        for src, status, err in pool.map(lambda job: convert(job, force), jobs):
            if status == "built":
                built += 1
                print(f"built  {label}/{src.stem}.html")
            elif status == "failed":
                errors += 1
                print(f"error: pandoc failed on {src.name}\n{err}")
    return built, errors


# --- Articles -------------------------------------------------------------

def collect_articles():
    articles, series_newest = [], {}
    for src in sorted(ARTICLES_SRC.glob("*.md")):
        meta = read_front_matter(src)
        slug = src.stem
        key = meta.get("series", "").strip().lower()
        if key:
            series_newest[key] = max(series_newest.get(key, 0), src.stat().st_mtime)
        if is_draft(meta):
            print(f"skip   articles/{slug} [draft]")
            continue

        date = meta.get("date", "")
        if not date:
            print(f"warning: articles/{slug} has no date; it will sort last")
            date = UNDATED
        title = meta.get("title", "")
        if not title:
            print(f"warning: articles/{slug} has no title; using filename")
            title = slug

        articles.append(Article(
            src=src, slug=slug, title=title, date=date, meta=meta,
            description=meta.get("description", ""),
            series_key=key, series_name=meta.get("series", "").strip(),
            part=meta.get("part", "").strip(),
        ))
    return articles, series_newest


def link_series(articles, series_newest):
    groups = {}
    for a in articles:
        if a.series_key:
            groups.setdefault(a.series_key, []).append(a)

    for key, parts in groups.items():
        if len(parts) < 2:
            continue
        name = parts[0].series_name
        by_part = all(a.part.isdigit() for a in parts)
        parts.sort(key=lambda a: (int(a.part) if by_part else 0, a.date, a.slug))
        numbers = {a.slug: int(a.part) if by_part else n
                   for n, a in enumerate(parts, 1)}
        series = Series(key, name, parts, numbers, series_newest[key])
        for a in parts:
            a.series = series


def build_articles(articles, force):
    ARTICLES_OUT.mkdir(exist_ok=True)
    shared_mtime = newest_mtime(ARTICLES_TEMPLATE, FILTERS, SCRIPT)

    jobs = []
    for a in articles:
        args = page_args("articles", a.slug, a.title, a.description, a.meta,
                         a.src.read_text(encoding="utf-8-sig"))
        if a.meta.get("toc", "").lower() in ("true", "yes", "1"):
            # the template needs the flag, "toc: true" alone gives an empty box
            args.append("--toc")
        stale_after = shared_mtime
        if a.series:
            # this page lists its siblings, so it must rebuild when they change
            args += ["-V", "series_nav=" + series_nav_html(a.series, a),
                     "-V", "series_pager=" + pager_html(a.series.links(), a.slug)]
            stale_after = max(stale_after, a.series.newest)
        jobs.append(Job(a.src, ARTICLES_OUT / f"{a.slug}.html",
                        ARTICLES_TEMPLATE, args, stale_after))

    remove_stale_pages(ARTICLES_OUT, {a.slug for a in articles}, "articles")
    return run_jobs(jobs, force, "articles")


def sort_newest_first(articles):
    def within_day(a):
        if a.series:
            return (a.series.name.lower(), -a.series.parts.index(a))
        return (a.title.lower(), 0)

    articles.sort(key=within_day)
    articles.sort(key=lambda a: a.date, reverse=True)


def collapse_series(articles):
    # articles must be sorted newest first: a series appears once, at its latest part
    entries, seen = [], set()
    for a in articles:
        if a.series is None:
            entries.append(Entry(a.date, a, None))
        elif a.series.key not in seen:
            seen.add(a.series.key)
            entries.append(Entry(a.date, None, a.series))
    return entries


# --- Docs -----------------------------------------------------------------

def split_path(text):
    return tuple(p.strip() for p in text.split("/") if p.strip())


def collect_docs():
    docs, project_newest = [], {}
    for src in sorted(DOCS_SRC.glob("*.md")):
        meta = read_front_matter(src)
        slug = src.stem
        project = meta.get("project", "").strip()
        key = project.lower()
        project_newest[key] = max(project_newest.get(key, 0), src.stat().st_mtime)
        if is_draft(meta):
            print(f"skip   docs/{slug} [draft]")
            continue

        title = meta.get("title", "")
        if not title:
            print(f"warning: docs/{slug} has no title; using filename")
            title = slug
        order = meta.get("order", "").strip()
        path = split_path(meta.get("path", ""))
        docs.append(Doc(
            src=src, slug=slug, title=title, meta=meta, project=project,
            description=meta.get("description", ""),
            order=int(order) if re.fullmatch(r"-?\d+", order) else 10**6,
            updated=meta.get("updated", ""), path=path,
        ))
    return docs, project_newest


def build_tree(docs):
    roots, index = [], {}

    def attach(parent_key, node):
        node.parent = index[parent_key] if parent_key else None
        (index[parent_key].children if parent_key else roots).append(node)

    def chain_of(d):
        if d.path and d.title.lower() == d.path[-1].lower():
            return d.path
        return d.path + (d.title,)

    for d in docs:
        chain = chain_of(d)
        parent_key = ()
        for depth, name in enumerate(chain[:-1]):
            key = tuple(p.lower() for p in chain[:depth + 1])
            if key not in index:
                index[key] = DocNode(name)
                attach(parent_key, index[key])
            parent_key = key

        key = parent_key + (chain[-1].lower(),)
        node = index.get(key)
        if node is None:
            node = index[key] = DocNode(chain[-1])
            attach(parent_key, node)
        elif node.doc is not None:
            print(f"warning: docs/{d.slug} and docs/{node.doc.slug} are the same page "
                  f"of the tree; they are listed separately")
            node = DocNode(chain[-1])
            attach(parent_key, node)
        node.doc, node.order, node.name = d, d.order, d.title
        d.node = node

    def settle(nodes):
        for n in nodes:
            settle(n.children)
            if n.doc is None:
                n.order = min(c.order for c in n.children)
        nodes.sort(key=lambda n: (n.order, n.name.lower()))

    settle(roots)
    return roots


def group_docs(docs, project_newest):
    by_project = {}
    for d in docs:
        by_project.setdefault(d.project_key, []).append(d)
    projects = []
    for key, members in by_project.items():
        tree = build_tree(members)
        pages = [page for node in tree for page in node.pages()]
        projects.append(DocProject(key, members[0].project_name, pages,
                                   project_newest[key], tree))
    return sorted(projects, key=lambda p: p.name.lower())


def sort_projects_by_date(projects):
    def newest_update(p):
        return max((d.updated for d in p.pages if DATE_RE.fullmatch(d.updated)),
                   default="")

    return sorted(projects, key=newest_update, reverse=True)


def build_docs(projects, force):
    DOCS_OUT.mkdir(exist_ok=True)
    shared_mtime = newest_mtime(DOCS_TEMPLATE, FILTERS, SCRIPT)

    jobs, slugs = [], set()
    for project in projects:
        links = [(d.slug, d.title) for d in project.pages]
        # pages of a project list each other, so they rebuild together
        stale_after = max(shared_mtime, project.newest)
        for d in project.pages:
            args = page_args("docs", d.slug, d.title, d.description, d.meta,
                             d.src.read_text(encoding="utf-8-sig"), DOCS_OG_IMAGE)
            if d.meta.get("toc", "true").lower() not in ("false", "no", "0"):
                args += ["--toc", "--toc-depth=3"]
            args += ["-V", "docs_nav=" + docs_nav_html(project, d)]
            if d.project:
                args += ["-V", "docs_project=" + html.escape(d.project, quote=True)]
            crumbs = docs_crumbs_html(project, d)
            if crumbs:
                args += ["-V", "docs_crumbs=" + crumbs]
            if len(links) > 1:
                args += ["-V", "docs_pager=" + pager_html(links, d.slug)]
            jobs.append(Job(d.src, DOCS_OUT / f"{d.slug}.html",
                            DOCS_TEMPLATE, args, stale_after))
            slugs.add(d.slug)

    remove_stale_pages(DOCS_OUT, slugs, "docs")
    return run_jobs(jobs, force, "docs")


SECTION_RE = re.compile(r'<h[2-4]\b[^>]*\bid="([^"]*)"[^>]*>(.*?)</h[2-4]>', re.DOTALL)


def html_text(fragment):
    fragment = re.sub(r'<a\b[^>]*class="anchor[^"]*"[^>]*>.*?</a>', "", fragment, flags=re.DOTALL)
    fragment = re.sub(r"<(script|style)\b.*?</\1>", "", fragment, flags=re.DOTALL)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(fragment)).strip()


def page_sections(page):
    text = page.read_text(encoding="utf-8")
    m = re.search(r"<main\b[^>]*>(.*?)</main>", text, re.DOTALL)
    body = m.group(1) if m else text
    body = re.sub(r"<header>.*?</header>", "", body, flags=re.DOTALL)
    body = re.sub(r'<nav class="series-pager".*?</nav>', "", body, flags=re.DOTALL)

    parts = SECTION_RE.split(body)
    found = [("", "", parts[0])]
    for i in range(1, len(parts), 3):
        found.append((html_text(parts[i + 1]), parts[i], parts[i + 2]))

    sections, budget = [], SEARCH_TEXT_LIMIT
    for name, ident, fragment in found:
        text = html_text(fragment)[:max(budget, 0)]
        budget -= len(text)
        if name or text:
            sections.append([name, ident, text])
    return sections


def write_search_index(projects):
    entries = []

    def walk(project, nodes, trail):
        for n in nodes:
            d = n.doc
            if d:
                entries.append({
                    "j": d.project, "t": d.title, "u": f"{d.slug}.html",
                    "p": " / ".join(trail), "d": d.description,
                    "s": page_sections(DOCS_OUT / f"{d.slug}.html"),
                })
            walk(project, n.children, trail + [n.name])

    for project in projects:
        walk(project, project.tree, [])
    write_if_changed(DOCS_OUT / "search.json",
                     json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + "\n")
    return len(entries)


# --- Gists ----------------------------------------------------------------

def collect_gists():
    gists = []
    for src in sorted(GISTS_SRC.glob("*.md")):
        meta = read_front_matter(src)
        slug = src.stem
        if is_draft(meta):
            print(f"skip   gists/{slug} [draft]")
            continue

        date = meta.get("date", "")
        if not date:
            print(f"warning: gists/{slug} has no date; it will sort last")
            date = UNDATED
        title = meta.get("title", "")
        if not title:
            print(f"warning: gists/{slug} has no title; using filename")
            title = slug

        blocks = scan_code_blocks(src.read_text(encoding="utf-8-sig"))
        files = [b for b in blocks if b.name]
        names = [raw_name(b.name) for b in files]
        if len(set(names)) != len(names):
            print(f"warning: gists/{slug} has duplicate file names")
        gists.append(Gist(
            src=src, slug=slug, title=title, date=date, meta=meta,
            description=meta.get("description", ""),
            files=files, blocks=len(blocks),
        ))
    gists.sort(key=lambda g: g.title.lower())
    gists.sort(key=lambda g: g.date, reverse=True)
    return gists


def build_gists(gists, force):
    GISTS_OUT.mkdir(exist_ok=True)
    shared_mtime = newest_mtime(GISTS_TEMPLATE, FILTERS, SCRIPT)

    jobs = []
    for g in gists:
        args = page_args("gists", g.slug, g.title, g.description, g.meta,
                         g.src.read_text(encoding="utf-8-sig"), GISTS_OG_IMAGE)
        args += ["-M", f"gist_slug={g.slug}"]
        if g.count_label:
            args += ["-V", "count_label=" + g.count_label]
        if len(g.files) > 1:
            args += ["-V", "gist_files=" + gist_files_html([f.name for f in g.files])]
        write_gist_raw(g)
        jobs.append(Job(g.src, GISTS_OUT / f"{g.slug}.html",
                        GISTS_TEMPLATE, args, shared_mtime))

    remove_stale_pages(GISTS_OUT, {g.slug for g in gists}, "gists")
    remove_stale_raw({g.slug for g in gists})
    return run_jobs(jobs, force, "gists")


# --- index.html / archive.html lists --------------------------------------

def render_entries(entries, year_heading=None):
    lines, last_heading = [], None
    for entry in entries:
        heading = year_heading(entry.date) if year_heading else None
        if heading and heading != last_heading:
            lines.append(f'{LIST_INDENT}<li class="year">{html.escape(heading)}</li>')
            last_heading = heading
        shown = "" if entry.date[:4] == "0000" else entry.date
        if entry.series:
            lines += render_series(entry.series, shown)
        else:
            a = entry.article
            lines.append(f'{LIST_INDENT}<li><time>{shown}</time>'
                         f'<a href="articles/{a.slug}.html">{html.escape(a.title)}</a></li>')
    return lines


def render_series(series, shown_date):
    i = LIST_INDENT
    lines = [
        f'{i}<li class="series-group"><time>{shown_date}</time>',
        f'{i}\t<div class="series-block">',
        f'{i}\t\t<span class="series-name">{html.escape(series.name)}</span>'
        f'<span class="series-count">{len(series.parts)} parts</span>',
        f'{i}\t\t<ul class="parts">',
    ]
    for a in series.parts:
        lines.append(f'{i}\t\t\t<li><span class="part-no">Part {series.numbers[a.slug]}</span>'
                     f'<a href="articles/{a.slug}.html">{html.escape(a.title)}</a></li>')
    lines += [f'{i}\t\t</ul>', f'{i}\t</div>', f'{i}</li>']
    return lines


def pages_label(n):
    return f'{n} page{"" if n == 1 else "s"}'


def render_docs(projects, full=False):
    i = LIST_INDENT
    if not projects:
        return [f'{i}<li class="doc-empty">No docs yet.</li>']
    lines = []
    for p in projects:
        lines.append(f'{i}<li class="doc-project">')
        lines.append(f'{i}\t<span class="doc-project-name">{html.escape(p.name)}</span>'
                     f'<span class="doc-count">{pages_label(len(p.pages))}</span>')
        if full:
            lines.append(f'{i}\t<ul class="doc-pages doc-tree">')
            lines += render_doc_tree(p.tree, i + "\t\t")
            lines.append(f'{i}\t</ul>')
        else:
            lines.append(f'{i}\t<ul class="doc-pages">')
            for n in p.tree[:DOCS_INDEX_ITEMS]:
                lines.append(f'{i}\t\t<li><a href="docs/{n.first().slug}.html">'
                             f'{html.escape(n.name)}</a>'
                             f'{doc_badge(n)}{doc_date(n)}</li>')
            if len(p.tree) > DOCS_INDEX_ITEMS:
                more = len(p.tree) - DOCS_INDEX_ITEMS
                lines.append(f'{i}\t\t<li class="doc-more"><a href="archive.html#docs">'
                             f'{more} more</a></li>')
            lines.append(f'{i}\t</ul>')
        lines.append(f'{i}</li>')
    return lines


def doc_badge(node):
    if not node.children:
        return ""
    return f'<span class="doc-count">{len(node.pages())}</span>'


def doc_date(node):
    if node.children or not node.doc.updated:
        return ""
    return f'<time>{html.escape(node.doc.updated)}</time>'


def render_doc_tree(nodes, indent):
    lines = []
    for n in nodes:
        title = html.escape(n.name)
        link = (f'<a href="docs/{n.doc.slug}.html">{title}</a>' if n.doc
                else f'<span class="doc-group">{title}</span>')
        if n.children:
            lines.append(f'{indent}<li><details><summary>{link}{doc_badge(n)}</summary>')
            lines.append(f'{indent}\t<ul>')
            lines += render_doc_tree(n.children, indent + "\t\t")
            lines.append(f'{indent}\t</ul>')
            lines.append(f'{indent}</details></li>')
        else:
            lines.append(f'{indent}<li>{link}{doc_date(n)}</li>')
    return lines


def render_gists(gists, year_heading=None):
    i = LIST_INDENT
    if not gists:
        return [f'{i}<li class="gist-empty">No gists yet.</li>']
    lines, last_heading = [], None
    for g in gists:
        heading = year_heading(g.date) if year_heading else None
        if heading and heading != last_heading:
            lines.append(f'{i}<li class="year">{html.escape(heading)}</li>')
            last_heading = heading
        shown = "" if g.date == UNDATED else html.escape(g.date)
        lines.append(f'{i}<li><time>{shown}</time>'
                     f'<a href="gists/{g.slug}.html">{html.escape(g.title)}</a></li>')
    return lines


def year_heading(date):
    return None if date[:4] == "0000" else date[:4]


def splice(path, lines, start=ARTICLES_START, end=ARTICLES_END, required=True):
    data = path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in data else "\n"

    start_at = data.find(start)
    end_at = data.find(end)
    if start_at < 0 or end_at < 0 or end_at < start_at:
        if not required:
            print(f"note: {path.name} has no {start} / {end} lines; list not updated")
            return
        fail(f"{path.name} needs these two lines inside the list:\n"
             f"  {start}\n  {end}")

    line_start = data.rfind("\n", 0, end_at) + 1
    indent = data[line_start:end_at] if line_start > start_at else ""
    if indent.strip():
        indent = ""

    body = newline.join(lines) + newline if lines else ""
    new = data[: start_at + len(start)] + newline + body + indent + data[end_at:]
    write_if_changed(path, new)


# --- feed.xml -------------------------------------------------------------

def collect_feed_entries(articles, docs, gists):
    entries = []
    for a in articles:
        if a.date == UNDATED:
            continue
        if DATE_RE.fullmatch(a.date):
            entries.append(FeedEntry(a.date, f"{SITE_URL}/articles/{a.slug}.html",
                                     f"[Article] {a.title}", a.description))
        else:
            print(f"warning: articles/{a.slug} date '{a.date}' is not YYYY-MM-DD; "
                  f"left out of feed.xml")

    for g in gists:
        if g.date == UNDATED:
            continue
        if DATE_RE.fullmatch(g.date):
            entries.append(FeedEntry(g.date, f"{SITE_URL}/gists/{g.slug}.html",
                                     f"[Gist] {g.title}", g.description))
        else:
            print(f"warning: gists/{g.slug} date '{g.date}' is not YYYY-MM-DD; "
                  f"left out of feed.xml")

    undated_docs = []
    for d in docs:
        if not d.updated:
            undated_docs.append(f"docs/{d.slug}")
        elif DATE_RE.fullmatch(d.updated):
            title = f"[Doc] {d.project}: {d.title}" if d.project else f"[Doc] {d.title}"
            entries.append(FeedEntry(d.updated, f"{SITE_URL}/docs/{d.slug}.html",
                                     title, d.description))
        else:
            print(f"warning: docs/{d.slug} updated '{d.updated}' is not YYYY-MM-DD; "
                  f"left out of feed.xml")
    if undated_docs:
        print(f"note: {len(undated_docs)} doc(s) have no 'updated:' date and are left "
              f"out of feed.xml: {', '.join(undated_docs)}")

    entries.sort(key=lambda e: e.date, reverse=True)
    return entries[:FEED_LIMIT]


def write_feed(entries):
    esc = html.escape
    updated = f"{entries[0].date}T00:00:00Z" if entries else "1970-01-01T00:00:00Z"
    out = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom">',
        f"<title>{esc(SITE_TITLE)}</title>",
        f'<link href="{SITE_URL}/"/>',
        f'<link rel="self" href="{SITE_URL}/feed.xml"/>',
        f"<id>{SITE_URL}/</id>",
        f"<updated>{updated}</updated>",
        f"<author><name>{esc(SITE_AUTHOR)}</name></author>",
    ]
    for e in entries:
        out += [
            "<entry>",
            f"<title>{esc(e.title)}</title>",
            f'<link href="{e.url}"/>',
            f"<id>{e.url}</id>",
            f"<updated>{e.date}T00:00:00Z</updated>",
        ]
        if e.summary:
            out.append(f"<summary>{esc(e.summary)}</summary>")
        out.append("</entry>")
    out.append("</feed>")

    write_if_changed(FEED, "\n".join(out) + "\n")
    return len(entries)


# --- sitemap.xml and robots.txt -------------------------------------------

def write_sitemap(articles, docs, gists):
    pages = [(f"{SITE_URL}/", ""), (f"{SITE_URL}/archive.html", "")]
    pages += [(f"{SITE_URL}/articles/{a.slug}.html", a.date) for a in articles]
    pages += [(f"{SITE_URL}/docs/{d.slug}.html", d.updated) for d in docs]
    pages += [(f"{SITE_URL}/gists/{g.slug}.html", g.date) for g in gists]

    newest = max((day for _, day in pages if DATE_RE.fullmatch(day)), default="")
    pages[0] = (pages[0][0], newest)
    pages[1] = (pages[1][0], newest)

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, day in pages:
        out.append("<url>")
        out.append(f"<loc>{html.escape(url)}</loc>")
        if DATE_RE.fullmatch(day):
            out.append(f"<lastmod>{day}</lastmod>")
        out.append("</url>")
    out.append("</urlset>")
    write_if_changed(SITEMAP, "\n".join(out) + "\n")
    return len(pages)


def write_robots():
    lines = ["User-agent: *", "Allow: /", "Disallow: /gists/raw/", "Disallow: /docs/search.json",
             "", f"Sitemap: {SITE_URL}/sitemap.xml"]
    write_if_changed(ROBOTS, "\n".join(lines) + "\n")


# --- Main -----------------------------------------------------------------

def check_requirements():
    if not shutil.which("pandoc"):
        fail("pandoc not found. Install it, then open a NEW terminal window.")
    for path in (ARTICLES_TEMPLATE, FILTERS, INDEX):
        if not path.exists():
            fail(f"missing {path.relative_to(ROOT)}")
    if not ARTICLES_SRC.is_dir():
        fail(f"missing {ARTICLES_SRC.relative_to(ROOT)}")


def main():
    force = "--force" in sys.argv or "-f" in sys.argv
    check_requirements()

    articles, series_newest = collect_articles()
    link_series(articles, series_newest)
    built, errors = build_articles(articles, force)
    if errors:
        sys.exit(1)

    docs, projects, docs_built = [], [], 0
    docs_on = DOCS_SRC.is_dir()
    if docs_on:
        if not DOCS_TEMPLATE.exists():
            fail(f"missing {DOCS_TEMPLATE.relative_to(ROOT)}")
        docs, project_newest = collect_docs()
        projects = group_docs(docs, project_newest)
        docs_built, doc_errors = build_docs(projects, force)
        if doc_errors:
            sys.exit(1)
        write_search_index(projects)

    gists, gists_built = [], 0
    gists_on = GISTS_SRC.is_dir()
    if gists_on:
        if not GISTS_TEMPLATE.exists():
            fail(f"missing {GISTS_TEMPLATE.relative_to(ROOT)}")
        gists = collect_gists()
        gists_built, gist_errors = build_gists(gists, force)
        if gist_errors:
            sys.exit(1)

    sort_newest_first(articles)
    entries = collapse_series(articles)

    splice(INDEX, render_entries(entries[:INDEX_LIMIT]))
    if ARCHIVE.exists():
        splice(ARCHIVE, render_entries(entries, year_heading))
        archive_note = "archive.html updated"
    else:
        archive_note = "archive.html not found, skipped"

    if docs_on:
        by_date = sort_projects_by_date(projects)
        splice(INDEX, render_docs(by_date), DOCS_START, DOCS_END, required=False)
        if ARCHIVE.exists():
            splice(ARCHIVE, render_docs(by_date, full=True),
                   DOCS_START, DOCS_END, required=False)

    if gists_on:
        splice(INDEX, render_gists(gists[:GISTS_INDEX_LIMIT]), GISTS_START, GISTS_END, required=False)
        if ARCHIVE.exists():
            splice(ARCHIVE, render_gists(gists, year_heading), GISTS_START, GISTS_END, required=False)

    feed_count = write_feed(collect_feed_entries(articles, docs, gists))
    sitemap_count = write_sitemap(articles, docs, gists)
    write_robots()
    if "example.com" in SITE_URL:
        print("warning: SITE_URL in build.py is still the placeholder; "
              "feed links will be wrong until you set it")

    docs_note = (f"docs: {len(docs)} page(s), {docs_built} rebuilt"
                 if docs_on else "no docs_md/")
    gists_note = (f"gists: {len(gists)} page(s), {gists_built} rebuilt"
                  if gists_on else "no gists_md/")
    print(f"done: {len(articles)} article(s), {built} rebuilt, "
          f"index.html shows {min(len(entries), INDEX_LIMIT)} entries, {archive_note}, "
          f"feed.xml has {feed_count}, sitemap.xml has {sitemap_count}, "
          f"{docs_note}, {gists_note}")


if __name__ == "__main__":
    main()
