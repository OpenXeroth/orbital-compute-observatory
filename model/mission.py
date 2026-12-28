"""Linked engineering limits, quarterly cohorts and incremental unlevered value."""

from collections import defaultdict
from math import ceil, floor, isfinite

from . import capacity_kw

Q = 4
SECONDS = 8760 * 3600


def validate(cfg):
    m = cfg["mission"]
    for k, v in m.items():
        if k == "refs" or (v is None and k in ("stowed_m3", "usable_volume_m3")):
            continue
        if type(v) not in (int, float) or not isfinite(v) or (v < 0 and k != "wall_c"):
            raise ValueError(f"Invalid mission input {k}")
    for k in ("start_year", "deployment_years", "service_years", "units_per_flight", "commission_quarters"):
        if type(m[k]) is not int or (k != "commission_quarters" and m[k] < 1):
            raise ValueError(k)
    for k in (
        "ground_availability",
        "effective_area",
        "availability",
        "array_delivery",
        "entry_probability",
        "utilisation",
        "annual_attrition",
        "annual_array_loss",
        "annual_radiator_loss",
        "annual_price_decline",
        "annual_ground_cost_decline",
        "pass_through",
        "prelaunch_price_decline",
        "tax_rate",
    ):
        if m[k] > 1:
            raise ValueError(k)
    for k in (
        "ground_availability",
        "stowed_m3",
        "usable_volume_m3",
        "billed_tokens_per_accepted",
        "reference_usd_million_tokens",
        "accepted_per_second",
    ):
        if m[k] == 0:
            raise ValueError(k)
    if type(m["ground_delay_years"]) is not int or type(m["price_reference_year"]) is not int:
        raise ValueError("Whole years required")
    if (m["stowed_m3"] is None) != (m["usable_volume_m3"] is None):
        raise ValueError("Supply both stowed and usable volume or neither")
    if m["ground_vintage_cost_decline"] > 1:
        raise ValueError("Invalid ground cost path")
    if m["start_year"] < m["price_reference_year"]:
        raise ValueError("Start precedes price reference")
    f = cfg["fleet"]
    if type(f["launches_year"]) is not int or f["launches_year"] < 1:
        raise ValueError("Expected integer annual flights")
    if cfg["comparison"]["years"] != m["service_years"]:
        raise ValueError("Use the same comparison and service life")


def limits(cfg, age=0, area_fraction=None):
    m = cfg["mission"]
    d = cfg["designs"]["larger"]
    env = cfg["environments"]["illustration"]
    area = m["effective_area"] if area_fraction is None else area_fraction
    ideal = capacity_kw(m["wall_c"], m["wall_c"], d["area_m2"], env)
    heat = ideal * area * (1 - m["annual_radiator_loss"]) ** age - m["shared_heat_kw"]
    power = d["solar_kw"] * m["array_delivery"] * (1 - m["annual_array_loss"]) ** age - m["bus_kw"]
    return dict(thermal_it_kw=heat, electrical_it_kw=power, usable_kw=max(0, min(heat, power, d["average_kw"])))


def physical(cfg):
    validate(cfg)
    m, f, c = cfg["mission"], cfg["fleet"], cfg["comparison"]
    n = m["units_per_flight"]
    mass = c["launch_mass_kg"]
    mass_limit = max(0, floor((f["payload_ceiling_kg"] - m["dispenser_kg"]) / mass))
    volume_limit = None
    if m["usable_volume_m3"] is not None and m["stowed_m3"] is not None:
        volume_limit = floor(m["usable_volume_m3"] / m["stowed_m3"])
    errors = []
    if n > mass_limit:
        errors.append("mass")
    if volume_limit is not None and n > volume_limit:
        errors.append("volume")
    if limits(cfg)["usable_kw"] <= 0 or not m["availability"] * m["entry_probability"]:
        errors.append("no live capacity")
    if mass <= cfg["designs"]["larger"]["area_m2"] * min(f["panel_kg_m2"]):
        errors.append("panel alone exhausts launch mass")
    bounds = []
    for frac in [1, 0.95, 0.90, 0.85]:
        row = limits(cfg, area_fraction=frac)
        factor = row["usable_kw"] * m["availability"] * m["service_years"] * f["launches_year"]
        need = ceil(f["target_kw"] / factor) if factor else None
        bounds.append(
            dict(
                effective_area=frac,
                **row,
                units=need,
                cargo_kg=need * mass if need else None,
                fits_known_limits=bool(need and need <= mass_limit and (volume_limit is None or need <= volume_limit)),
            )
        )
    return dict(
        begin=limits(cfg),
        end=limits(cfg, m["service_years"]),
        mass_limit=mass_limit,
        volume_limit=volume_limit,
        manifest_kg=n * mass + m["dispenser_kg"],
        packing_verified=False,
        blocking=errors,
        status="blocked" if errors else "conditional",
        no_attrition_bounds=bounds,
    )


