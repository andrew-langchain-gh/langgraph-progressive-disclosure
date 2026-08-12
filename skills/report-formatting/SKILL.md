---
name: report-formatting
description: Format findings into a standard written report — section order, heading conventions, how to present tables and figures, and how to phrase confidence, assumptions, and caveats.
---

# Report Formatting

## Overview

A report is read in the order it is written, usually once, often by someone who
will act on it without reading the appendix. Structure it so the first
paragraph is enough to act on and everything after it is verification.

## When to use

Use this whenever the deliverable is a written document rather than an answer
in conversation — reports, summaries for distribution, or anything the caller
describes as "a writeup".

## Instructions

### 1. Section order

Use this order, omitting sections that would be empty rather than padding them:

1. **Summary** — the finding, in two or three sentences. No preamble.
2. **Background** — why the question was asked. One paragraph.
3. **Method** — what data, what transformations, what was excluded.
4. **Findings** — the substance, one subsection per finding.
5. **Limitations** — what would change the conclusion.
6. **Appendix** — supporting tables, full outputs.

### 2. Headings

Sentence case. A heading names the finding rather than the topic: "Volume fell
in Q3" beats "Q3 Volume". A reader scanning only the headings should get the
argument.

### 3. Tables

Every table needs a caption above it stating what one row represents. Right-
align numbers, left-align text. Use a consistent number of decimal places within
a column, chosen from the precision of the underlying measurement rather than
whatever the tool printed. Put units in the header, not in every cell.

Tables belong in Findings only when the reader needs a specific value.
Otherwise put them in the Appendix and state the takeaway in prose.

### 4. Phrasing confidence

Match the language to the evidence, and use the same words consistently:

- "shows" / "indicates" — supported directly by the data presented.
- "suggests" — directional, consistent with the data, not established by it.
- "may" / "could" — a hypothesis the data does not test.

Never use "clearly", "obviously", or "significantly" as an intensifier.
"Significant" belongs in a report only in its statistical sense.

### 5. Assumptions and caveats

Every assumption made to keep working goes in Method, in the form "we assumed
X; if instead Y, then Z changes." A caveat that would change the conclusion
belongs in the Summary, not in Limitations.

## Template

Start from [assets/report-template.md](assets/report-template.md) and delete
what does not apply.

## Output

Return the report as a single Markdown document. Do not wrap it in commentary
about how you wrote it.
