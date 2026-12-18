# Pooled Scales Let Unrelated Conditions Change Paired Equivalence Decisions: A Tutorial

Can a change in condition E reverse an equivalence decision about A and B? The worked examples hold A and B fixed and vary the mean or spread of E. The 90% confidence interval stays at approximately −0.235 to 0.235. The margin can change when its scale pools scores across conditions.

All example scores are constructed. The simulations use fixed seeds. No participant records are included or required.

## Run the variance example

The commands below start in the repository root. Install the dependencies in a Python environment, then run the diagnostic.

```sh
python3 -m pip install -r requirements.txt
python3 diagnostic/equivalence_scale_check.py diagnostic/inputs/example_variance_h4.csv A B --raw 0.30 --summary-only
```

The script checks four sets of conditions. The `stacked` and `residual` decisions change across those sets. The three scales based on A and B alone and the fixed raw tolerance give consistent decisions. The [full output](diagnostic/expected_outputs/example_variance_h4.txt) shows each comparison.

The first condition named on the command line supplies the reference standard deviation. The contrast is the second condition minus the first. Use `A B` for B − A with A as the reference. The notebook takes B as the reference. A and B have the same standard deviation in the first examples. In Table 3 their standard deviations differ, and the contrast is A − B. The corresponding argument order is `B A`.

## Check the results

```sh
python3 diagnostic/test_equivalence_scale_check.py
```

All eight tests should pass. The [diagnostic guide](diagnostic/README.md) describes the four inputs, their expected results, and a shortcut that can miss a reversal.

## Reproduce the tables and figures

Open [worked_examples.ipynb](analysis/worked_examples.ipynb) in Jupyter and run all cells from the `analysis` directory, or run this command from the repository root.

```sh
(cd analysis && jupyter nbconvert --to notebook --execute worked_examples.ipynb --output worked_examples_executed.ipynb)
```

The notebook recreates the files in [outputs](outputs/) and [figures](figures/). The tested environment used Python 3.12.7, NumPy 1.26.4, SciPy 1.13.1, pandas 2.3.3, and Matplotlib 3.9.2.

| Tutorial material | Reproduction file |
| --- | --- |
| Table 1, exact half-margins | [table1_exact.csv](outputs/table1_exact.csv) |
| Table 2, changes in pooled scales | [table2_realistic_grid.csv](outputs/table2_realistic_grid.csv) |
| Table 3, a nonzero difference | [table3_nonzero_example.csv](outputs/table3_nonzero_example.csv) |
| Table 4, covariance condition | Final section of the [notebook](analysis/worked_examples.ipynb) |
| Figure 1, effects of changing other conditions | [PDF](figures/Fig1_mechanisms.pdf) and [PNG](figures/Fig1_mechanisms.png) |
| Teaching diagram of the five steps | [PDF](figures/Fig2_workflow.pdf) and [PNG](figures/Fig2_workflow.png) |

The teaching diagram includes changes in means and variances. The notebook constructs those examples. The command-line diagnostic checks what happens when columns are removed from a supplied dataset.

The remaining CSV files cover the [focal-pair scales](outputs/focal_pair_scales.csv), the [number of conditions](outputs/k_control.csv), and the [pooled contrast](outputs/pooled_contrast_example.csv).

A change in the decision shows that the chosen scale depends on the other conditions. A margin estimated from the same sample requires additional methods for calibrated population inference.
