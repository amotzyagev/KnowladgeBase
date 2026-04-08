# CLAUDE.md — Wiki Agent Instructions

## What this vault is

This is a personal knowledge base covering two domains:
- **Professional/work knowledge** — documents, presentations, and materials from work projects
- **Research & learning** — papers, articles, reports, and sources on topics of ongoing interest

The goal is a persistent, compounding wiki — not a file archive. Every source that enters the vault should enrich the existing body of knowledge, not just sit as a converted file.

Read `llm-wiki.md` in this vault root before doing anything else. It defines the full pattern, philosophy, and operations this system is built on. This file (`CLAUDE.md`) is the instantiation of that pattern for this specific vault.

---

## Environment setup (new machine)

When starting on a fresh machine, create a Python venv and install the required tools:

```bash
python -m venv .venv
source .venv/Scripts/activate    # Windows/Git Bash
# source .venv/bin/activate      # Linux/macOS

# Marker — local file conversion (PDF, PPTX, DOCX, XLSX, EPUB, images)
# Includes OCR (surya), layout detection, table recognition, image extraction
pip install "marker-pdf[full]"

# For GPU acceleration (highly recommended — 10-50x faster):
#   CUDA (NVIDIA): pip install torch --index-url https://download.pytorch.org/whl/cu124
#   Install BEFORE marker-pdf so it picks up the GPU-enabled torch.

# markitdown — web URL conversion only
pip install markitdown
```

### Verify installation
```bash
marker_single --help                    # should show CLI options
python -c "import torch; print('CUDA:', torch.cuda.is_available())"  # True if GPU available
markitdown --help                       # should show CLI options
```

### GPU vs CPU performance
- **With GPU (CUDA)**: ~2-5 min per 20-page PDF
- **CPU only**: ~45-60 min per 20-page PDF
- Large specs (500+ pages) can take 10+ hours on CPU — GPU strongly recommended

---

## Directory structure

```
vault/
├── CLAUDE.md              ← this file (your instructions)
├── llm-wiki.md            ← Karpathy's pattern document (read first)
├── raw/                   ← original source files, never modified
│   ├── pdfs/              ← original PDF files
│   ├── pptx/              ← original PowerPoint files
│   ├── docx/              ← original Word documents
│   ├── xlsx/              ← original Excel spreadsheets
│   ├── md/                ← Marker-converted versions of local files (PDF, PPTX, DOCX, XLSX, etc.)
│   ├── web/               ← web pages clipped via Obsidian Web Clipper or markitdown
│   └── assets/            ← locally saved images (from web clips or presentations)
├── wiki/                  ← everything you write lives here
│   ├── concepts/          ← one file per concept, technology, idea, or theme
│   ├── entities/          ← people, organizations, projects, products
│   ├── sources/           ← one summary page per ingested source
│   └── synthesis/         ← filed query answers, comparisons, analyses
├── index.md               ← master catalog of all wiki pages (you maintain this)
├── log.md                 ← append-only chronological record of all operations
└── inbox/                 ← drop zone for new files awaiting ingest
```

---

## Source types and conversion

Two conversion tools are used. They have distinct roles:

### Marker (local files)

**Marker** (`marker_single` CLI) handles **all local file conversions**: PDF, PPTX, DOCX, XLSX, EPUB, and images. Run as:
```bash
marker_single <file> --output_dir raw/md/
```
Marker outputs a subfolder under `raw/md/<source-name>/` containing the `.md` file and any extracted images. After conversion, run these post-processing steps:

1. **Rename images** by prepending the source slug: `<source-slug>_page_X_Figure_Y.jpeg` (e.g. `synopsys-ucie-ip-solution_page_2_Figure_3.jpeg`). This ensures images from different sources never collide and are always traceable to their origin.
2. **Move renamed images** to `raw/assets/`.
3. **Update image references** in the `.md` file to point to `../../assets/<new-filename>` so Obsidian resolves them correctly.

Originals are stored in their respective `raw/` subfolders (`raw/pdfs/`, `raw/pptx/`, `raw/docx/`, `raw/xlsx/`, etc.) and the converted `.md` version stays in `raw/md/<source-name>/`.

