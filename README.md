# Pooled Scales Let Unrelated Conditions Change Paired Equivalence Decisions: A Tutorial

Can a change in condition E reverse an equivalence decision about A and B? The worked examples hold A and B fixed and vary the mean or spread of E. The 90% confidence interval stays at approximately −0.235 to 0.235. The margin can change when its scale pools scores across conditions.

The original examples use constructed scores. A second analysis applies the same diagnostic to [open smartphone measurements](#sitting-and-standing-in-an-independent-dataset). The repository includes no participant records. The simulations use fixed seeds.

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

## Reproduce Tables 1–4 and the figures

Open [worked_examples.ipynb](analysis/worked_examples.ipynb) in Jupyter and run all cells from the `analysis` directory, or run this command from the repository root.

```sh
(cd analysis && jupyter nbconvert --to notebook --execute worked_examples.ipynb --output worked_examples_executed.ipynb)
```

The notebook recreates the six original CSV files in [outputs](outputs/) and the images in [figures](figures/). The tested environment used Python 3.12.7, NumPy 1.26.4, SciPy 1.13.1, pandas 2.3.3, and Matplotlib 3.9.2.

| Tutorial material | Reproduction file |
| --- | --- |
| Table 1, exact half-margins | [table1_exact.csv](outputs/table1_exact.csv) |
| Table 2, changes in pooled scales | [table2_realistic_grid.csv](outputs/table2_realistic_grid.csv) |
| Table 3, a nonzero difference | [table3_nonzero_example.csv](outputs/table3_nonzero_example.csv) |
| Table 4, covariance condition | Final section of the [notebook](analysis/worked_examples.ipynb) |
| Figure 1, effects of changing other conditions | [PDF](figures/Fig1_mechanisms.pdf) and [PNG](figures/Fig1_mechanisms.png) |
| Teaching diagram of the five steps | [PDF](figures/Fig2_workflow.pdf) and [PNG](figures/Fig2_workflow.png) |

The teaching diagram includes changes in means and variances. The notebook constructs those examples. The command-line diagnostic checks what happens when columns are removed from a supplied dataset.

Three other notebook outputs cover the [focal-pair scales](outputs/focal_pair_scales.csv), the [number of conditions](outputs/k_control.csv), and the [pooled contrast](outputs/pooled_contrast_example.csv).

A change in the decision shows that the chosen scale depends on the other conditions. A margin estimated from the same sample requires additional methods for calibrated population inference.

## Can a smaller change reverse the decision?

Run `python3 analysis/extended_examples.py` to reproduce the [half-SD example](outputs/half_sd.csv). It starts with 175 constructed rows and four columns with zero means, sample SDs of 1 and pairwise correlations of .50. The script centers four columns, orthogonalizes them and applies a Cholesky factor to obtain the specified sample covariance. Seed 108 fixes the rows.

Adding 0.5 to E leaves every A and B observation unchanged. The paired 90% interval remains [−0.12500, 0.12500]. The stacked half-margin rises from 0.12212 to 0.12957, enough to contain that interval. The example was deliberately set near the boundary. Table 2 describes population scales, whereas this example uses a finite sample.

## Sitting and standing in an independent dataset

Does the comparison of two stationary postures depend on the other activities in a study? The new analysis uses normalized body acceleration magnitude in the UCI smartphone study. It illustrates the diagnostic on observed measurements. The original study addressed activity recognition.

1. Download [Human Activity Recognition Using Smartphones](https://doi.org/10.24432/C54S4K) from the UCI Machine Learning Repository. Keep the [original ZIP](https://archive.ics.uci.edu/static/public/240/human+activity+recognition+using+smartphones.zip) outside the repository. The script also accepts the inner `UCI HAR Dataset.zip`.
2. From the repository root, replace the example path below with the path to the downloaded file. The Python script verifies the inner archive by SHA-256. The optional base R script independently checks all 90 rows of both output files, including the residual scales from additive linear models.

```sh
python3 analysis/extended_examples.py --uci-zip "/path/to/uci-har.zip"
Rscript --vanilla analysis/verify_examples.R "/path/to/uci-har.zip"
```

The two partitions contain different people. The script combines them and averages feature 201 (`tBodyAccMag-mean()`) over the available 2.56-second windows for each person and activity. The windows overlap by 50%. Each of the 30 people supplies one value for each of six activities. The paired interval uses 30 differences, standing minus sitting. Sitting supplies the reference SD.

The script retains both postures and checks every subset of walking, walking upstairs, walking downstairs and lying down. The multiplier is 0.20 throughout. In the [complete Table 5 results](outputs/activity_subsets.csv), each of the 16 sets has five rows. The `raw_margin` column is the half-margin in normalized feature units. The `equivalent` flag records whether both interval endpoints fall strictly inside the symmetric bounds.

| Scale | All six activities | Sitting, standing and lying down | Sitting and standing only | Sets containing the 90% interval |
| --- | ---: | ---: | ---: | ---: |
| Stacked | 0.09355 | 0.00783 | 0.00203 | 15 of 16 |
| Pooled residual | 0.01947 | 0.00964 | 0.00291 | 15 of 16 |
| Sitting SD | 0.00427 | 0.00427 | 0.00427 | 0 of 16 |
| SD of differences | 0.00412 | 0.00412 | 0.00412 | 0 of 16 |
| Average SD | 0.00431 | 0.00431 | 0.00431 | 0 of 16 |

The mean difference was −0.00054 and the 90% interval was [−0.00694, 0.00585]. The pair alone was the only set for which both pooled margins failed to contain the interval. Even adding just lying down changed the result. The 16 sets reuse the same observations. Their counts describe this sensitivity analysis and cannot estimate the frequency of reversals across studies. The multiplier is illustrative and carries no claim of a meaningful activity threshold.

### Sources and scope

- Reyes-Ortiz, J., Anguita, D., Ghio, A., Oneto, L., & Parra, X. (2013). [Human Activity Recognition Using Smartphones](https://doi.org/10.24432/C54S4K). UCI Machine Learning Repository. The [current UCI record](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones) lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The older archive README has a noncommercial notice. This repository contains derived aggregate results and code. Obtain source records directly from UCI.
- Anguita, D., Ghio, A., Oneto, L., Parra, X., & Reyes-Ortiz, J. L. (2013). [A public domain dataset for human activity recognition using smartphones](https://www.esann.org/sites/default/files/proceedings/legacy/es2013-84.pdf). ESANN, 437–442.
- [Amd (2026)](https://doi.org/10.1371/journal.pone.0335580) used a common scale across change scores. [Zhong et al. (2026)](https://doi.org/10.1038/s41598-026-43042-5) used a model residual SD for interaction bounds. These are related uses of estimated margins. Neither study reported the paired reversal demonstrated here.
- [Wang et al. (2019)](https://doi.org/10.1080/00273171.2018.1532280) examined global standardization in within-person regression. [Shieh (2026)](https://doi.org/10.1007/s42519-026-00541-y) compared equivalence tests for standardized and unstandardized effects. This diagnostic asks which other conditions affect the margin when the compared scores stay fixed.
