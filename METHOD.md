# What the baseline measures

The [input file](assumptions/baseline.json) is the numerical source of truth. Section references point to IDs in [claims.csv](evidence/claims.csv). A source for a design number does not validate the scenarios we apply to it. All monetary values are illustrative nominal US dollars.

## Input boundaries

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

This is a long-run average after build-up. It omits commissioning delay, spares, attrition and packing. Use availability 1 if the quoted average already includes downtime. At fixed work a doubling of accepted requests per kWh halves energy demand, subject to integer rounding and capacity constraints. Training across tightly coupled accelerators requires a different test.

## One workload

**OCO-QA-1** is a proposed independent inference experiment. No inference results are claimed. The score tool reads paired client logs. It does not run a GPU benchmark.

* Use [Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/tree/a09a35458c702b33eeacc393d103063234e8bc28), BF16 weights, native chat template with generation prompt, one user message, greedy decoding, at most 32 new tokens. Stop at EOS.
* Cycle the [SQuAD validation split](https://huggingface.co/datasets/rajpurkar/squad/tree/7b6d24c440a36b6815f21b70d25016731768db1f) in published row order. Use the exact template below. Substitute the unaltered context and question. No answer caching. Use identical model and tokenizer revisions and report batching and software versions.
* A common London client offers both 175 kW IT installations the same open-loop schedules, including when unreachable. Test 10, 100 and 1,000 requests per second for 24 hours each, evenly spaced in integer milliseconds. Report each separately, with 100/s the primary case. Measure from scheduled send to final answer including queuing, transmission and retries. Publish the power trace and offered volume. Low load can conceal spare capacity.
* Score an answer correct if it equals any reference after case folding and collapsing whitespace on both sides. Compare the entire decoded answer, with special tokens removed. Count at most one final answer per offered request. A wrong, missing or late answer earns zero. A 24-hour run cannot establish multiyear availability.
* Record one CSV per system with exact header `request_id,sent_ms,elapsed_ms,correct`. Use unique sequence IDs mapped to the same questions, integer send offsets relative to test start, elapsed milliseconds and 1 or 0. For no response leave elapsed blank and set correct to 0. Include every offered ID. Verify the full schedule, prompt and correctness labels separately. The scorer checks pairing and timing, and trusts the supplied labels. No prompt text or customer data is required in public logs.

~~~text
Answer with only the shortest exact span from the passage.
Passage: {context}
Question: {question}
~~~

Run `python3 -m model.score ground.csv orbit.csv`. The output ratio q is accepted orbital answers / accepted ground answers. Ground must complete some work. Zero orbital completions means the service fails. For q > 0 add the measured ratio to a local copy of comparison.work_ratios to explore pricing. Extrapolation over four years is a separate assumption. Include outages in q only once. No official MLPerf result is implied.

## Cost of equivalent work

For p kW average IT draw, assume the same hardware expenditure H on each side and a common comparison period. The two systems can deliver different quantities of accepted work.

    electricity = p × PUE × 8760 × years × tariff
    shell allocation = p / 1000 × shell USD/MW × years / shell life
    G = electricity alone or electricity + shell allocation
    L = launch kg × launch USD/kg
    (H + L + X) / orbital answers = (H + G) / ground answers
    maximum X = q × (H + G) − H − L

X is the net remaining orbital premium, including spacecraft, different hardware prices, operations, ground stations, risk and disposal less any omitted ground costs at parity. Put any material ground costs inside G before scaling by q. A positive ceiling is room to pay these costs. A negative one requires other savings. At q = 1, H cancels, the launch ceiling before extras is G / kg. At X = 0, q must reach (H + L) / (H + G). Do not infer profit from either.

No financing, replacement reserve, residual value, launch failure rate, environmental price or time advantage is included. A future comparison should measure first useful service and full delivery separately, compare the best realistic ground alternative and value earlier service using incremental margin only. Keep avoided cost and additional revenue distinct.

## Evidence limits

The UK file is a deliberately selected set of ten public examples across England, Scotland and Wales. It includes past commissioning events and pending targets. It is neither a national inventory nor a representative delay sample. Each row is one source statement. A blank means unknown or omitted. Source dates on undated pages are blank. Baseline observation date is 28 December 2026. Repeated project IDs preserve different milestone definitions and conflicting sizes. Never sum rows. The 97 and 98 MW Hayes expansion figures both remain in the file. None of these sites supplies a price quote to this model.

Dates in the claims file identify publication, revision, capture or review at the precision available. Live links can change. Consult the cited historical comparison for the paired designs. Research papers, operator announcements, targets and comments have distinct evidentiary weight. No reader comments are used as flight measurements.
