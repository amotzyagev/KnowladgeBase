---
name: lint
description: >
  Health-check the wiki for structural issues. Scans for orphan pages, unsourced
  claims, contradictions, missing index entries, stale references, and concepts
  that deserve their own page. Use when the user says "lint", "check the wiki",
  "health check", or similar.
---

## Overview

This skill audits the wiki for structural and epistemic integrity issues.
It produces a checklist report — it never silently fixes contradictions or
removes content. The user reviews findings and decides what to act on.

## Arguments

- No arguments required. Lints the entire wiki.
- If a specific subdirectory or page is given as argument, limit the scan
  to that scope (e.g., `/lint wiki/concepts/`).

## Step 1 — Load the wiki graph

1. **Read `index.md`** to get the full catalog of wiki pages.
2. **Read all wiki pages** in `wiki/concepts/`, `wiki/entities/`,
   `wiki/sources/`, and `wiki/synthesis/` — collect their frontmatter,
   wikilinks, and source references.
3. **Build a link map**: for each page, record outbound `[[wikilinks]]`
   and compute inbound links from other pages.

## Step 2 — Orphan detection

Find **concept and entity pages with no inbound links** — no other wiki
page links to them.

- Source pages and synthesis pages are excluded from this check (they are
  leaf nodes by design).
- Report each orphan with its path.

## Step 3 — Unsourced claims

Scan concept and entity pages for **significant claims that lack a source
reference**.

A claim is considered unsourced if:
- The page's `sources:` frontmatter list is empty or missing, OR
- A section contains factual statements but no `[[wikilink]]` to a source
  page and no inline citation.

Do not flag definitions or widely-known facts. Focus on specific technical
claims, data points, and non-obvious assertions.

## Step 4 — Contradiction scan

Look for **contradictions between pages**:

1. Identify concepts or entities that appear on multiple pages.
2. Compare what each page says about them.
3. Flag cases where pages make conflicting claims (different numbers,
   opposing conclusions, incompatible descriptions).

Report both positions and their source pages. **Never resolve
contradictions silently** — surface them for the user.

## Step 5 — Missing concept pages

Find **concepts mentioned in `[[wikilinks]]` across multiple pages but
lacking their own dedicated page** in `wiki/concepts/`.

- Only flag concepts linked from 2+ different pages — a single mention
  does not warrant a dedicated page.
- Check that the link target does not exist as a page anywhere in `wiki/`.

## Step 6 — Index completeness

Check that **every wiki page has an entry in `index.md`**:

1. Glob all `.md` files in `wiki/` subdirectories.
2. For each file, check if `index.md` contains a reference to it.
3. Report any pages missing from the index.

Also check the reverse: flag any `index.md` entries that point to pages
that no longer exist.

## Step 7 — Stale references

Find **references to raw files that no longer exist**:

1. Scan source pages for `origin:` frontmatter values.
2. Check that the referenced file exists in `raw/`.
3. Report any broken references.

Also check for converted markdown files in `raw/md/` that reference
images no longer present in `raw/assets/`.

## Step 8 — Report

Present findings as a structured checklist, grouped by category:

```markdown
## Wiki Lint Report — YYYY-MM-DD

### Orphan pages (no inbound links)
- [ ] `wiki/concepts/example.md` — not linked from any other page

### Unsourced claims
- [ ] `wiki/concepts/example.md` — section "Key Properties" has no source citations

### Contradictions
- [ ] **topic**: Page A says X (source: ...), Page B says Y (source: ...)

### Missing concept pages
- [ ] `[[some-concept]]` — linked from 3 pages but has no dedicated page

### Missing from index.md
- [ ] `wiki/synthesis/example.md` — exists but not in index

### Stale references
- [ ] `wiki/sources/example.md` — origin file `raw/pdfs/example.pdf` not found
```

If a category has no issues, show it with a checkmark:
`### Orphan pages — all clear`

## Step 9 — Log the operation

Append to `log.md`:
```markdown
## [YYYY-MM-DD] lint | wiki health check
- **Issues found**: <count by category>
- **Pages scanned**: <total>
```

## What NOT to do

- Do not fix contradictions — only report them
- Do not delete or modify any wiki pages
- Do not modify any file in `raw/`
- Do not create new concept/entity pages to fill gaps — only report them
- Do not skip categories even if they seem unlikely to have issues
