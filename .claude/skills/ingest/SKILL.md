---
name: ingest
description: >
  Scan raw/ and inbox/ for new files not yet ingested (per log.md) and run the
  full ingest pipeline on each. Handles PDFs via Marker, Office files (PPTX,
  DOCX, XLSX) via Marker, and web clips already in markdown. Use when the user
  says "ingest", "process new files", "check for new sources", or similar.
---

## Overview

This skill discovers unprocessed source files across `raw/` and `inbox/`,
converts them with the appropriate tool, and runs the full wiki ingest
pipeline from CLAUDE.md for each file. It processes one file at a time to
keep operations atomic and resumable.

## Arguments

- If a specific file path is given as argument, ingest only that file.
- If no argument is given, scan for all new files automatically.

## Step 1 — Discover new files

1. **Read `log.md`** to build a set of already-ingested source filenames.
2. **Scan these directories** for candidate files:
   - `inbox/` — any file type (move to correct `raw/` subfolder first)
   - `raw/pdfs/` — `.pdf` files
   - `raw/pptx/` — `.pptx` files
   - `raw/docx/` — `.docx` files
   - `raw/xlsx/` — `.xlsx` files
   - `raw/web/` — `.md` files (already converted, skip to Step 3)
3. **Filter out** any file whose name already appears in `log.md`.
4. **Report** the list of new files found and their types to the user.
   If no new files are found, tell the user and stop.
5. **Respect the batch limit**: do not process more than 20 files in a
   single session. If more are found, list them all but process only the
   first 20 and tell the user to resume for the rest.

## Step 2 — Convert source files

For each new file, convert based on file type:

### PDFs (`.pdf`) — ALWAYS use Marker

**Marker is mandatory for all English-language PDFs.** Do not skip Marker
to save time or use Claude's native PDF vision as a shortcut. The
converted markdown in `raw/md/` is a permanent vault artifact that the
user relies on for further research — it is not a disposable intermediate.

Use Claude's native PDF vision **only** when:
- The user explicitly requests it (e.g., "don't use Marker")
- The PDF is in a non-English language where Marker OCR may fail

**Windows path length workaround**: If the PDF filename is long (>80 chars),
copy it to `raw/md/tmp/<short-slug>.pdf` before running Marker, then
delete the temp copy after conversion. This avoids Windows 260-char path
limits when the base directory path is already long.

```bash
source .venv/Scripts/activate
marker_single raw/pdfs/<filename>.pdf --output_dir raw/md/
```

After Marker finishes:
1. Derive the **source slug**: lowercase filename, hyphens for spaces, no extension.
2. **Rename extracted images** by prepending the source slug:
   `<source-slug>_<original-image-name>` (e.g. `my-report_page_2_Figure_3.jpeg`).
3. **Move renamed images** to `raw/assets/`.
4. **Update image references** in the generated `.md` file to point to
   `../../assets/<new-filename>`.

### Office files (`.pptx`, `.docx`, `.xlsx`) — use Marker

```bash
source .venv/Scripts/activate
marker_single raw/<subdir>/<filename> --output_dir raw/md/
```

Where `<subdir>` is `pptx/`, `docx/`, or `xlsx/` as appropriate.

Apply the same post-processing as PDFs (rename images, move to assets,
fix references).

**PPTX-specific**: After conversion, also extract the narrative arc —
slide titles in order plus the key argument per section. Include this in
the source summary page as a `## Presentation Arc` section, as it is
often more valuable than the raw slide text.

### Web clips (`.md` in `raw/web/`) — no conversion needed

These are already markdown. Read them directly. Verify they have YAML
frontmatter with `source:` and `date_clipped:` fields. If missing, note
it in the source summary page.

## Step 3 — Run the wiki ingest pipeline

For each converted source, execute the full ingest pipeline from CLAUDE.md:

1. **Read** the converted `.md` file from `raw/md/<source-slug>/`.
2. **Analyze visuals**: For any images extracted by Marker (now in
   `raw/assets/`), use the **analyze-image** skill to produce structured
   descriptions. Use Claude Code's native vision via the Read tool —
   no external LLM calls.
3. **Write source summary page** to `wiki/sources/<source-slug>.md` with
   proper frontmatter (type, source_type, origin, date_ingested, domain).
   Include sections: Summary, Key Arguments/Findings, Notable Visuals,
   Key Entities, Contradictions or Open Questions, Related Wiki Pages.
4. **Update or create concept pages** in `wiki/concepts/` — add new info,
   cite the source, flag contradictions.
5. **Update or create entity pages** in `wiki/entities/` for significant
   people, organizations, projects, or products.
6. **Add wikilinks** between all related pages (source ↔ concepts ↔ entities).
7. **Append to `log.md`**:
   ```markdown
   ## [YYYY-MM-DD] ingest | <Source Title>
   - **Source**: <filename> (<page count or type>)
   - **Conversion**: Marker / direct read
   - **Wiki pages created**: <list>
   - **Wiki pages updated**: <list>
   ```
8. **Update `index.md`** with entries for new source, concept, and entity
   pages. Keep sorted alphabetically within each section.
9. **Suggest research questions** — present up to 3 questions for further
   investigation. Questions should explore the content of the ingested
   source in depth, and where connections to existing wiki pages exist,
   may explore relationships, contradictions, or complementary perspectives
   between topics.

## Inbox handling

If a file is found in `inbox/`:
1. Determine its type by extension.
2. **Move** it to the correct `raw/` subfolder (`raw/pdfs/`, `raw/pptx/`,
   `raw/docx/`, `raw/xlsx/`). Web clips (`.md`) go to `raw/web/`.
3. Then proceed with conversion and ingest as above.

## Epistemic integrity (non-negotiable)

These rules from CLAUDE.md apply to every page written or updated:

- **Source every claim.** Link to at least one source for non-trivial claims.
- **Separate facts from inferences.** Mark inferred content: `*(inferred)*`
- **Flag contradictions, never erase them.** Add both positions with sources.
- **Never invent content.** Use `[TODO: no source found]` for gaps.
- **Ingest is idempotent.** Never re-ingest a source already in `log.md`.

## What NOT to do

- Do not modify any file inside `raw/` after initial conversion and image processing
- Do not re-ingest a source already in `log.md`
- Do not call external LLM APIs — use Claude Code's native vision for images
- Do not pause for human review mid-ingest — run the full pipeline per file
- Do not create concept/entity pages for trivial mentions
- Do not process more than 20 files in a single session
- Do not skip visuals — analyze every chart, diagram, and table
