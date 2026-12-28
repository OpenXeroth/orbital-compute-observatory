# How v1.2 works

The [baseline](assumptions/baseline.json) is a stress test of an eight-year build starting in 2035. It uses constant 2026 US dollars. Nothing establishes that 2035, the prices or the throughput will be achieved. Change inputs to challenge the result. Section references map to the [evidence register](evidence/claims.csv).

## v1.2 investment comparisons

[comparisons.csv](releases/v1.2.0/comparisons.csv) reuses the quarterly cash flows described below. [experiments](model/comparisons.py) sets Earth uptime equal to orbital uptime before each named change. The current edition uses 90% for each. The historical reference in mission.selected, annual.csv and the price rows in scenarios.csv still uses 100% on Earth. Higher uptime reduces the number of ground computers needed to match a given orbital service.

The three packages specify the flight cost and non-compute hardware per satellite. They are reference ($20m and $500k), lower_fare ($10m and $500k) and lower_both ($10m and $100k). Each gets the same 34 tests. Fields identify overrides. All remaining inputs come from the baseline. Under a custom configuration these packages still impose their named flight and manufacturing assumptions.

- **same_start** supplies the same work at the same time. **delay_N** moves the entire ground investment N years later, leaving the last year of service later too. At flat prices ground NPV divides by 1.1 to the power N. No waiting penalty, contract expiry, alternative rental or gains from newer machines. **delay_5_price_fall_5** also lets the real fee decline on the calendar.
- **life_N** changes both computer lives and the spacecraft life, holding deliveries at 52 flights per year. A longer life grows peak capacity and assumes buyers for the extra work. This is a different fleet size. **earth_uptime_N** varies only ground equipment availability in percent. **area_N** applies N% of ideal net radiation before ageing. The model resizes the ground service to match.
- **power_N** uses N US cents/kWh. **price_fall_N** cuts the service fee by N% annually after launch, holding productivity fixed. **ground_cost_fall_10** reduces successive terrestrial cost per job without passing those savings on. **half_sold** sells 50% of available work. **half_billed_length** bills 250 tokens at unchanged throughput instead of 500. The latter isolates a pricing assumption. It is not a measured workload.
- NPV is discounted after-tax cash flow at programme start. **orbit_minus_earth_usd** compares building in orbit with building on Earth. **orbit_minus_best_alternative_usd** compares orbit with the better of Earth and doing nothing. The latter matters whenever Earth NPV is negative.

[thresholds.csv](releases/v1.2.0/thresholds.csv) separates the nominal bill for 31 × 175 kW × 1.2 × 8,760 hours × 4 years from a complete investment comparison. Electricity-only price is flight cost divided by those kWh. Full-project parity sets the NPV difference to zero, with commissioning, losses, downtime, tax and timed costs. Bisection uses $0–1/kWh and 50–100% ground uptime, with 42 steps and blanks outside the bracket. All stored rates are fractions or dollars/kWh. Precision helps reproduction and does not imply knowledge of the inputs.

[frontier.csv](releases/v1.2.0/frontier.csv) uses the same start, equal availability and flat prices. Flight cost and the non-compute cost of 31 spacecraft enter the same purchase and depreciation schedule. Solve for the combined budget at zero difference over $0–100m. Subtract each flight cost and divide by 31. A blank ceiling in this release means flight alone exceeds the budget. Tests reprice every feasible point. These are engineering cost targets conditional on the assumptions, not quotations.

At six cents the assumed electricity rate is close to the 2025 Texas industrial average of 6.35 cents (eia25). A future hyperscale contract may be priced differently. The UK dates in [uk.csv](evidence/uk.csv) distinguish electricity delivery and building opening. They cannot estimate the customer’s actual wait.

## What is connected

The mission calculation in [mission.py](model/mission.py) carries available power into accepted work, quarterly cash flows and project value. Only the selected manifest gets priced. A failed launch mass, scalar volume, panel-mass or zero-service check blocks the mission valuation. A smaller-than-target service is valued at its own output. Unknown packed size means all flight results are conditional. Even a volume pass cannot establish fit, interfaces, separation or access to the desired orbit.

