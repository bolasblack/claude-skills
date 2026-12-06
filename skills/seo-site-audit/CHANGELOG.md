# Changelog

## 2026-12-06

### Rewrite the reference and schema snippets in our own words

- **Changed:** Rewrite `reference.md` and `templates/schema-snippets.md` with new prose and new examples built around one fictional site, and reorder `reference.md` by audit step. Replace the Article example in `templates/nextjs-snippets.md`. Replace the retired Mobile-Friendly Test and X Card Validator with their current substitutes, and note where Google no longer shows a rich result for a schema type (sitelinks search box, FAQ, HowTo). The README now credits the upstream skill as inspiration only. Coverage is unchanged: the same checks, schema types, snippets and tools.
- **Why:** Large parts of these files, mostly the HTML and JSON-LD examples, the validation-tool list and the pitfalls table, were copied verbatim from `ramunasnognys/workflow-template`, which publishes no license, so this repository had no right to redistribute them. AGD-008 rules out importing what the upstream license does not allow; rewriting keeps the skill without the copied expression.
