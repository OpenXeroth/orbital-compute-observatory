# Orbital Compute Observatory

**What would it take for SpaceX to earn more serving an AI customer from orbit than from Earth?**

[Read the article](articles/01.md) · [Model report](releases/v1.1.0/report.md) · [Download the scenarios](releases/v1.1.0/scenarios.csv) · [Critical review](REVIEW.md)

## v1.1.0 · 28 December 2026

The illustrative fleet delivers **959 MW** at peak scale, below the 1 GW target. A steady 70°C radiator, 31 spacecraft per flight and sufficient paying demand remain unverified. The comparison values only the service the model can deliver under those conditions.

| Annual fall in price per accepted answer | Year-five orbital after-tax operating profit | Orbital project NPV | Equivalent ground NPV |
|---:|---:|---:|---:|
| 0% | $2.39bn | $2.50bn | $9.84bn |
| 2% | $1.75bn | −$1.02bn | $6.32bn |
| 5% | $0.87bn | −$5.81bn | $1.67bn |
| 10% | −$0.54bn | −$13.17bn | −$5.30bn |

NPV is at a hypothetical 2035 start in constant 2026 US dollars. These rows freeze hardware productivity and assume a 2026 price proxy survives until launch. They test exposure to price competition. **No measured AI1 throughput, spacecraft cost, customer commitment or stock valuation is claimed.**

### Reproduce the release

Python 3.10+ standard library. No network, accelerator or account needed.

~~~sh
python3 -m unittest discover -s tests -v
python3 -m model --check
python3 -m model
~~~

Copy [the baseline](assumptions/baseline.json) to a local file, change an input and run `python3 -m model --config my-case.json`. If changing mission service years also set comparison years to match. The selected DCF uses mission.flight_cost_usd. The independent v1.0 comparison uses comparison.launch_usd_kg. Read [the model boundaries](METHOD.md) before interpreting either.

- [Annual cash flows](releases/v1.1.0/annual.csv) and [all results](releases/v1.1.0/results.json)
- [Evidence register](evidence/claims.csv) and [ten UK examples](evidence/uk.csv)
- [Forecasts](predictions/register.csv), [review history](releases/README.md) and [how to contribute](CONTRIBUTING.md)
- [Release v1.1.0](https://github.com/OpenXeroth/orbital-compute-observatory/releases/tag/v1.1.0) and [original edition](https://github.com/OpenXeroth/orbital-compute-observatory/tree/v1.0.0)

Reviews are editorial, quarterly from 31 March 2027 and after material disclosures. CI checks reproduction. Public for scrutiny. No general reuse licence granted. Third-party rights remain with their owners.
