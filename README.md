# Orbital Compute Observatory

**When could SpaceX earn more serving an AI customer from orbit than from Earth?**

[Illustrated results](releases/v1.2.0/report.md) · [102 comparisons](releases/v1.2.0/comparisons.csv) · [Break-even prices](releases/v1.2.0/thresholds.csv) · [Flight and hardware limits](releases/v1.2.0/frontier.csv) · [Method](METHOD.md) · [Evidence](evidence/claims.csv)

## v1.2.0 · 28 December 2026

If both locations can supply the same service on the same dates, a $20m flight and $500,000 per satellite excluding computers leave **Earth ahead by $4.53bn**. At a $10m flight, matching Earth requires the rest of each satellite to cost about **$225,000 or less**. At $500,000, an earlier start can also change the decision.

| Flight | Satellite excluding computers | Earth starts with orbit | Earth starts five years later |
|---:|---:|---:|---:|
| $20m | $500,000 | Earth by $4.53bn | Earth by $1.87bn |
| $10m | $500,000 | Earth by $2.09bn | Orbit by $0.58bn |
| $10m | $100,000 | Orbit by $0.95bn | Orbit by $3.62bn |

These differences compare after-tax net present values at a hypothetical 2035 start, in 2026 US dollars. The test allows 90% machine availability on both sides, sales of 80% of available output, four-year equipment life, six US cents per kWh, flat real fees, a 10% real return and unchanged hardware productivity. The delay shifts the entire ground cash flow, including retirement. Demand survives the wait. No contract, flight cost, packed manifest or achievable performance has been established.

![Equivalent investment values by flight cost and spacecraft manufacturing cost](releases/v1.2.0/02-costs.svg)

**Relative advantage does not establish viability.** With the cheapest hardware and flights, a 5% annual fall in real fees leaves orbit $1.05bn ahead of Earth, yet both fall short of the required return. If ground machines are available 95% of the time while orbit stays at 90%, the flat-price $0.95bn orbital lead becomes a $0.53bn ground lead.

The [historical pricing runs](releases/v1.2.0/scenarios.csv) and [annual cash flows](releases/v1.2.0/annual.csv) reproduce v1.1 with 100% ground availability in the reference case. That assumption gives Earth a $7.34bn lead. Use **comparisons.csv** for this edition's equal-availability analysis. See [the limitations](REVIEW.md) and [release history](releases/README.md).

## Reproduce the release

Python 3.10+ standard library. No network, accelerator or account needed.

~~~sh
python3 -m unittest discover -s tests -v
python3 -m model --check
python3 -m model
~~~

The final command prints JSON. Change inputs in a copy of [baseline.json](assumptions/baseline.json) and run `python3 -m model --config my-case.json`. Match comparison.years with mission.service_years. For a custom run read mission.selected first. Named experiments vary particular fields deliberately. Use `python3 -m model --write` only when regenerating published baseline outputs, including the three SVGs.

[Release v1.2.0](https://github.com/OpenXeroth/orbital-compute-observatory/releases/tag/v1.2.0) · [All outputs](releases/v1.2.0/results.json) · [UK cases](evidence/uk.csv) · [Forecasts](predictions/register.csv) · [Contribute](CONTRIBUTING.md) · [Archived v1.1 article](https://github.com/OpenXeroth/orbital-compute-observatory/blob/v1.1.0/articles/01.md)

Quarterly editorial review from 31 March 2027 and after material disclosures. Public for scrutiny. No general reuse licence granted. Third-party rights remain with their owners.
