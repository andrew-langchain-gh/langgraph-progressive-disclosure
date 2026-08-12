---
name: csv-cleaning
description: Clean and normalize messy tabular data before analysis — inconsistent headers, mixed date formats, duplicate rows, numeric columns stored as text, and ambiguous missing-value markers.
---

# CSV Cleaning

## Overview

Raw exports are rarely analysis-ready. This skill defines the order in which to
repair a table so that later steps do not have to re-derive types or re-guess
intent.

## When to use

Use this before any aggregation, join, or statistical summary when the input is
a CSV, spreadsheet export, or database dump you did not produce yourself.

## Instructions

Work in this order. Each step assumes the previous one is done.

### 1. Normalize the header row

Lowercase, strip surrounding whitespace, and replace runs of non-alphanumeric
characters with a single underscore. Record the original header alongside the
normalized one so the final report can use the caller's vocabulary.

### 2. Fix column types

Infer types column by column, never row by row. A column is numeric only if
every non-missing value parses as a number after stripping currency symbols,
thousands separators, and trailing percent signs. Note the stripped symbol —
a percent column needs a documented scale.

### 3. Normalize dates

Detect the format from the whole column, not from the first value. `03/04/2026`
is ambiguous in isolation; if any value in the column has a day greater than 12,
that resolves the order for the entire column. If nothing resolves it, say so
explicitly rather than guessing.

### 4. Resolve missing values

Treat `""`, `NA`, `N/A`, `null`, `-`, and `.` as missing. Do **not** treat `0`
or `false` as missing. Report the missing count per column; do not impute unless
the caller asked for it.

### 5. Handle duplicates

Distinguish exact duplicate rows (safe to drop, report the count) from duplicate
keys with differing values (never drop silently — surface them as a conflict).

## Reference

For the specific failure modes that show up most often in real exports, and how
to tell them apart, read [references/common-issues.md](references/common-issues.md).

## Output

Report what you changed as a short list of transformations, one line per column
that was modified. A caller must be able to reproduce your cleaning from that
list alone.