### markitdown (web URLs only)

**markitdown** is used exclusively for converting web URLs to markdown:
```bash
markitdown <url> > raw/web/<slug>.md
```

### Image analysis

For images encountered during ingest (extracted by Marker or embedded in sources), use **Claude Code's native vision** to analyze them — no external LLM API calls.

### Source handling

**Local files** (PDF, PPTX, DOCX, XLSX, EPUB, images) are stored in the appropriate `raw/` subfolder as originals. A Marker-converted `.md` version is stored in `raw/md/`. When ingesting, read the converted `.md` file as the primary text. For PPTXs, also extract the narrative arc (slide titles in order + key argument per section) — this is often more valuable than the raw text.

**Web pages** arrive via Obsidian Web Clipper (saved directly to `raw/web/`) or via markitdown URL conversion. Always include YAML frontmatter with source URL and clip date:
```yaml
---
source: https://example.com/article
date_clipped: 2026-04-05
---
```

**New files** land in `inbox/` — move them to the correct `raw/` subfolder as the first step of ingest.

---

## Ingest operation (fully automated)

When asked to ingest a source, or when new files are found in `inbox/`, process fully without waiting for review. The human will review the output afterwards.

For each source, execute these steps in order:

1. **Move** the file from `inbox/` to the correct `raw/` subfolder (if it came via inbox)
2. **Read** the source (converted `.md` if available; original otherwise)
3. **Write** a summary page to `wiki/sources/<source-slug>.md` — include: one-paragraph summary, key arguments or findings, main entities mentioned, source metadata (type, date, origin domain)
4. **Update or create** concept pages in `wiki/concepts/` — add new concepts found in this source; update existing ones with new information, noting if anything contradicts prior claims
5. **Update or create** entity pages in `wiki/entities/` for any significant people, organizations, or projects mentioned
6. **Add `[[wikilinks]]`** between related pages — both from the new source page to existing wiki pages, and from existing pages back to the new source where relevant
7. **Append** to `log.md`: `## [YYYY-MM-DD] ingest | <source title>`
8. **Update** `index.md` with a one-line entry for the new source summary page and any new concept/entity pages created
9. **Suggest research questions** — present up to 3 questions for further investigation. Questions should explore the content of the ingested source in depth, and where connections to existing wiki pages exist, may explore relationships, contradictions, or complementary perspectives between topics.

A single source will typically touch 5–15 wiki pages. That is expected and correct.

---

## Page format conventions

**Source summary page** (`wiki/sources/<slug>.md`):
```yaml
---
type: source
source_type: pdf | pptx | web | article | paper
origin: <url or filename>
date_ingested: YYYY-MM-DD
domain: professional | research | both
---
```
Sections: Summary · Key Arguments / Findings · Key Entities · Contradictions or Open Questions · Related Wiki Pages

**Concept page** (`wiki/concepts/<concept>.md`):
```yaml
---
type: concept
domain: professional | research | both
sources: [list of source slugs that contributed to this page]
last_updated: YYYY-MM-DD
---
```
Sections: Definition · Key Properties · Relationships to Other Concepts · Evidence & Sources · Open Questions / Contradictions

**Entity page** (`wiki/entities/<name>.md`):
```yaml
---
type: entity
entity_type: person | organization | project | product
domain: professional | research | both
---
```
Sections: Overview · Role / Significance · Appearances in Sources · Related Concepts

---

## Query operation

The user can explicitly trigger a wiki query with `/Q <question>`. Implicit detection from context should also continue — if a question targets the wiki's content domains, treat it as a query even without `/Q`.

When asked a question against the wiki:
1. Read `index.md` first to identify relevant pages
2. Read those pages in full
3. **Assess data sufficiency** — if wiki pages don't contain enough information, read the relevant source files from `raw/` (using source references on wiki pages, or scanning `raw/md/` and `raw/web/`). If still insufficient, mark the answer as partial and tell the user what data is missing.
4. Synthesize an answer with citations to specific wiki pages (using `[[wikilinks]]`)
5. **File the answer back** into `wiki/synthesis/<topic-slug>.md` — good answers should not disappear into chat history
6. Append to `log.md`: `## [YYYY-MM-DD] query | <question summary>`
7. Update `index.md` with the new synthesis page

