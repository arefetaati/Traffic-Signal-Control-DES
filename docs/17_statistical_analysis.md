# Statistical analysis of the matched traffic experiments

Run the [analysis script](../examples/statistical_analysis.py) from the repository root. It reads [4,800 individual runs](../results/final_results.csv) and prints the results. It does not rerun the simulation or change the CSV.

```bash
python -m pip install numpy "scipy>=1.10"
python -m examples.statistical_analysis
```

## Why match runs?

For a given scenario, run 12 uses the same arrivals across controllers and headway CVs. Comparing run 12 with run 12 keeps that traffic sample fixed. The summary CSV alone cannot recover these pairs. Peak means time-varying demand.

## Four methods

| Method | What it does | Where we use it |
| --- | --- | --- |
| Paired t-test | Tests whether the mean difference within matched pairs is zero. | **RQ1.** Subtract CV 0.00 from CV 0.50 for total time spent in queues (TTS), delay per arrival and departures. Average queue length is TTS divided by 3,600, so it shares the TTS test. |
| Bonferroni correction | Reduces the chance of a false positive when testing several comparisons. | **RQ1–RQ3.** Use a separate 5% family error rate for each question. Compare the adjusted p-value with 0.05, or check whether an adjusted interval excludes zero. |
| Paired jackknife | Leaves out one matched run number at a time and measures how much the estimate changes. | **RQ2.** Estimate uncertainty in the change in QR advantage from CV 0.00 to 0.50 and compare those changes across demand scenarios. Remove the same run from every group involved. |
| Exact McNemar test | Compares paired yes/no outcomes by counting changes in each direction. | **RQ3.** For each QR model, ask whether its TTS exceeded Webster's in the same run. Compare all six pairs of CV levels. Ties count as “no.” |

## Reading the output

- **RQ1** uses 36 tests (4 scenarios × 3 controllers × 3 measures). A positive change means the measure increased. For Moderate QR-1, mean TTS increased by 158.28 vehicle-seconds.
- **RQ2** uses 20 approximate t-based intervals with jackknife standard errors (2 variants × 4 within-scenario changes and 2 × 6 between-scenario contrasts). QR advantage is 100 × (1 − mean QR TTS / mean Webster TTS). For QR-1, the advantage rose by 5.88 percentage points in Moderate and fell by 2.43 points in Peak. Their contrast is 8.30 points using unrounded values.
- **RQ3** counts all 48 planned comparisons (4 scenarios × 2 variants × 6 CV pairs) for Bonferroni. In Peak, QR-2 went from 3 to 9 worse runs between CV 0.00 and 0.30. Six runs became worse and none changed back. The two-sided exact p-value is 0.03125, adjusted to 1.00.

The script reports two-sided results. For RQ1 and RQ3, the adjusted p-value is the raw p-value multiplied by the family size, capped at 1. RQ1 and RQ2 intervals use the corresponding adjusted confidence level. “No discordant pairs” means no run changed category. An inconclusive result does not establish that two conditions are equivalent.
