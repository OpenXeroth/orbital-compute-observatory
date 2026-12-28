# Orbital Compute Observatory v1.1.0 · 2026-12-28

[Method](../../METHOD.md) · [Assumptions](../../assumptions/baseline.json) · [CSV sensitivity runs](scenarios.csv) · [Annual cash flows](annual.csv)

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

## Sales sensitivity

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
