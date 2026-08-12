# Common Issues in Real Exports

This is level-3 material: it is only pulled into context when the SKILL.md
instructions send the agent here.

## Silent type coercion by spreadsheet software

| Symptom | Cause | Repair |
| --- | --- | --- |
| Account numbers lost leading zeros | Opened in a spreadsheet, stored as numeric | Re-read as text; left-pad to the column's modal width and flag the assumption |
| A column of IDs shows up as `1.23457E+15` | Value exceeded 15 significant digits | The original digits are unrecoverable — report the affected rows, do not reconstruct |
| Dates became five-digit integers | Serial-date encoding | Offset from 1899-12-30; confirm against any row where the text form survived |

## Encoding damage

`â€™`, `Ã©`, and `â€"` are UTF-8 bytes decoded as Latin-1. Re-decode the whole
file rather than substituting characters one at a time — a per-character fix
hides how much of the file is affected.

A byte-order mark on the first header makes that one column name fail to match
everything else. Strip it before normalizing headers.

## Structural problems

- **Multi-row headers.** A second header row usually means merged cells in the
  source. Flatten to one row by joining the levels with an underscore.
- **Trailing total rows.** A final row whose key column is empty or reads
  `Total` is an aggregate, not an observation. Remove it before computing any
  statistic, and check that your total matches it as a validation step.
- **Ragged rows.** Rows with more fields than the header almost always contain
  an unescaped delimiter inside a quoted field. Re-parse with the quoting rules
  made explicit; do not truncate the extra fields.

## Ambiguities you must surface rather than resolve

- A date column where no value disambiguates day-vs-month order.
- A numeric column mixing `1.234,56` and `1,234.56` conventions.
- Duplicate keys whose non-key values disagree.

In each case, state the ambiguity, state which interpretation you used to keep
working, and mark the result as conditional on that choice.
