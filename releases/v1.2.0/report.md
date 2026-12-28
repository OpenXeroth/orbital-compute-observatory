# Orbital Compute Observatory v1.2.0 · 2026-12-28

[Method](../../METHOD.md) · [Assumptions](../../assumptions/baseline.json) · [CSV sensitivity runs](scenarios.csv) · [Annual cash flows](annual.csv)

## Article comparison · 90% uptime on both sides unless varied

The first section uses equal availability. The historical pricing tables below use 100% on Earth. All comparisons use the 2035 decision date, constant 2026 US dollars and a 10% real discount rate. Positive differences favour orbit. Neither build is attractive if both net present values are negative.

[All comparisons](comparisons.csv) · [Thresholds](thresholds.csv) · [Manufacturing limits](frontier.csv)

Flight | Satellite excluding compute | Change | Orbit NPV ($bn) | Earth NPV ($bn) | Difference ($bn)
---:|---:|---|---:|---:|---:
$20m | $500k | same start | 2.50 | 7.03 | -4.53
$20m | $500k | delay 5 | 2.50 | 4.37 | -1.87
$20m | $500k | life 6 | 14.31 | 16.59 | -2.28
$20m | $500k | earth uptime 95 | 2.50 | 8.51 | -6.01
$20m | $500k | area 90 | -0.75 | 6.18 | -6.93
$20m | $500k | power 10 | 2.50 | 5.58 | -3.08
$20m | $500k | price fall 5 | -5.81 | -1.22 | -4.59
$20m | $500k | half sold | -12.29 | -7.56 | -4.73
$20m | $500k | half billed length | -18.19 | -13.47 | -4.73
$10m | $500k | same start | 4.95 | 7.03 | -2.09
$10m | $500k | delay 5 | 4.95 | 4.37 | 0.58
$10m | $500k | life 6 | 16.81 | 16.59 | 0.21
$10m | $500k | earth uptime 95 | 4.95 | 8.51 | -3.56
$10m | $500k | area 90 | 1.70 | 6.18 | -4.48
$10m | $500k | power 10 | 4.95 | 5.58 | -0.64
$10m | $500k | price fall 5 | -3.26 | -1.22 | -2.04
$10m | $500k | half sold | -9.35 | -7.56 | -1.78
$10m | $500k | half billed length | -15.25 | -13.47 | -1.78
$10m | $100k | same start | 7.98 | 7.03 | 0.95
$10m | $100k | delay 5 | 7.98 | 4.37 | 3.62
$10m | $100k | life 6 | 19.89 | 16.59 | 3.30
$10m | $100k | earth uptime 95 | 7.98 | 8.51 | -0.53
$10m | $100k | area 90 | 4.74 | 6.18 | -1.45
$10m | $100k | power 10 | 7.98 | 5.58 | 2.40
$10m | $100k | price fall 5 | -0.17 | -1.22 | 1.05
$10m | $100k | half sold | -6.01 | -7.56 | 1.56
$10m | $100k | half billed length | -11.60 | -13.47 | 1.87

## How to read the figures

![Site reuse on Earth and replacement in orbit](01-infrastructure.svg)

At full load 228,110,400 kWh covers one flight’s equivalent computers for four years. At 8.8 US cents/kWh the gross bill equals a $20m flight. Both investments have the same NPV at 18.5 cents with $500k per spacecraft.

![Investment parity by flight and spacecraft cost](02-costs.svg)

At $10m per flight the maximum non-compute cost at parity is $225,300 per satellite. A blank ceiling means Earth wins even with free non-compute hardware.

![Effect of shifting the entire terrestrial investment](03-timing.svg)

Delay shifts all ground purchases and receipts. Buyers wait and technology stays unchanged. The dates in the UK register supply context only.

## Capacity test

Beginning-of-life bounds for the selected target at constant availability, with equal flights and no attrition. Cargo excludes the dispenser. The fit check includes it.

Effective area | IT kW | Units per flight | Cargo t | Fits known limits
---:|---:|---:|---:|---
100% | 175.00 | 31 | 93.0 | True
95% | 170.76 | 32 | 96.0 | False
90% | 161.24 | 34 | 102.0 | False
85% | 151.73 | 36 | 108.0 | False

The selected manifest weighs 98 tonnes including flight hardware. Packing remains unverified. With commissioning and losses the fleet peaks at **958.5 MW**. It misses the target.

The programme launches 38,688 tonnes of spacecraft. Gross investment including development is $54.46bn. Peak cumulative funding need before financing is $13.15bn.

## Legacy reference · 100% ground availability

All money below in billions of constant US dollars. NOPAT is after-tax operating profit. NPV is measured at programme start. These scenarios assume full demand for the specified billable share, no terminal multiple and a fixed deployment commitment.

Annual fall in selling price | Year 5 revenue | Year 5 NOPAT | Orbit NPV | Ground NPV | Orbit less best of ground or no build
---:|---:|---:|---:|---:|---:
0% | 10.36 | 2.39 | 2.50 | 9.84 | -7.34
1% | 9.96 | 2.07 | 0.69 | 8.03 | -7.34
2% | 9.56 | 1.75 | -1.02 | 6.32 | -7.34
5% | 8.44 | 0.87 | -5.81 | 1.67 | -7.49
10% | 6.80 | -0.54 | -13.17 | -5.30 | -13.17
20% | 4.25 | -3.09 | -23.75 | -15.68 | -23.75
30% | 2.49 | -4.85 | -30.17 | -22.07 | -30.17
50% | 0.65 | -6.69 | -36.63 | -28.49 | -36.63
80% | 0.02 | -7.32 | -40.05 | -31.91 | -40.05

Zero orbital NPV at an annual realised price fall of **1.40%**. At flat prices the service needs $139.96 per million accepted answers or 74.6% utilisation at the assumed price. This is a project hurdle, with no assurance the ground comparison is beaten.

## Falling terrestrial costs

The following rows reduce the cost of each successive ground build by the configured annual rate. Pass-through is the fraction of that annual percentage fall reflected in retail prices.

Pass-through | Annual price decline | Orbit NPV | Ground NPV | Difference
---:|---:|---:|---:|---:
0% | 0.0% | 2.50 | 21.49 | -18.99
25% | 5.0% | -5.81 | 13.34 | -19.15
50% | 10.0% | -13.17 | 7.09 | -20.26
100% | 20.0% | -23.75 | -1.57 | -22.18

All figures are conditional on the unverified mission and customer assumptions. The model does not predict SpaceX earnings or stock value. See the [critical review](../../REVIEW.md).
