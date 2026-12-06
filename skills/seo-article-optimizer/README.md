# SEO Article Optimizer

A Claude Code skill for optimizing single articles or landing pages for SEO.

## Features

- **Keyword Analysis** — Placement, density, LSI variations with visual indicators (✅❌⚠️)
- **Readability Metrics** — Flesch score, grade level, sentence length, passive voice, transition words
- **Content Structure** — Heading hierarchy, scanability, paragraph optimization
- **Publishing Assets** — Meta title/description, URL slug, image alt text
- **Internal Linking** — Content-length based formula with anchor text suggestions
- **E-E-A-T Signals** — Trust signals, author bio, citations, schema markup recommendations
- **Featured Snippets** — Definition, list, table, and FAQ snippet opportunities

## Usage

The skill activates when you mention:
- "Help me optimize this article for SEO"
- "Generate meta tags for this page"
- "Improve readability and structure"
- "Target featured snippets"

## Outputs

1. **Structured Report** — 100-point scoring with priority fixes
2. **Optimized Draft** — Markdown preserving original voice
3. **Publishing Assets** — Ready-to-paste meta, slug, alt text
4. **Implementation Checklist** — For editors or engineering

## Files

```
seo-article-optimizer/
├── SKILL.md                              # Main skill definition
├── workflow.md                           # Detailed 7-step workflow
├── reference.md                          # SEO rules and templates
└── templates/
    ├── article-report-template.md        # Report output format
    ├── publish-checklist.md              # Pre-publish checklist
    └── snippet-blocks.md                 # Featured snippet templates
```

## Source

Adapted from OneWave AI's [`seo-optimizer`](https://github.com/OneWave-AI/claude-skills/tree/14b7f5bdba76e1e2416fa86ccf8a7a8ea5592395/seo-optimizer) (`seo-optimizer/SKILL.md` at `14b7f5b`, the only upstream version of that skill when this one was written on 2025-12-30).

Upstream is a single `SKILL.md` for optimizing any content. This version rewrites it for one article or landing page and keeps its analysis areas (keywords, structure, readability, meta tags, internal links, featured snippets, a 100-point report). It adds required inputs, a weighted scoring model, E-E-A-T signals, an optimized draft and ready-to-paste publishing assets, and moves the workflow, reference rules and report, checklist and snippet templates into their own files.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