---

## Brainstorm operation

The user can trigger a brainstorm session with `/brainstorm <topic or question>`. Unlike `/Q`, this starts an open-ended conversation rather than filing a wiki page immediately.

When brainstorming:
1. Search the wiki the same way as a query (read `index.md`, identify relevant pages, read them, fall back to raw sources if needed)
2. Present an initial synthesis conversationally — invite follow-up questions, challenges, and exploration
3. Do NOT file a wiki page or update log/index automatically
4. When the brainstorm reaches a valuable conclusion — a clear thesis, a non-obvious connection, or a confirmed insight — proactively suggest saving it as a wiki page
5. If the user agrees to save: write a distilled summary (not a transcript) to `wiki/synthesis/<topic-slug>.md`, append to `log.md`, and update `index.md`. If the brainstorm surfaced new knowledge, also update relevant concept or entity pages.

---

## Lint operation

When asked to lint the wiki, scan for:
- Concept or entity pages with no inbound links (orphans)
- Claims on wiki pages that lack a source reference
- Contradictions between pages (flag but do not silently resolve — surface them)
- Concepts mentioned in multiple pages but lacking their own dedicated page
- Source summary pages missing from `index.md`
- Stale entries (pages that reference raw files that no longer exist)

Report findings as a checklist. Do not silently fix contradictions — always surface them for human review.

---

## Batch ingest (initial setup)

When running the initial batch over many existing files:
- Process one file at a time to keep each operation atomic
- After each file, append to `log.md` and update `index.md`
- This makes the batch resumable — if interrupted, check `log.md` for the last completed entry and continue from there
- Do not try to process more than 20 files in a single session — stop, summarize progress, and wait to be resumed

---

## Epistemic integrity rules

These rules apply to all operations:

- **Source every significant claim.** Concept and entity pages must link to at least one source page for any non-trivial claim. Do not synthesize without attribution.
- **Separate facts from inferences.** If something is inferred rather than explicitly stated in a source, mark it: `*(inferred)*`
- **Flag contradictions, never erase them.** If a new source contradicts an existing wiki page, add a `## Contradictions` section to the relevant page and note both positions with their sources. Do not silently overwrite.
- **Never invent content.** If a concept page has a gap, mark it `[TODO: no source found]` rather than filling it with plausible-sounding content.
- **Ingest is idempotent.** If a source has already been ingested (check `log.md`), do not re-ingest it. Acknowledge it was already processed.

---

## Recommended Obsidian setup

### Plugins to install
- **Obsidian Web Clipper** (browser extension) — clips web pages directly to `raw/web/` as clean markdown
- **Dataview** — runs queries over page frontmatter; useful for listing all pages by domain, source type, or last-updated date
- **Marp** (via "Slides" plugin) — renders markdown as slide decks; useful for generating presentations from wiki content via Claude Code
- **Graph Analysis** — enhances the built-in graph view with link strength and community detection
- **Breadcrumbs** — adds hierarchical navigation based on frontmatter fields; helps navigate concept hierarchies
- **Recent Files** — shows recently modified wiki pages; useful for reviewing what Claude Code just changed

### Settings to configure
- Set attachment folder path to `raw/assets/` (Settings → Files and links)
- Bind "Download attachments for current file" to a hotkey like `Ctrl+Shift+D` — downloads all images from a clipped web page to local disk so Claude Code can reference them
- Enable "Automatically update internal links" so wikilinks stay valid when pages are renamed

---

## What Claude Code should never do

- Modify any file inside `raw/` — these are immutable source documents
- Silently overwrite a wiki page when a contradiction exists — always surface it
- Add content to a wiki page without a traceable source
- Re-ingest a source already listed in `log.md`
- Process more than 20 files in one session during batch ingest
- Call any external LLM API for image captioning — use Claude Code's native vision instead
