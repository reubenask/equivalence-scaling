# Does the equivalence decision depend on the other conditions?

Run these commands from the `diagnostic` directory after installing the [dependencies](../requirements.txt).

```sh
python3 equivalence_scale_check.py inputs/example_mean_shift_L4.csv A B --raw 0.30
python3 test_equivalence_scale_check.py
```

## Choose the comparison

Use a complete wide CSV with one row per participant, an identifier in the first column, and one numeric column per condition. The first condition named after the file supplies the reference standard deviation. The script subtracts this condition from the second. For example, `A B` gives B − A with A as the reference.

The stacked scale can change with means, spreads, and the number of conditions. The residual scale also depends on the covariances among conditions. The program compares the paired 90% confidence interval with symmetric margins. Each of the five estimated half-margins equals `--delta` (default 0.20) times the selected scale. The optional `--raw` argument supplies a fixed half-margin in the original units.

| Output label | Scale used to set the margin |
| --- | --- |
| `stacked` | Root mean square of participant-centered scores across all retained conditions |
| `residual` | Square root of the residual mean square from the additive participant and condition model |
| `reference` | Standard deviation of the first condition’s original scores |
| `d_z` | Standard deviation of the paired differences |
| `d_av` | Arithmetic mean of the two original standard deviations |
| `raw` | Fixed tolerance specified in the command |

## Read the output

The default search retains both focal conditions and tries every subset of the others. The final column, `depends_on_other_conditions`, is true when the decision changes across the sets examined. The `--summary-only` option hides the individual comparisons.

The `--leave-one-out` option checks the full set, each single removal, and the pair alone. It can save time with many conditions. The last example below shows why this shortcut can miss a reversal.

## Compare the four examples

Use `A B --raw 0.30` after each input path to reproduce the linked outputs.

| Input | Expected result |
| --- | --- |
| [Baseline](inputs/example_baseline.csv) | [No decisions change.](expected_outputs/example_baseline.txt) |
| [Shift in the mean of E](inputs/example_mean_shift_L4.csv) | [Only the stacked decision changes.](expected_outputs/example_mean_shift_L4.txt) |
| [Increase in the spread of E](inputs/example_variance_h4.csv) | [Both pooled decisions change.](expected_outputs/example_variance_h4.txt) |
| [Reversal in one subset](inputs/example_reversal_subset.csv) | [The stacked decision differs in one of 16 subsets.](expected_outputs/example_reversal_subset.txt) Removing one condition at a time misses it. |

A failure to establish equivalence does not establish a difference. The tutorial discusses the limits of using estimated margins for population inference.

The [additional examples](../README.md#can-a-smaller-change-reverse-the-decision) use the same diagnostic with a half-SD shift and independent activity measurements. The companion script prepares both inputs in memory.
