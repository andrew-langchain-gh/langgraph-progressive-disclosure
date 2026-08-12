# Choosing a Comparison

Level-3 material. Pulled in only when a summary turns into a real comparison.

## Pick by question shape

| Question | Usual approach | Key assumption to state |
| --- | --- | --- |
| Do two independent groups differ in center? | Two-sample t-test; Mann-Whitney if skewed or small | Independence of observations |
| Did the same units change over two time points? | Paired t-test; Wilcoxon signed-rank if skewed | Pairing is correct and complete |
| Do three or more groups differ? | One-way ANOVA; Kruskal-Wallis if skewed | Equal variances (ANOVA only) |
| Are two categorical variables related? | Chi-square; Fisher's exact when any expected cell < 5 | Expected cell counts |
| Does one numeric variable track another? | Pearson correlation; Spearman if the relationship is monotonic but not linear | Linearity (Pearson only) |

## Rules that matter more than the test choice

**State the assumption you are least sure of.** The test name is rarely the
weak point of an analysis; the independence assumption usually is. Repeated
measurements of the same unit are not independent observations.

**Report an effect size next to any p-value.** A p-value answers "could this be
noise?" — not "does this matter?" With a large `n`, a difference too small to
act on will still be significant.

**Do not run several tests and report the one that worked.** If you compare
many groups, say how many comparisons you made and adjust the threshold
accordingly. Silently selecting the significant one is the most common way an
otherwise correct analysis becomes wrong.

**Non-significant is not "no difference."** It means the data did not
distinguish the groups. Report the confidence interval, which shows how large a
difference remains consistent with what you observed.

## When not to test at all

If the data is the whole population rather than a sample, a significance test
answers a question nobody asked — describe the difference directly. If the
groups were formed after seeing the outcome, no test repairs that; report the
structure and stop.
