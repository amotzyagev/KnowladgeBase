---
name: brainstorm
description: >
  Start a brainstorm conversation grounded in the wiki knowledge base.
  Use when the user types /brainstorm followed by a topic or question.
  Searches wiki pages and raw sources like /Q, but presents findings
  conversationally instead of filing a wiki page. Proactively suggests
  saving to wiki when the brainstorm reaches a valuable conclusion.
---

## Overview

This skill starts an **open-ended brainstorm session** grounded in the
wiki knowledge base. It searches existing wiki pages and raw sources the
same way `/Q` does, but instead of immediately filing a synthesis page,
it presents findings conversationally — inviting follow-up questions,
challenges, and exploration. When the conversation reaches a valuable
conclusion, it proactively suggests saving the result as a wiki page.

## Arguments

The topic or question to brainstorm about, passed as the argument string.
Example: `/brainstorm How could chiplet architectures change the memory hierarchy?`

## Step 1 — Identify relevant pages

1. **Read `index.md`** to find wiki pages relevant to the topic.
2. Search `wiki/concepts/`, `wiki/entities/`, `wiki/sources/`, and
   `wiki/synthesis/` for pages whose titles or content match the query
   terms (use Grep if needed).

## Step 2 — Read wiki pages

1. Read all identified pages in full.
2. Note which claims have source citations and which do not.

## Step 3 — Assess data sufficiency

After reading wiki pages, judge whether the available information is
sufficient to ground the brainstorm.

**If wiki pages are insufficient:**

1. Identify relevant raw source files — check `sources:` frontmatter on
   wiki pages for their origin files, and scan `raw/md/` and `raw/web/`
   for additional matches.
2. Read those raw sources for additional detail.

**If still insufficient after checking raw sources:**

- Proceed with what is available, but tell the user which areas have
  thin coverage so they can factor that into the conversation.

## Step 4 — Present findings conversationally

1. Compose a clear, well-structured initial response grounded in what
   the wiki knows about this topic.
2. Cite specific wiki pages using `[[wikilinks]]` so the user can
   follow references.
3. Where raw source files were used directly, reference them by filename.
4. Follow epistemic integrity rules from CLAUDE.md:
   - Source every significant claim
   - Separate facts from inferences (mark with `*(inferred)* `)
   - Flag contradictions, never erase them
5. **End with an invitation** — pose a follow-up question, highlight a
   tension worth exploring, or suggest an angle the user might not have
   considered. The goal is to start a conversation, not deliver a report.

## Step 5 — Continue the conversation

As the brainstorm continues:
- Stay grounded in wiki content and raw sources — pull in additional
  pages as new sub-topics arise.
- Challenge assumptions when the wiki evidence supports a different view.
- Track which insights are well-sourced vs. speculative.

## Step 6 — Suggest saving when valuable

When the brainstorm reaches a valuable conclusion — for example:
- A clear thesis or framework has emerged
- A non-obvious connection between concepts was established
- The user confirms a useful insight or says something like "that's interesting"
- A concrete decision or next step was identified

**Proactively suggest** saving the brainstorm to the wiki:
> "This looks like it reached a good stopping point — want me to save
> the key takeaways as a wiki page?"

## Step 7 — Save to wiki (on user approval)

Only execute this step if the user agrees to save, or explicitly asks
to save at any point during the conversation.

1. **Write** a distilled summary (not a transcript) to
   `wiki/synthesis/<topic-slug>.md` with frontmatter:
   ```yaml
   ---
   type: synthesis
   origin: brainstorm
   query: "<the original topic or question>"
   date: YYYY-MM-DD
   sources_consulted: [list of wiki pages and raw files referenced]
   partial: true | false
   ---
   ```
2. Add `[[wikilinks]]` from the synthesis page to all referenced wiki pages.
3. **Append** to `log.md`: `## [YYYY-MM-DD] brainstorm | <topic summary>`
4. **Update** `index.md` with a one-line entry for the new synthesis page.
5. If the brainstorm surfaced new knowledge worth persisting beyond the
   synthesis page, update or create relevant concept or entity pages in
   `wiki/concepts/` and `wiki/entities/`.

## What NOT to do

- Do not file a wiki page automatically — wait for the user to agree
- Do not write a transcript of the conversation — distill key conclusions
- Do not invent content that goes beyond what the wiki and sources support
- Do not silently resolve contradictions discovered during brainstorming —
  surface them as part of the conversation
