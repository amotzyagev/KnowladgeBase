---
name: Q
description: >
  Query the wiki knowledge base. Use when the user types /Q followed by a
  question, or when a question clearly targets the wiki's content domains.
  Searches wiki pages, falls back to raw sources if needed, synthesizes an
  answer, and files it to wiki/synthesis/.
---

## Overview

This skill runs a **query operation** against the wiki knowledge base.
It answers questions by searching existing wiki pages, falling back to raw
source files when wiki coverage is insufficient, and filing the synthesized
answer as a permanent wiki page.

## Arguments

The question to answer, passed as the argument string.
Example: `/Q What is UCIe and how does it relate to chiplet architectures?`

## Step 1 — Identify relevant pages

1. **Read `index.md`** to find wiki pages relevant to the question.
2. Search `wiki/concepts/`, `wiki/entities/`, `wiki/sources/`, and
   `wiki/synthesis/` for pages whose titles or content match the query
   terms (use Grep if needed).

## Step 2 — Read wiki pages

1. Read all identified pages in full.
2. Note which claims have source citations and which do not.

## Step 3 — Assess data sufficiency

After reading wiki pages, judge whether the available information is
sufficient to answer the question thoroughly.

**If wiki pages are insufficient:**

1. Identify relevant raw source files — check `sources:` frontmatter on
   wiki pages for their origin files, and scan `raw/md/` and `raw/web/`
   for additional matches.
2. Read those raw sources for additional detail.

**If still insufficient after checking raw sources:**

- Proceed with the best answer possible, but clearly mark it as
  **partial** at the top of the synthesis page.
- Tell the user what information is missing or what additional sources
  would be needed for a complete answer.

## Step 4 — Synthesize the answer

1. Compose a clear, well-structured answer.
2. Cite specific wiki pages using `[[wikilinks]]`.
3. Where raw source files were used directly, reference them by filename.
4. Follow epistemic integrity rules from CLAUDE.md:
   - Source every significant claim
   - Separate facts from inferences (mark with `*(inferred)*`)
   - Flag contradictions, never erase them

## Step 5 — File the answer

1. Write the answer to `wiki/synthesis/<topic-slug>.md` with frontmatter:
   ```yaml
   ---
   type: synthesis
   query: "<the original question>"
   date: YYYY-MM-DD
   sources_consulted: [list of wiki pages and raw files read]
   partial: true | false
   ---
   ```
2. Add `[[wikilinks]]` from the synthesis page to all referenced wiki pages.

## Step 6 — Update log and index

1. **Append** to `log.md`: `## [YYYY-MM-DD] query | <question summary>`
2. **Update** `index.md` with a one-line entry for the new synthesis page.