[Results](releases/v1.2.0/results.json) also contain independent_bounds, the original v1.0 arithmetic checks. Those numbers ignore fleet feasibility and cannot be interpreted as linked economics. In particular, the $200/kg tariff only appears in isolated comparisons. The project pays for dedicated flights. No launch revenue is counted.

## Independent v1.0 input checks

| Field | Basis |
|---|---|
| June and larger power, area and solar | SpaceX transcript and specifications preserved side by side by Supercomputing News (june, star, scn). Treat average and sustained as comparable for this calculation. No flight performance implied. |
| Two faces | June description, extended to the larger design. The alternative counts the quoted m² as all emitting area. |
| Cold sky / illustration / stress | 0.88 and 2.7 K from the discussion, 0.91 and 220 K from Lee-Odinson, 0.80 and 260 K chosen to test sensitivity. No probability weights. |
| Coolant and panels | Dhinakaran's 85–70°C suggestion, assumed linear profile with 0/5/10 K drop. Uniform 65/70/75°C cases and 60-second burst chosen here. Panel densities 5/10 kg per m² from discussion and roadmap context (post, marco, icef). |
| Fleet | 1 GW, 52 dedicated successful launches/year, 3 or 5 years and 90 or 100% availability are scenarios. 100,000 kg is an upper-bound target (starmass). |
| Ground | Assumed four years, 8,760 hours/year, PUE 1.2, $0.06/kWh and straight-line allocation over 20 years. Only $11.3m/MW comes from JLL (jll), a global air-cooled shell and core forecast. |
| Flight and service | 3,000 kg, $200/kg, common hardware cost $3m per side and 80–110% relative output are sensitivity inputs. No vendor quote or measured output. |

The three-year fleet case and four-year cost case answer separate questions. Applying the short life to costs would require paying for replacement or shortening the comparison. Similarly the assumed 3,000 kg cannot fit 41 per 100-tonne flight. Scenarios should never be combined without checking consistency.

## Radiator and power

Assume compute power becomes heat. For footprint A in m², effective number of faces F, emissivity ε and kelvin temperatures, net kW is

    Q = F A ε σ (Twall⁴ − Tsink⁴) / 1000
    Twall = (1000 Q / (F A ε σ) + Tsink⁴)^(1/4)
    σ = 5.670374419 × 10⁻⁸ W m⁻² K⁻⁴

The effective sink represents incoming radiation once. A real model needs view factors, solar absorption, albedo, Earth infrared, operating attitude, deployment geometry and changes over time. The cold-sky correction per face relative to zero background is εσ × 2.7⁴. For a linear wall profile from a to b kelvin replace Twall⁴ by (a⁴ + a³b + a²b² + ab³ + b⁴)/5. This is the area integral including the uniform limit. The junction, fluid and panel have different temperatures. No pump, compressor, reliability or pressure-drop model is implied.

Wall margin = net rejection − average IT load. Solar margin = rated solar − average IT load, before losses or other users. For a burst of t seconds at unchanged rejection, excess heat in MJ is (peak − average) × t / 1000. Minimum additional electrical energy in MJ is max(0, peak − rated solar) × t / 1000. They cannot be added as one battery requirement. Thermal storage must recover between bursts.

## Fleet

At full availability take the ceiling of target IT kW divided by average unit kW. Multiply by quoted area once and by panel kg/m² for panel-only mass. No bus, plumbing or deployment allowance. At steady state, with equally sized flights and uniform lifetimes,

    units per flight = ceil(target kW / (unit kW × availability × flights/year × years))
    gross mass ceiling per unit = payload ceiling / units per flight

This is a long-run average after build-up. It omits commissioning delay, spares, attrition and packing. These are isolated v1.0 bounds. Use availability 1 if the quoted average already includes downtime. At fixed work a doubling of accepted requests per kWh halves energy demand, subject to integer rounding and capacity constraints. Training across tightly coupled accelerators requires a different test.

