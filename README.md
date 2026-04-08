# LLM Wiki — Obsidian + Claude Code Knowledge Base

## About

This project is a personal knowledge base built on Andrej Karpathy's **LLM Wiki** pattern. The idea: instead of asking an LLM the same questions over and over, you feed it source documents once and it compiles the knowledge into a structured, cross-linked wiki that compounds over time.

**Claude Code** acts as the librarian — it reads sources, writes wiki pages, maintains cross-references, flags contradictions, and answers questions. **Obsidian** is your reading and browsing interface — you view the wiki graph, navigate links, and review what Claude produced.

## Quick Start

1. Clone this repo
2. Run `python setup_venv.py` (or `python setup_venv.py --full` for exact pinned versions)
3. Open the folder as an Obsidian vault
4. Start Claude Code in the vault directory
5. Drop files into `inbox/` and run `/ingest`

## How It Works

The vault has three layers:

1. **Raw sources** (`raw/`) — Original documents (PDFs, PowerPoints, web articles). These are never modified.
2. **Wiki** (`wiki/`) — Structured markdown pages maintained by Claude Code: concept definitions, entity profiles, source summaries, and synthesized answers.
3. **Schema** (`CLAUDE.md`) — Instructions that tell Claude Code how to process sources and maintain the wiki.

When a new source enters the vault, Claude Code reads it, extracts knowledge, and weaves it into existing wiki pages — updating concepts, adding entities, and linking everything together. A single source typically touches 5-15 wiki pages.

## Usage

### Adding Sources

There are three ways to bring sources into the vault:

| Method | Where | How |
|--------|-------|-----|
| **Drop files** | **Obsidian / File Explorer** | Place PDF, PPTX, DOCX, or XLSX files into the `inbox/` folder |
| **Clip web pages** | **Browser (Obsidian Web Clipper)** | Use the Web Clipper browser extension to save articles directly to `raw/web/` |
| **Convert a URL** | **Claude Code** | Ask Claude Code to fetch and convert a URL using markitdown |

### Ingesting Sources

Once sources are in the vault, tell Claude Code to process them:

**In Claude Code**, type:
```
/ingest
```

Claude Code will automatically:
- Convert files to markdown (Marker for PDFs; python-pptx, python-docx, openpyxl for Office files)
- Create a source summary page in `wiki/sources/`
- Create or update concept pages in `wiki/concepts/`
- Create or update entity pages in `wiki/entities/`
- Add wikilinks between all related pages
- Log the operation in `log.md` and update `index.md`
- Suggest follow-up research questions

**In Obsidian**, review the output:
- Open the graph view to see new connections
- Browse updated concept and entity pages
- Check `log.md` to see what was processed

### Asking Questions

**In Claude Code**, type:
```
/Q What is the relation between two blocks in my design?
```

Claude Code will search the wiki, read relevant pages (falling back to raw sources if needed), and synthesize an answer with citations. The answer is saved to `wiki/synthesis/` so it persists beyond the chat session.

**In Obsidian**, browse `wiki/synthesis/` to review filed answers and follow the wikilinks to dig deeper.

### Brainstorming

**In Claude Code**, type:
```
/brainstorm How could my architectures change affect the efficiency?
```

Claude Code will search the wiki the same way as `/Q`, but instead of filing a page it starts an open-ended conversation — grounded in your wiki's knowledge, inviting follow-ups and exploration. When the brainstorm reaches a valuable conclusion, Claude Code will suggest saving the key takeaways as a wiki page.

**In Obsidian**, if saved, browse `wiki/synthesis/` to review the distilled result.

### Maintaining the Wiki

**In Claude Code**, type:
```
/lint
```

Claude Code will health-check the wiki, scanning for orphan pages, unsourced claims, contradictions, missing index entries, stale references, and concepts that deserve their own page. It reports a structured checklist — it never silently fixes issues.

**In Obsidian**, review the checklist and decide what to act on.

## Installation

### Prerequisites

- [Obsidian](https://obsidian.md/) (free)
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (Anthropic CLI)
- Python 3.10+

### Python Environment

Open a terminal in the vault root and run:

```bash
python setup_venv.py
```

This creates a `.venv` and installs core packages (`marker-pdf[full]`, `markitdown`, `anthropic`).

For exact version pinning (recommended for reproducibility):
```bash
python setup_venv.py --full
```

For GPU-accelerated PDF conversion (10-50x faster), install CUDA PyTorch **before** running setup:
```bash
python -m venv .venv
source .venv/Scripts/activate    # Windows / Git Bash
# source .venv/bin/activate      # Linux / macOS
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements-core.txt
```

### Obsidian Plugins

Install these from Obsidian's community plugin browser:

- **Obsidian Web Clipper** (browser extension) — clip web articles to `raw/web/`
- **Dataview** — query wiki pages by frontmatter metadata
- **Graph Analysis** — enhanced graph view with link strength
- **Recent Files** — quickly see what Claude Code just changed

In Obsidian settings, set the attachment folder path to `raw/assets/` (Settings > Files and links) so downloaded images land in the right place.
