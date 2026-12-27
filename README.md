# Marketing Campaign Analysis & A/B Testing

A statistical analysis of a real randomized email campaign experiment, comparing two treatment groups with a no-email control. The project evaluates conversion uplift, uncertainty, incremental revenue and illustrative campaign economics to inform rollout decisions.

**Python · Pandas · NumPy · SciPy · Statistics · Hypothesis Testing · Matplotlib**

## Key results

The historical experiment assigned 64,000 customers across three randomized groups. Conversion rates use all assigned customers as the denominator.

| Campaign | Assigned customers | Conversion rate | Lift vs control |
|---|---:|---:|---:|
| No email (control) | 21,306 | 0.57% | — |
| Men's merchandise email | 21,307 | 1.25% | +0.68 pp |
| Women's merchandise email | 21,387 | 0.88% | +0.31 pp |

Both conversion comparisons remain statistically significant after Bonferroni adjustment at the 5% familywise level. The men's campaign showed the larger estimated lift. Revenue and rollout economics are secondary and depend on actual campaign costs.

![Conversion and confidence-interval dashboard](outputs/experiment_dashboard.png)

## Business objective

Determine whether sending a targeted email increases conversions relative to sending no email, quantify the uncertainty of the estimated improvement, and assess whether either campaign merits a controlled follow-up rollout.

## Analysis framework

```mermaid
flowchart LR
    A[Randomized experiment] --> B[Data integrity and allocation check]
    B --> C[Conversion and revenue KPIs]
    C --> D[Hypothesis tests and intervals]
    D --> E[Uplift and economic scenario]
    E --> F[Business recommendations]
```

1. Validate data and group assignments; test sample-ratio mismatch using a chi-square test (p = 0.9037).
2. Compute conversion rate, visit rate and revenue per assigned user (intention-to-treat).
3. Compare each treatment with the control using two-sided pooled proportion z-tests, Bonferroni-adjusted p-values and 97.5% per-comparison confidence intervals.
4. Estimate secondary incremental revenue per user using Welch confidence intervals.
5. Estimate the per-arm sample size needed for a 0.5 percentage-point detectable change at 80% power using adjusted significance.
6. Report descriptive channel breakdowns and an illustrative break-even email cost based on a 40% assumed margin and 0.05 assumed cost per recipient.

## Repository structure

```text
run.py                  # Download, validate, test, analyze and visualize
requirements.txt         # Dependencies
tests/test_project.py    # Statistical and result integrity tests
outputs/                 # Experiment tables, chart and decision report
```

## Run locally

Requires Python 3.10+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
python -m unittest discover -s tests
```

On macOS or Linux use `source .venv/bin/activate`. The pipeline downloads the original CSV from the publisher when needed. Alternatively obtain the dataset from the source below and specify `python run.py --data path/to/file.csv`. The historical host uses HTTP; confirm the downloaded file matches the official dataset. Raw data is not redistributed because a specific redistribution license has not been verified.

## Analysis deliverables

| File | Description |
|---|---|
| [Arm metrics](outputs/arm_metrics.csv) | Counts, visits, conversions and revenue |
| [Experiment comparisons](outputs/experiment_comparisons.csv) | Effect sizes, intervals, p-values and scenario decisions |
| [Experiment checks](outputs/experiment_checks.csv) | Sample ratio and sample size diagnostics |
| [Channel breakdown](outputs/exploratory_channel_breakdown.csv) | Descriptive customer-channel analysis |
| [Executive recommendation](outputs/business_summary.md) | Results and business implications |

## Source and limitations

Kevin Hillstrom, *The MineThatData E-Mail Analytics And Data Mining Challenge*, March 20, 2008. [Original experiment and data](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html).

The experiment was conducted by the dataset publisher, not the portfolio author. This is a retrospective analysis (not a preregistration). Actual margins, unsubscribe effects and delivery costs are unknown; the economic scenario is illustrative, not a measured ROI. Revenue can be skewed and subgroup breakdowns are exploratory.

**Portfolio provenance:** Original AI-assisted implementation, not a fork of an existing project. Dataset authorship is credited above.