## One workload

**OCO-QA-1** is a proposed independent inference experiment. No inference results are claimed. The score tool reads paired client logs. It does not run a GPU benchmark.

* Use [Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/tree/a09a35458c702b33eeacc393d103063234e8bc28), BF16 weights, native chat template with generation prompt, one user message, greedy decoding, at most 32 new tokens. Stop at EOS.
* Cycle the [SQuAD validation split](https://huggingface.co/datasets/rajpurkar/squad/tree/7b6d24c440a36b6815f21b70d25016731768db1f) in published row order. Use the exact template below. Substitute the unaltered context and question. No answer caching. Use identical model and tokenizer revisions and report batching and software versions.
* A common London client offers both 175 kW IT installations the same open-loop schedules, including when unreachable. Test 10, 100 and 1,000 requests per second for 24 hours each, evenly spaced in integer milliseconds. Report each separately, with 100/s the primary case. Measure from scheduled send to final answer including queuing, transmission and retries. Publish the power trace and offered volume. Low load can conceal spare capacity.
* Score an answer correct if it equals any reference after case folding and collapsing whitespace on both sides. Compare the entire decoded answer, with special tokens removed. Count at most one final answer per offered request. A wrong, missing or late answer earns zero. A 24-hour run cannot establish multiyear availability.
* Record one CSV per system with exact header `request_id,sent_ms,elapsed_ms,correct`. Use ordered canonical decimal IDs from 0 to rate × 86,400 − 1 mapped to the same questions, with send offsets in milliseconds equal to floor(1,000 × ID / rate), elapsed milliseconds and 1 or 0. For no response leave elapsed blank and set correct to 0. Include every offered ID. The rate and 24-hour duration specify the complete schedule. The scorer streams each log against it, checks all IDs and offsets and trusts the supplied labels. Verify prompts and correctness separately. No prompt text or customer data is required in public logs.

~~~text
Answer with only the shortest exact span from the passage.
Passage: {context}
Question: {question}
~~~


Run `python3 -m model.score ground.csv orbit.csv --rate 100` for the primary test. Repeat for 10 and 1,000. Optional `--ground-kwh` and `--orbit-kwh` readings must cover the full run at the same metering boundary. The scorer reports Wh per accepted answer, missing and late completions, and p99 of returned answers rounded up to whole milliseconds with overflow above 2,000 ms. Missing attempts earn zero. Correct and late can overlap. Require identical quality checks and report the highest sustained rate meeting the agreed acceptance and latency thresholds. Three fixed rates only bracket saturation.

The 500 accepted answers/s per 175 kW used below cannot be established by a 100/s test. Measure at high offered load, then calibrate throughput at full available power without reapplying any downtime already in the observations. There is no automatic link from a short log to lifetime service.

## One spacecraft and its cohort

At operating age a in years, use the opening value for each quarter. The nominal 70°C wall is an assumed limit. The effective area fraction represents inactive area or fin losses independent of the background. To avoid double counting, the 10 kW bus load is charged once to electricity and its 10 kW heat once to the shared radiator.

    thermal IT = ideal net rejection × effective fraction × (1 − radiator loss)^a − shared heat
    electrical IT = rated array × delivered fraction × (1 − array loss)^a − bus kW
    usable IT = max(0, min(advertised average, thermal IT, electrical IT))

Rated array delivery starts at 95%. Each degradation rate is 0.5% annually. Neither rate comes from AI1 tests. Power at retirement is a separate end-point check. The model does not simulate eclipses, battery cycles, cold plates, coolant flow, component hotspots or correlations between failures. See [NASA power guidance](https://www.nasa.gov/smallsat-institute/sst-soa/power-subsystems/) and [thermal guidance](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/).

Annual flight attempts are spread across quarters by differencing cumulative rounded-down flight counts. The default is 13 flights per quarter for 32 quarters. There are 31 three-tonne spacecraft per attempt plus a five-tonne dispenser. The first quarter of service follows one quarter of commissioning. At 98% entry probability each cohort has 394.94 expected entries, then 2% permanent attrition per year. Surviving units are available 90% of the time, independently of utilisation. Use 100% if the reported average already includes outages. Each cohort retires after four service years. Later flights replace expiring cohorts. Cash flows continue through the final retirement. Expected values hide tail risk.

The steady-state table holds performance fixed at beginning of life, entry at 100% and attrition at zero. The linked case includes losses, costs and the assumed ramp. The model reports average available IT MW before demand, plus spacecraft tonnes placed on manifests. Failed entries need not reach orbit. The lifecycle charge is a configurable economic sensitivity per kg built at scheduled retirement, zero in the reference. Separate disposal expense is $30,000 per entry. Neither prices the full externalities of debris, launches, visibility or re-entry.

## Work, revenue and demand

The [Together listing](https://www.together.ai/models/qwen2-5-7b-instruct-turbo) records $0.30 per million tokens for both directions on a related FP8 model. The service protocol uses BF16. No quality equivalence, commercial availability, sales contract or buyer is assumed as evidence. Treat 500 billable tokens per accepted answer as an assumed blended conversion, including the expense of retries. It is not measured from the test set. A lower token count at the same price reduces receipts. Failed or late work earns nothing in this service convention.

    available MW = sum(survivors × availability × usable IT kW) / 1000
    cohort answers = available cohort kW / 175 × 500/s × 80% sold × seconds × productivity
    opening USD per million answers = 0.30 × 500 × (1 − prelaunch price decline)^9
    annual selling price = opening price × (1 − annual price decline)^programme year

The code uses the configured larger design kW, calendar-year gap and 8,760 hours/year. First programme year is zero. With unchanged prices the service needs buyers for about 69 trillion accepted answers in year five. Demand is an assumed sold share of capacity, without elasticity or guaranteed take-up. Hardware gains compound by manufacturing year, installed software gains by integer age, shared prelaunch gains by calendar-year gap. Capacity scales linearly with usable IT. The comparison holds task quality and completion deadline fixed. Model compression, networking and demand can break that relationship.

A decline in the **cost to produce** an answer need not pass through to the **price paid** by the buyer. The cost_transfer rows reduce the cost of new ground capacity by 20% for each successive annual vintage and multiply this annual percentage by 0, 0.25, 0.5 or 1 for the price fall. Earlier cohorts keep their original costs. The configured_transfer row reads the editable pass_through fraction. These are reduced-form scenarios. Avoid adding another productivity improvement for the same cost reduction. The selected mission uses its explicit annual_price_decline and ground_vintage_cost_decline. The buy_instead row replaces sales with the assumed avoided third-party bill falling at the specified cost rate. It assumes complete ability to stop purchasing. No sale is added to the saving.

## Incremental economics to SpaceX

Each spacecraft costs an assumed $3m of compute and $500,000 for the rest. Each dedicated flight consumes $20m of resources irrespective of payload. The latter is a hypothetical fully allocated cost based on $200/kg at 100 t, independent of the tariff in the old comparison. An optional after-tax opportunity charge captures displaced business, zero in the reference. The [10-Q](https://www.sec.gov/Archives/edgar/data/1181412/000162828026066880/spcx-20260930.htm) documents the principle of eliminating internal launch revenue. The [Q3 release](https://www.sec.gov/Archives/edgar/data/1181412/000162828026066482/spaceexplorationtechnologi.htm) combines several businesses. It cannot determine AI1 pricing or margins.

Charge $1bn of development at programme start without a tax credit and $100,000 per surviving unit-year for operations including links, ground stations and risk allowance. These are placeholders. No tariff, launch contract or claim about SpaceX's internal costs follows. Charge all attempted units and launch outlays even on failure. Straight-line depreciation spreads each cohort’s paid capital over its planned service life, including the expected cost of failed units. Actual impairment timing could differ. No terminal multiple, hardware resale, debt, working capital, tax loss carryforwards or pre-start expenditures beyond this development allowance. No residual orbital or computing hardware value is assumed.

    operating profit = external revenue or avoided purchases − operating costs − depreciation
    NOPAT = operating profit − 21% × max(0, operating profit)
    end-quarter operating cash = NOPAT + depreciation
    NPV = − development + sum(end cash / (1+r)^((t+1)/4) − opening outlays / (1+r)^(t/4))

Quarter t begins at zero. Annual real r = 10%. The 21% charge is illustrative on positive quarterly operating profit. NOPAT approximates after-tax operating contribution before financing. Free cash flow also deducts investment. Peak funding is the largest undiscounted cumulative shortfall after opening commitments. total_invested includes development, spacecraft and launch outlays before financing. Negative cases assume all scheduled flights proceed. The one-year deployment case shows a limited commitment with the same development bill.

Project NPV is a possible addition to operating asset value at start if the alternative is doing nothing. Subtract ground NPV for the mutually exclusive build decision. incremental_vs_best instead subtracts max(0, ground NPV). The reference-year fields discount these figures another nine years assuming all project flows start in 2035. They are conditional present values, with no probability weighting or inference about what markets already price. Do not add the value of launch revenue, internal inference savings and external sales for the same work. A discretionary investor can decline a negative project.

The model solves separately for the selling-price erosion that drives standalone NPV to zero and the flat-price multiplier required to break even. The latter also scales required utilisation because demand affects receipts only. Null means no feasible root within the search (0–100% erosion or up to 1,024× price). An implied utilisation above 100% is unattainable. The pre-tax cost per million uses discounted costs divided by discounted accepted answers and excludes tax effects.

## Matched ground alternative

At entry the ground operator buys enough 175 kW equivalents to match each cohort’s highest required service rate, accounting for its own availability and relative productivity. Shared software gains cancel in sizing. Provisioned equipment is paid for at entry and depreciated over the same life. Ground availability starts at 100%, deliberately favourable to ground. Test 90% separately. Ground operations are $50,000 per provisioned unit-year. Electricity follows output at the configured tariff and PUE, with demand utilisation treated as paid share of full service capacity. There is no automatic power saving for unsold capacity. Fixed plant and staffing stay until cohort retirement.

Use an annual shell charge based on [JLL p. 25](https://www.jll.com/content/dam/jllcom/en/global/documents/reports/research-reports/26-research-global-data-center-outlook-new.pdf#page=25) and the [capital recovery factor](https://atb.nlr.gov/electricity/2024/equations_%26_variables), treating capacity as divisible with the remaining life recoverable through future users. For years n and real discount r, A(n) = [1 − (1 + r)^(-n)] / r, or n at zero. The annual shell charge per equivalent is $1,977,500 / A(20). The linked comparison charges one quarter at each quarter end. The separate capital_recovery check reproduces four year-end payments at the single-unit boundary. Neither is a firm bid, and ground build time, residual value, local grid prices, land and fit-out need quotes.

A ground delay shifts the entire alternative, including its expiry, by whole years. Calendar selling prices continue to fall. Demand remains available and the delayed build retains the same vintage technology. This favours an orbital head start over an alternative that also improves while waiting. The [UK cases](evidence/uk.csv) illustrate different milestones. Their dates are not inputs to the cash flows. They do not establish a typical delay.

## Reproduction

[scenarios.py](model/scenarios.py) gives each row’s overrides. All rows inherit the common baseline except the explicit edits, including the annual price path. [annual.csv](releases/v1.2.0/annual.csv) covers the selected path only. Discounting uses unrounded quarters. Tests include a hand-calculated single flight, zero-rate reconciliation and deliberately infeasible configurations. Use the [v1.0 tag](https://github.com/OpenXeroth/orbital-compute-observatory/tree/v1.0.0) for the original independent estimates.
