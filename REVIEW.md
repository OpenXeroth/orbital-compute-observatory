# Reading v1.2 critically

Compare [the 102 cases](releases/v1.2.0/comparisons.csv) using the same ground availability before drawing conclusions. Equal 90% equipment uptime is a controlled comparison. It is not an observed reliability estimate. In the cheap-flight, cheap-spacecraft case, the orbital lead disappears around 93.15% terrestrial uptime or with a 10% loss of effective radiator area. A 5% annual real fee decline makes both projects unattractive even where orbit ranks first.

The reference model assumes 500 billable tokens per paid answer, a flat 2026 proxy fee through 2035, 500 accepted answers per second per available unit and 80% of output sold. None is an observed AI1 sale. Halving billed length alone reduces reference orbital NPV from +$2.50bn to −$18.19bn. A quote for accepted work and an audited workload trace are prerequisites for an earnings claim. The 102 rows are dependent experiments on the same assumptions. Counting wins would have no probabilistic meaning.

The delay chart holds hardware and demand fixed and shifts the full terrestrial project. A better test would use two binding delivery schedules for the same expiring order, including rental options. A first launch gives no guarantee about time to deliver a gigawatt. The four-year case peaks below that target. The six-year case supplies more work and assumes that it sells.

The tests check the historical series, independently discount delayed ground cash flows and reprice break-even points. Neither arithmetic checks nor the existence of a favourable case establishes engineering feasibility or commercial viability.

## Archived v1.1 notes

### Decision before LinkedIn publication

**Publish the argument as a conditional experiment. Do not pitch a SpaceX price target or present 1.4% as a property of orbital computing.** This is an internal critical review of the model and article, without independent external engineering sign-off.

## Where the draft could mislead

The opening pairs a fifth-year profit with a negative NPV. They answer different questions. The profit is after-tax operating contribution before financing for a single year. The NPV covers all investments and service through retirement. Starting in 2035, a 5% annual real decline leaves $872m of operating profit after illustrative tax in 2039 and a $5.81bn shortfall against a 10% real hurdle. A negative NPV is an opportunity cost relative to that hurdle, rather than an accounting loss of that size.

The $2.50bn flat-price project value is a conditional 2035 sum. Its nine-year discount back to 2026 gives $1.06bn. The matched build yields $9.84bn at the start, so the choice of orbit over that build would forgo $7.34bn then, or $3.11bn at the reference date. Do not add these alternative values together. No public evidence establishes a probability of success, previously priced expectations or the effect on the share price. A rational operator could stop or redesign the programme as conditions change.

The article credits commenters for their objections. The specific 2035 start, missions, costs, effective area, throughput, demand and financial conclusions are our scenarios. The initial 110/160 m² comparison survives in the original edition. The precision of its 0.26% area saving is too strong for rounded design disclosures.

## Engineering challenge

- **Manifest.** At 31 units plus a five-tonne allowance the flight weighs 98 tonnes. The nominal spare mass is only two tonnes for the flight. A 3,065 kg unit already takes it over 100 tonnes. The actual orbit-specific payload, packed dimensions and deployment reliability remain unknown. The quoted specific power has an ambiguous denominator. No bottom-up mass build is available. At 5 kg/m², panels alone use 800 kg of the assumed 3,000 kg.
- **Temperature.** At 70°C, the calculation needs 97.2% of ideal net rejection to carry 175 kW plus 10 kW on the shared loop. A 15% effective-area loss yields 152 kW of IT at entry. In the linked ageing case this change reduces peak fleet IT to 823 MW and flat-price NPV to −$2.76bn. A higher operating temperature could reverse that result. Chip limits and heat-path resistances have to support it. We still lack measured thermal traces and radiation-induced failure rates.
- **Availability.** Commissioning, permanent attrition, downtime and demand are separate. If advertised average power already includes downtime, adjust the factor. Neither constant 95% array delivery nor uniform radiation from both faces proves continuity through actual orbits. The programme can support fewer than 1,000 MW. No revenue is assigned to the missing capacity.
- **Lifecycle.** The schedule builds 12,896 spacecraft, 38,688 tonnes before dispensers. Disposal is provisioned. An extra illustrative $100/kg lifecycle cost removes about $1.45bn of present value at launch. This is a cost sensitivity, with no estimate of actual external damage. Environmental permission, safe deorbit, collisions and traffic management could prevent scaling entirely.