def annuity(years, rate):
    return (1 - (1 + rate) ** (-years)) / rate if rate else years


def ground(cfg):
    c, m = cfg["comparison"], cfg["mission"]
    p = cfg["designs"]["larger"]["average_kw"]
    rate = m["discount_rate"]
    term = annuity(c["years"], rate)
    shell = p / 1000 * c["shell_usd_mw"] / annuity(c["shell_years"], rate)
    electricity = p * c["pue"] * 8760 * c["usd_kwh"]
    launch = c["launch_mass_kg"] * c["launch_usd_kg"]
    h = c["common_compute_usd"]
    return dict(
        annual_building_usd=shell,
        annual_electricity_usd=electricity,
        pv_building_usd=shell * term,
        pv_electricity_usd=electricity * term,
        launch_only_allowance_usd={
            str(q): q * (h + (shell + electricity) * term) - h - launch for q in c["work_ratios"]
        },
    )


def cohorts(cfg):
    """One physical schedule, reused across prices. Cash spent at quarter opening."""
    m, c, f = cfg["mission"], cfg["comparison"], cfg["fleet"]
    g = ground(cfg)
    rated = cfg["designs"]["larger"]["average_kw"]
    life = Q * m["service_years"]
    quarters = Q * m["deployment_years"]
    lag = m["commission_quarters"]
    h = c["common_compute_usd"]
    rows = [defaultdict(float) for _ in range(quarters + lag + life - 1)]
    for t in range(quarters):
        flights = ((t + 1) * f["launches_year"]) // Q - (t * f["launches_year"]) // Q
        built = flights * m["units_per_flight"]
        entered = built * m["entry_probability"]
        capex = built * (h + m["spacecraft_ex_compute_usd"]) + flights * m["flight_cost_usd"]
        rows[t]["capex"] += capex
        rows[t]["opportunity"] += flights * m["displaced_margin_per_flight_usd"]
        rows[t]["attempts"] += flights
        rows[t]["built"] += built
        start = t + lag
        vintage = t // Q
        pre_gain = (1 + m["prelaunch_productivity_gain"]) ** (m["start_year"] - m["price_reference_year"])
        gain = pre_gain * (1 + m["new_orbit_productivity_gain"]) ** vintage
        ground_gain = pre_gain * (1 + m["new_ground_productivity_gain"]) ** vintage
        ground_factor = (1 - m["ground_vintage_cost_decline"]) ** vintage
        block = []
        for i in range(life):
            age = i / Q
            active = entered * (1 - m["annual_attrition"]) ** age
            kw = active * m["availability"] * limits(cfg, age)["usable_kw"]
            equivalent = kw / rated * gain * (1 + m["installed_gain"]) ** (i // Q)
            block.append((active, kw, equivalent))
        # Size ground provision for the same cohort's peak delivered throughput.
        units = (
            max(b[2] / (1 + m["installed_gain"]) ** (i // Q) for i, b in enumerate(block)) / ground_gain * ground_factor
        )
        units /= m["ground_availability"]
        rows[start]["ground_capex"] += units * h
        rows[start]["entered"] += entered
        for i, (active, kw, equivalent) in enumerate(block):
            r = rows[start + i]
            r["live"] += active
            r["mw"] += kw / 1000
            r["answers"] += equivalent * m["accepted_per_second"] * m["utilisation"] * SECONDS / Q
            r["opex"] += active * m["operations_unit_year_usd"] / Q
            r["depreciation"] += capex / life
            r["ground_depreciation"] += units * h / life
            r["ground_opex"] += units * (g["annual_building_usd"] + m["ground_ops_unit_year_usd"]) / Q
            r["ground_opex"] += (
                equivalent
                / ground_gain
                / (1 + m["installed_gain"]) ** (i // Q)
                * ground_factor
                * g["annual_electricity_usd"]
                / Q
            )
        rows[start + life - 1]["opex"] += entered * m["disposal_per_unit_usd"]
        rows[start + life - 1]["opex"] += built * c["launch_mass_kg"] * m["lifecycle_cost_per_kg_usd"]
    return rows


def value(cfg, rows, decline=None, price_scale=1, internal=False, detail=False):
    """One route to market per run. All figures in constant reference-year dollars."""
    m = cfg["mission"]
    rate = m["discount_rate"]
    if decline is None:
        decline = m["annual_price_decline"]
    base = m["reference_usd_million_tokens"] * m["billed_tokens_per_accepted"] / 1e6
    base *= price_scale * (1 - m["prelaunch_price_decline"]) ** (m["start_year"] - m["price_reference_year"])
    dev = m["upfront_development_usd"]
    pv = -dev
    terrestrial_pv = 0
    capital = dev
    cumulative = -dev
    funding = dev
    pv_answers = pv_cost = 0
    annual = defaultdict(lambda: defaultdict(float))
    delay = m["ground_delay_years"]
    for t, r in enumerate(rows):
        y = t // Q
        price = base * (1 - decline) ** y
        revenue = r["answers"] * price
        begin = (1 + rate) ** (-t / Q)
        end = (1 + rate) ** (-(t + 1) / Q)
        capital += r["capex"]
        cumulative -= r["capex"] + r["opportunity"]
        funding = max(funding, -cumulative)
        pv_answers += r["answers"] * end
        pv_cost += (r["capex"] + r["opportunity"]) * begin + r["opex"] * end
        for prefix in ("", "ground_"):
            ebit = revenue * ((1 - decline) ** delay if prefix else 1) - r[prefix + "opex"] - r[prefix + "depreciation"]
            tax = max(0, ebit) * m["tax_rate"]
            nopat = ebit - tax
            flow = nopat + r[prefix + "depreciation"]
            change = flow * end - r[prefix + "capex"] * begin
            if prefix:
                terrestrial_pv += change / (1 + rate) ** delay
            else:
                pv += change - r["opportunity"] * begin
                cumulative += flow
            if detail:
                a = annual[y + delay if prefix else y]
                a[prefix + "ebit"] += ebit
                a[prefix + "nopat"] += nopat
                a[prefix + "free_cash_flow"] += flow - r[prefix + "capex"]
        if detail:
            a = annual[y]
            for k in (
                "answers",
                "attempts",
                "built",
                "entered",
                "capex",
                "ground_capex",
                "opex",
                "ground_opex",
                "depreciation",
                "opportunity",
                "ground_depreciation",
            ):
                annual[y + delay if k.startswith("ground_") else y][k] += r[k]
            a["average_mw"] += r["mw"] / Q
            a["benefit"] += revenue
            a["price_per_million_answers"] = price * 1e6
            annual[y + delay]["ground_benefit"] += revenue * (1 - decline) ** delay
    if detail:
        annual[0]["free_cash_flow"] -= dev
        for a in annual.values():
            a["free_cash_flow"] -= a["opportunity"]
    reference_df = (1 + rate) ** (m["price_reference_year"] - m["start_year"])
    result = dict(
        project_pv_reference_year=pv * reference_df,
        incremental_pv_reference_year=(pv - max(0, terrestrial_pv)) * reference_df,
        annual_decline=decline,
        route="avoided purchase" if internal else "incremental sales",
        project_npv=pv,
        ground_npv=terrestrial_pv,
        advantage_over_build=pv - terrestrial_pv,
        incremental_vs_best=pv - max(0, terrestrial_pv),
        peak_funding=funding,
        total_invested=capital,
        pretax_cost_per_million_answers=(pv_cost + dev) * 1e6 / pv_answers if pv_answers else None,
    )
    if detail:
        result["years"] = [dict(year=m["start_year"] + y, **a) for y, a in sorted(annual.items())]
    return result


def breakeven(cfg, rows):
    """Find the flat realisation floor and largest tolerable annual price fall."""

    def pv(d, s=1):
        return value(cfg, rows, d, s)["project_npv"]

    def bisect(lo, hi, passes):
        for _ in range(60):
            mid = (lo + hi) / 2
            if passes(mid):
                hi = mid
            else:
                lo = mid
        return hi

    if pv(0, 1024) < 0:
        floor_scale = None
    else:
        floor_scale = bisect(0, 1024, lambda scale: pv(0, scale) >= 0)
    threshold = None if pv(0) < 0 else (1 if pv(1) >= 0 else bisect(0, 1, lambda d: pv(d) < 0))
    m = cfg["mission"]
    opening = (
        m["reference_usd_million_tokens"]
        * m["billed_tokens_per_accepted"]
        * (1 - m["prelaunch_price_decline"]) ** (m["start_year"] - m["price_reference_year"])
    )
    return dict(
        flat_price_multiplier=floor_scale,
        max_annual_decline=threshold,
        flat_usd_per_million_answers=None if floor_scale is None else floor_scale * opening,
        min_flat_utilisation=None if floor_scale is None else floor_scale * m["utilisation"],
    )


def integrated(cfg):
    check = physical(cfg)
    summary = dict(physical=check, capital_recovery=ground(cfg))
    if check["blocking"]:
        return summary
    rows = cohorts(cfg)
    reached = next((t for t, r in enumerate(rows) if r["mw"] * 1000 >= cfg["fleet"]["target_kw"]), None)
    summary.update(
        peak_mw=max(r["mw"] for r in rows),
        target_first_quarter=None if reached is None else reached + 1,
        launched_tonnes=sum(r["built"] for r in rows) * cfg["comparison"]["launch_mass_kg"] / 1000,
        expected_entries=sum(r["entered"] for r in rows),
        expected_retirements=sum(r["entered"] for r in rows)
        * (1 - cfg["mission"]["annual_attrition"]) ** cfg["mission"]["service_years"],
        first_service_quarter=next((i + 1 for i, r in enumerate(rows) if r["mw"] > 0), None),
        selected=value(cfg, rows, detail=True),
        break_even=breakeven(cfg, rows),
    )
    return summary
