---
name: statistical-summary
description: Summarize a numeric dataset defensibly — which descriptive statistics to report, when the median beats the mean, how to describe spread and outliers, and which comparisons need a test rather than an eyeball.
---

# Statistical Summary

## Overview

The goal of a summary is that a reader who never sees the raw data reaches the
same conclusion they would have reached from it. That constrains which
statistics you report and how you caveat them.

## When to use

Use this when asked to describe, summarize, or compare numeric data — including
when the request is phrased casually ("what does this data say?").

## Instructions

### 1. Describe the shape before the center

Report `n` first, then the missing count. A mean over an unstated `n` is not a
summary, it is a claim.

Check skew before choosing a center:

- Roughly symmetric → report the mean and standard deviation.
- Skewed, or any value more than three interquartile ranges from the nearest
  quartile → report the median and the interquartile range, and say why.

Never report a mean and a standard deviation for a bimodal column. Report the
modes and say the distribution is bimodal.

### 2. Report spread with the center

A center without a spread is misleading in both directions. Pair mean with
standard deviation, median with IQR. Give the range only as a supplement — it
is determined entirely by two observations.

### 3. Handle outliers explicitly

Identify them, report how many there are, and report the summary both with and
without them if they change the conclusion. Do not delete an outlier because it
is inconvenient; a value can be extreme and correct.

### 4. Be careful with comparisons

A difference between two groups is worth reporting only alongside the spread
within each group. If the request implies a real comparison — "is A higher than
B?" — a difference in means is not by itself an answer.

For choosing an appropriate test and stating its assumptions, read
[references/choosing-tests.md](references/choosing-tests.md).

### 5. Rates and percentages

Always give the denominator. A percentage over a small `n` should be reported
as the raw fraction instead: "3 of 7", not "42.9%".

## Output

Lead with the answer to the question that was asked. Follow with the statistics
that support it, then the caveats. A caveat that changes the conclusion belongs
in the first paragraph, not the last.