## Investment challenge

Use [the scenario rows](releases/v1.1.0/scenarios.csv) to reproduce each comparison.

| Challenge | Consequence |
|---|---|
| Only 50% of capacity sells at the reference price | NPV falls to −$12.29bn. Real buyers and contracts matter more than the third decimal place in radiator efficiency. |
| The starting price halves | NPV falls to −$18.19bn even if prices then hold. The FP8 list price is weak evidence for BF16 realised economics at scale. |
| Both new hardware vintages improve 20% annually | Standalone orbital NPV survives about 12.0% annual price erosion. At 10% erosion it is +$4.32bn against +$11.66bn for ground. Buyers must absorb the additional volume. |
| Only ground production costs fall 20% per successive vintage | With unchanged selling prices orbital NPV is unchanged. Ground NPV increases to $21.49bn. The savings accrue to the cheaper supplier. |
| Both services provide 90% availability | Flat-price ground NPV falls to $7.03bn and still beats orbit. Ground only needs enough machines to match service, with fractional procurement assumed. |
| A two-year ground delay | Ground value falls to $8.13bn at flat prices, still well above orbit. The model shifts the entire project. A customer with a fixed contract end date could value early capacity much more. |
| Cheaper hardware and flights, equal uptime and 10% annual gains on both sides | At 5% erosion the joint_upside case wins by $951m. It needs a $100,000 spacecraft outside the computer and a $10m flight. Those cost assumptions have no supporting quote. |
| Fixed eight-year commitment at 20% price erosion | −$23.75bn versus −$2.69bn for one year of deployments under the same price path. A staged investment changes how much is at risk. Neither path is an optimised exercise strategy. |

The most serious omission is a credible volume and price curve. The model cannot establish demand for 69 trillion short answers per year. Higher throughput is useful only if jobs sell and network capacity, quality and latency hold. Equal output also assumes substitutable service and equal margins before infrastructure. Private data constraints, long-context workloads, proprietary software, capacity reservations and remote sensing could change the product. Efficiency gains from software may reach both fleets. The model cannot attribute the whole value of a software subscription to hosting.

A conventional buyer can also lease or use existing powered capacity. The matched terrestrial build represents one alternative. Compare actual offers and avoidable purchase bills. Ground shell recovery assumes future reuse. The ground scenario lacks the same commissioning risk, financing delays and some expenses. Conversely the space scenario assumes low costs, dedicated launches, no upfront expense before the programme date and no competing use of rockets by default. No insurance quote, contract margin, detailed tax model, operational replacement reserve or full orbital lifecycle inventory is available.

## What would change the conclusion

Ask for a flight-ready mass breakdown, payload to the chosen orbit, stowed layout and repeated hot-orbit workloads. Then require an enforceable service order specifying quality, latency, volume and net receipts, plus a ground quote for the same start date. Track fleet failures, new-vintage efficiency and realised price per accepted answer annually. A customer contract at a fixed price only helps for the volume and duration it actually covers.

## Checks performed

[An independent calculation](tests/test_crosscheck.py) recomputes every quarter of all nine price paths without importing model code. It matches both discounted series to a cent. Other tests exercise failed manifests, changes in solar input, commissioning, cash reconciliation, break-even roots and incomplete schedules. These establish arithmetic consistency. They cannot establish the physical or market assumptions. The code permits reproduction and sensitivity testing without downloading the model weights.
