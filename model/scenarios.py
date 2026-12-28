"""Price, cost and productivity sensitivities. Each row is a separate decision."""

from .mission import breakeven, cohorts, physical, value


def sweep(cfg):
    m = cfg["mission"]
    if physical(cfg)["blocking"]:
        return []
    rows = []

    def add(name, decline, *, internal=False, **overrides):
        data = dict(cfg, mission=dict(m, **overrides))
        case = data["mission"]
        if physical(data)["blocking"]:
            return
        stream = cohorts(data)
        result = value(data, stream, decline=decline, internal=internal, detail=True)
        years = result.pop("years")
        y5 = next((row for row in years if row["year"] == case["start_year"] + 4), {})
        rows.append(
            dict(
                case=name,
                **result,
                **breakeven(data, stream),
                year5_benefit=y5.get("benefit", 0),
                year5_ebit=y5.get("ebit", 0),
                year5_nopat=y5.get("nopat", 0),
                year5_fcf=y5.get("free_cash_flow", 0),
                peak_mw=max(r["mw"] for r in stream),
            )
        )

    for d in (0, 0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.50, 0.80):
        add(f"price_{round(d * 100)}", d)
    d = m["annual_ground_cost_decline"]
    for fraction in (0, 0.25, 0.5, 1):
        add(f"cost_transfer_{int(fraction * 100)}", d * fraction, ground_vintage_cost_decline=d)
    add("buy_instead", d, internal=True)
    add("configured_transfer", d * m["pass_through"], ground_vintage_cost_decline=d)
    add("prior_decline_5", 0.05, prelaunch_price_decline=0.05)
    add("prior_decline_10", 0.10, prelaunch_price_decline=0.10)
    add("ground_2_years_later", 0, ground_delay_years=2)
    add("ground_5_years_later", 0, ground_delay_years=5)
    add("ground_15_years_later", 0, ground_delay_years=15)
    add("ground_build_available", 0, ground_delay_years=0, ground_vintage_cost_decline=0.10)
    add("orbit_only_faster", 0.10, new_orbit_productivity_gain=0.20)
    add("both_faster", 0.10, new_orbit_productivity_gain=0.20, new_ground_productivity_gain=0.20)
    add(
        "shared_software",
        0.10,
        new_orbit_productivity_gain=0.12,
        new_ground_productivity_gain=0.12,
        installed_gain=0.12,
    )
    add("lower_launch_cost", 0, flight_cost_usd=10000000)
    add("lighter_cost_structure", 0, flight_cost_usd=10000000, spacecraft_ex_compute_usd=100000)
    add("cheap_ship_falling_price", 0.05, flight_cost_usd=10000000, spacecraft_ex_compute_usd=100000)
    add("opportunity_cost", 0, displaced_margin_per_flight_usd=5000000)
    add("thermal_85", 0, effective_area=0.85)
    add("slow_demand", 0, utilisation=0.50)
    add("fast_demand", 0.05, utilisation=0.95)
    add("high_throughput", 0.10, accepted_per_second=750)
    add("low_throughput", 0, accepted_per_second=100)
    add("one_year_launches", 0.20, deployment_years=1)
    add("discount_15", 0, discount_rate=0.15)
    add("ground_same_uptime", 0, ground_availability=m["availability"])
    add("lifecycle_100", 0, lifecycle_cost_per_kg_usd=100)
    add("prelaunch_shared_gain", 0.1, prelaunch_price_decline=0.10, prelaunch_productivity_gain=1 / 0.9 - 1)
    add("lower_transfer_price", 0, reference_usd_million_tokens=m["reference_usd_million_tokens"] * 0.5)
    add("ground_90_cheap_ship", 0, flight_cost_usd=10000000, spacecraft_ex_compute_usd=100000, ground_availability=0.90)
    add(
        "joint_upside",
        0.05,
        ground_availability=0.9,
        spacecraft_ex_compute_usd=100000,
        flight_cost_usd=10000000,
        new_orbit_productivity_gain=0.10,
        new_ground_productivity_gain=0.10,
    )
    return rows
