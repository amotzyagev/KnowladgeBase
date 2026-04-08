---
name: ingest-pdf
description: >
  Import and ingest a PDF into the Obsidian wiki vault. Handles the full
  pipeline: copy to raw/pdfs/, read the PDF using Claude's native vision,
  convert to markdown, create source summary page, update concept and entity
  pages, add wikilinks, and update log.md + index.md. Use this skill whenever
  the user asks to ingest, import, add, or process a PDF file — including
  phrases like "add this PDF to the wiki", "ingest this document", "process
  this file", or when a PDF path is provided with intent to incorporate it
  into the vault. Also triggers for batch processing PDFs from inbox/ or tmp/.
---

## Overview

This skill automates the full PDF ingest pipeline defined in CLAUDE.md. A
single invocation takes a PDF from wherever it lives on disk and produces
a fully cross-linked set of wiki pages — source summary, concepts, entities
— with all images analyzed inline and everything logged. The human reviews
afterwards; no mid-process pauses.

Instead of external conversion tools, this skill uses Claude Code's native
PDF reading (via the Read tool's vision capabilities) to read the document
directly and produce the markdown conversion itself. This means no external
dependencies — just Claude Code.

## Arguments

The skill accepts a PDF file path as its argument. The path can be:
- An absolute path anywhere on disk
- A relative path from the vault root
- A file already in `inbox/` or `raw/pdfs/`

If no argument is given, check `inbox/` for unprocessed PDFs.

## Pre-flight checks

Before doing any work:

1. **Read `log.md`** and check whether this PDF (by filename) has already
   been ingested. If it has, stop and tell the user — ingest is idempotent.
2. **Verify the PDF exists** at the given path.

No venv or external tool installation required.

## Step-by-step pipeline

### Step 1 — Copy PDF to raw/pdfs/

Copy (not move) the original PDF into `raw/pdfs/`. If the file came from
`inbox/`, move it instead (inbox is a drop zone, not permanent storage).
Never modify the original file.

### Step 2 — Read the PDF with Claude's native vision

Use the **Read tool** to read the PDF directly. The Read tool supports PDF
files and renders them through Claude's vision — text, images, charts,
diagrams, tables are all visible.

**Pagination for large PDFs:** The Read tool can handle at most 20 pages
per call. For PDFs longer than 20 pages:

```
Read file_path="raw/pdfs/<file>.pdf" pages="1-20"
Read file_path="raw/pdfs/<file>.pdf" pages="21-40"
Read file_path="raw/pdfs/<file>.pdf" pages="41-60"
... and so on until all pages are covered
```

As you read, build up a complete understanding of the document. Identify:

- **Title and metadata**: What is this document? Who published it? When?
- **Key arguments or findings**: The 3-7 most important claims or results
- **Concepts**: Technologies, methods, standards, architectures discussed
- **Entities**: People, organizations, products, projects mentioned
- **Domain**: Is this professional/work, research/learning, or both?
- **Notable visuals**: Charts, diagrams, tables, architecture figures —
  analyze them inline as you encounter them (see Step 3)

### Step 3 — Analyze visuals inline

As you read each page range, analyze every significant visual element you
encounter using the analyze-image skill's strategy:

- **Charts/graphs**: State chart type, extract data values, note trends
- **Tables**: Convert to markdown table syntax, preserve all data
- **Diagrams/flowcharts**: List components, describe relationships with
  arrows (ComponentA → ComponentB)
- **Formulas**: Convert to LaTeX or plain description
- **Architecture figures**: Describe blocks, interfaces, data flows

Record these descriptions — they go into the source summary page under
`## Notable Visuals`. If a visual contains data relevant to a concept
page, note that for Step 6.

Unlike Marker-based conversion, images are not extracted as separate files.
Instead, the visual content is captured as structured text descriptions
directly in the wiki pages, which is often more useful for cross-referencing
and search than standalone image files.

### Step 4 — Write converted markdown to raw/md/

Derive the **source slug** from the PDF filename: lowercase, hyphens for
spaces, strip extension. Example: `Synopsys D2D UCIe Interface IP Solution.pdf`
becomes `synopsys-d2d-ucie-interface-ip-solution`.

Create `raw/md/<source-slug>/` and write `<source-slug>.md` inside it.
This markdown file should faithfully represent the document's content:
- Preserve the document's heading structure
- Convert tables to markdown table syntax
- Describe visual elements inline (from Step 3)
- Maintain the document's logical flow and section organization

This converted file serves as the persistent, searchable text version of
the PDF in the vault — similar to what Marker would produce, but without
separate image files.

### Step 5 — Create source summary page

Write `wiki/sources/<source-slug>.md` with this structure:

```yaml
---
type: source
source_type: pdf
origin: <original filename>
date_ingested: <today YYYY-MM-DD>
domain: <professional | research | both>
---
```

Sections to include:
- **Summary** — One paragraph overview of the document
- **Key Arguments / Findings** — Bulleted list of the most important points
- **Notable Visuals** — Structured descriptions of charts, diagrams, tables
  from Step 3 (since images aren't extracted as files, these text
  descriptions are the primary record of visual content)
- **Key Entities** — People, companies, products mentioned, linked to
  entity pages
- **Contradictions or Open Questions** — Anything that conflicts with
  existing wiki content or remains unresolved
- **Related Wiki Pages** — Links to relevant concept/entity pages

### Step 6 — Update concept pages

For each significant concept found in the source:

- **If a concept page exists** in `wiki/concepts/`: read it, then add new
  information from this source. Update the `sources` list in frontmatter.
  If new information contradicts existing content, add a `## Contradictions`
  section — never silently overwrite.
- **If no page exists**: create `wiki/concepts/<concept-slug>.md` with the
  standard format from CLAUDE.md. Only create pages for concepts with
  enough substance — a passing mention doesn't warrant a dedicated page.

Always cite the source: `(per [[<source-slug>]])` or similar attribution.

### Step 7 — Update entity pages

Same pattern as concepts but for `wiki/entities/`. Create or update pages
for significant people, organizations, projects, or products. Use entity
frontmatter format from CLAUDE.md.

### Step 8 — Add wikilinks

Cross-link everything:
- Source page → concept and entity pages it references
- Concept pages → related concepts and the new source
- Entity pages → concepts they relate to and the new source
- Existing pages that discuss topics covered by the new source → link back

Use `[[page-name]]` Obsidian wikilink syntax throughout.

### Step 9 — Update log.md

Append to `log.md`:

```markdown
## [YYYY-MM-DD] ingest | <Source Title>
- **Source**: <filename> (<page count> pages)
- **Conversion**: Claude Code native PDF reading (no external tools)
- **Wiki pages created**: <list of new pages>
- **Wiki pages updated**: <list of updated pages>
```

### Step 10 — Update index.md

Add entries for:
- The new source summary page under `## Sources`
- Any new concept pages under `## Concepts`
- Any new entity pages under `## Entities`

Keep the index sorted alphabetically within each section.

## Epistemic integrity (non-negotiable)

These rules come from CLAUDE.md and apply to every page written or updated:

- **Source every claim.** Concept and entity pages must link to at least one
  source for any non-trivial claim.
- **Separate facts from inferences.** If something is inferred rather than
  explicitly stated, mark it: `*(inferred)*`
- **Flag contradictions, never erase them.** If new info contradicts existing
  wiki content, add both positions with their sources. Do not silently overwrite.
- **Never invent content.** If a gap exists, mark it `[TODO: no source found]`
  rather than filling it with plausible-sounding content.

## What NOT to do

- Do not modify any file inside `raw/` after the initial markdown conversion
- Do not re-ingest a source already in `log.md`
- Do not call external LLM APIs — use Claude Code's native vision
- Do not pause for human review mid-ingest — run the full pipeline
- Do not create concept/entity pages for trivial mentions
- Do not skip visuals — analyze every chart, diagram, and table you see
