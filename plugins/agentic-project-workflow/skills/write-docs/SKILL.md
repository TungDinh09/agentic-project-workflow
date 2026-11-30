---
name: write-docs
description: "Write, rewrite, or restructure documentation (docs, READMEs, protocols, definitions, reports) so that one file serves one reader need and every claim is checkable. Use for tasks labelled type:docs, or when a document is hard to read or mixes several purposes."
---

# Write docs

Produce a document that its reader understands on the first pass.

Project instructions (`CLAUDE.md`) override this skill: language, headings, diagrams, math, naming, file layout. Write in the project's documentation language.

## Steps

1. **Name the reader and the need.** State, for yourself, who reads the file and what they do with it. Done when both fit in one sentence.
2. **Pick one type.** Choose from the table below, then read that type's section in [references/doc-types.md](references/doc-types.md). Done when every planned section belongs to the chosen type.

   | Type | The reader wants to | Typical file |
   |---|---|---|
   | explanation | understand why | problem definition, design rationale |
   | reference | look up a fact | schema, glossary, protocol values |
   | how-to | finish a task | installation, release steps |
   | tutorial | learn by doing | first run for a newcomer |

   A file that needs two types becomes two linked files. If you may not create files, report the proposed split instead.
3. **Collect the facts.** Read the sources. Mark each claim you plan to write as sourced, decided, proposed, or unknown. Done when no claim is unmarked.
4. **Draft.** Put the conclusion first. Apply the sentence rules.
5. **Check claims.** Every number, result, and citation points to its source. Proposals read as proposals. Unknowns say they are unknown. Toy examples are labelled toy.
6. **Cut.** Apply the cut list. Delete each sentence that changes nothing for the reader.
7. **Verify.** Links resolve, paths and names exist, and the project's lint command passes if it has one.

## Sentence rules

- One idea per sentence. One instruction per step, with its condition first.
- Name who does what.
- One name per thing, repeated every time. Explain a term at first use.
- Keep "only" and "not" next to the word they change. Make every "it" and "this" point at one thing.
- Say the mechanism or the number, not how good something is.
- Headings state the content. Numbered lists for sequences, tables for comparisons.

## Cut list

- Openers, praise, announcements of what comes next, and closing summaries that add nothing.
- Filler and stacked hedges.
- "Not only X but also Y", forced groups of three, metaphors, decorative emoji, bold on ordinary words.
- Dashes or colons used to glue two sentences together.
- History, status, and "old versus new" notes. Those belong in commit messages.

## Report

State the reader, the type, the claims still unknown or proposed, and any split you propose.

Distilled from `technical-writing` and `unslop` (pstack), the Diátaxis writers (`diataxis-documentation`), and the Diátaxis framework (diataxis.fr).
