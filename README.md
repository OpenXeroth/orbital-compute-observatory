# Orbital Compute Observatory

**Can a customer on Earth get useful AI work from orbit sooner or more cheaply than from the best available ground site?**

[Read issue 01](articles/01.md) · [Reproduce the numbers](releases/2026-12-28/report.md) · [Examine the evidence](evidence/claims.csv) · [See what we expect to learn](predictions/register.csv)

### 28 December 2026 · Baseline v1.0.0

SpaceX published two AI1 configurations. At **1 GW of average IT power**, the larger design saves 2,619 spacecraft and just 0.26% of radiator area. These are design scenarios. Actual performance, service life, launch-ready mass and cost per successful request remain unknown.

| Input or calculated output | June design | Larger design |
|---|---:|---:|
| Average / peak IT kW | 120 / 150 | 175 / 250 |
| Quoted radiator m² per unit | 110 | 160 |
| Whole spacecraft at 1 GW, fully available | 8,334 | 5,715 |
| Total quoted radiator m² | 916,740 | 914,400 |
| Required wall temperature in the two-face illustration | 64.0°C | 64.1°C |

A gigawatt measures electricity. Our [service test](METHOD.md#one-workload) counts correct answers delivered within two seconds. At equal work, our illustrative launch leaves **$237,004** for all remaining net orbital costs against a new building. Against existing powered space the gap is **−$158,496**. A 10% output shortfall reverses the new-build result under the baseline hardware assumption. **We have no paired orbital and terrestrial service measurements yet.**

### Run locally

Python 3.10+ with the standard library. No downloads, API keys or accelerator required for the calculations.

~~~sh
python3 -m unittest discover -s tests -v
python3 -m model --check
python3 -m model
~~~

For a sensitivity run, copy [baseline.json](assumptions/baseline.json) to a separate file, edit it and run `python3 -m model --config my-case.json`. Custom runs print JSON and leave the published snapshot untouched. See the [equations and assumptions](METHOD.md), [machine-readable results](releases/2026-12-28/results.json) and [10 UK project examples](evidence/uk.csv).

### How this changes over time

Review at quarter ends, starting **31 March 2027**, and after material flight, hardware, pricing or service disclosures. The review is editorial. CI only checks the calculations. Publish a new numbered article when evidence changes a conclusion or resolves a material uncertainty. Record quiet reviews too.

Each article links to a version tag. The tag preserves the model, assumptions, records, results and article as read together. Follow [the update procedure](CONTRIBUTING.md) to challenge an input or submit a correction. [Issue 01 release](https://github.com/OpenXeroth/orbital-compute-observatory/releases/tag/v1.0.0).

OpenXeroth · Research by Graham Wallington. Public for scrutiny. Third-party material remains with its owners. No general reuse licence is granted in this release.
