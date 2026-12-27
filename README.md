# Marketing Campaign Analysis & A/B Testing

Evaluate an actual randomized marketing experiment using statistical inference, customer-level revenue, and a business rollout decision. This portfolio implementation was prepared with AI assistance; reproduce it before explaining or extending the work.

![Experiment dashboard](outputs/experiment_dashboard.png)

## Business problem
Should a retailer send a men's merchandise email, a women's merchandise email, or no email? Analyze randomized assignments and two-week results for conversion and revenue.

## Run
Use Python 3.10+.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
python -m unittest discover -s tests
```

On macOS/Linux use `source .venv/bin/activate`. The pipeline downloads the original CSV from its publisher if it is missing. Alternatively obtain it via the publisher's challenge page and run `python run.py --data path/to/file.csv`. The historical host uses HTTP; verify the dataset with the official source if manually downloading. The raw experiment CSV is not redistributed because a specific redistribution license was not verified. The precomputed aggregate analysis is included.

## Method
- Check data integrity and randomized group counts; run a chi-square sample ratio mismatch check against equal expected allocation.
- Analyze all assigned customers (intention-to-treat). Compute visit rate, conversion rate, and average revenue per assigned user.
- Primary outcome: conversion. Compare both email treatments against no email using two-sided pooled proportion z-tests, Bonferroni-adjusted p-values and 97.5% per-comparison Wald confidence intervals.
- Secondary outcome: incremental revenue per assigned customer using Welch confidence intervals. Estimate a hypothetical break-even email cost at a clearly specified margin.
- Estimate sample size per arm for a 0.5 percentage point minimum detectable change with 80% power, adjusted alpha.
- Channel subgroup output is descriptive only; no claim of subgroup causal significance.

## Outputs
- `arm_metrics.csv`: assignment counts, visits, conversions, revenue, rates.
- `experiment_comparisons.csv`: lifts, intervals, adjusted p-values, illustrative cost economics and decision.
- `experiment_checks.csv`: allocation and sample size diagnostics.
- `exploratory_channel_breakdown.csv`: descriptive breakdown.
- `business_summary.md`: conclusions and limitations.

## Source
Kevin Hillstrom, *The MineThatData E-Mail Analytics And Data Mining Challenge*, 20 March 2008. https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html

The dataset documents an email test of 64,000 customers with three randomly allocated arms, not an experiment performed by the portfolio author. The primary endpoint analysis is retrospective, not a pre-registered analysis plan. Cost (0.05 per email) and gross margin (40%) in the scenario are illustrative assumptions; real unsubscribes, customer lifetime value, margins and delivery costs are unknown. Revenue can be skewed and the normal approximation should be stress-tested by bootstrapping.
