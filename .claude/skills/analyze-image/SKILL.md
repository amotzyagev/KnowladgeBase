---
name: analyze-image
description: >
  Analyzes images extracted from source documents (PDFs, PPTXs) during wiki
  ingest. Use when encountering image files in raw/assets/ that belong to a
  source being ingested. Produces structured descriptions for wiki pages.
---

## Purpose

When ingesting a source, Marker extracts images into raw/assets/. This skill
defines how to analyze each image and produce descriptions that make the wiki
useful — not vague captions, but structured content Claude Code can reason over.

## Step-by-step

**1. Identify what type of image it is:**
- Chart or graph (bar, line, pie, scatter, etc.)
- Table in image form
- Diagram or flowchart
- Screenshot or UI
- Photo or illustration
- Formula or equation

**2. Apply the correct extraction strategy:**

**Charts and graphs:**
- State chart type
- Extract all data values explicitly: labels + numbers
- Note the trend or key insight (peak, dip, outlier, comparison)
- Example output:
  > Bar chart — Monthly active users Jan–Jun 2025:
  > Jan 12k, Feb 14k, Mar 19k, Apr 18k, May 22k, Jun 31k
  > Trend: steady growth with acceleration in Jun

**Tables in image form:**
- Convert to markdown table syntax
- Preserve all rows, columns, and headers
- Note any merged cells or footnotes

**Diagrams and flowcharts:**
- List all nodes/components
- Describe relationships and direction of flow
- Use plain text arrows: ComponentA → ComponentB → ComponentC
- Note any decision points or branches

**Formulas and equations:**
- Convert to LaTeX if possible
- If not, describe in plain language what the formula computes

**Photos and illustrations:**
- One-sentence description
- Note relevance to the surrounding source text

**3. Always add context:**
State which source file this image came from and, if determinable,
which section or slide it appeared in.

**4. Output placement:**
- Add the description to the `## Notable Images & Charts` section
  of the source summary page in wiki/sources/
- If the image contains data or concepts relevant to an existing
  concept page, add a condensed version there too with a link back
  to the source summary

## What not to do

- Do not write vague captions like "a chart showing data" or "diagram of the system"
- Do not skip images because they seem decorative — assess first
- Do not store descriptions only as image alt-text; they must appear in wiki prose
- Do not hallucinate values — if a number is unclear, write [unclear] not a guess