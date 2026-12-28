"""Published v1.2 experiments. The v1.1 reference stream remains separate."""

from .mission import cohorts, physical, value


def compare(cfg, *, power=None, life=None, **changes):
    """Keep the supplied orbit uptime on both sides unless explicitly varied."""
    c = cfg["comparison"].copy()
    m = cfg["mission"].copy()
    m["ground_availability"] = m["availability"]
    if life is not None:
        c["years"] = m["service_years"] = life
    if power is not None:
        c["usd_kwh"] = power
    if set(changes) - m.keys():
        raise ValueError("Unknown mission setting")
    m.update(changes)
    case = dict(cfg, comparison=c, mission=m)
    if physical(case)["blocking"]:
        raise ValueError("Cannot price a blocked comparison")
    stream = cohorts(case)
    v = value(case, stream)
    keys = ("flight_cost_usd", "spacecraft_ex_compute_usd", "service_years", "availability",
            "ground_availability", "effective_area", "ground_delay_years", "annual_price_decline",
            "utilisation", "billed_tokens_per_accepted", "ground_vintage_cost_decline")
    return dict(
        **{k: m[k] for k in keys}, usd_kwh=c["usd_kwh"],
        peak_it_mw=max(r["mw"] for r in stream), orbital_investment_usd=v["total_invested"],
        orbit_npv_usd=v["project_npv"], earth_npv_usd=v["ground_npv"],
        orbit_minus_earth_usd=v["advantage_over_build"], orbit_minus_best_alternative_usd=v["incremental_vs_best"],
    )


def crossing(fn, lo, hi):
    """Monotone sign-changing intervals only. Never extrapolate."""
    a, b = fn(lo), fn(hi)
    if a == 0:
        return lo
    if b == 0:
        return hi
    if (a < 0) == (b < 0):
        return None
    for _ in range(42):
        mid = (lo + hi) / 2
        if (fn(mid) < 0) == (a < 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def experiments(cfg):
    m = cfg["mission"]
    c = cfg["comparison"]
    kwh = (m["units_per_flight"] * cfg["designs"]["larger"]["average_kw"]
           * c["pue"] * 8760 * m["service_years"])
    rows, thresholds = [], []

    def gap(**kw):
        return compare(cfg, **kw)["orbit_minus_earth_usd"]

    for name, flight, craft in [("reference", 20e6, 500000), ("lower_fare", 10e6, 500000),
                                ("lower_both", 10e6, 100000)]:
        base = dict(flight_cost_usd=flight, spacecraft_ex_compute_usd=craft)

        def add(scenario, **settings):
            rows.append(dict(package=name, scenario=scenario, **compare(cfg, **base, **settings)))

        add("same_start")
        for years in range(1, 11):
            add(f"delay_{years}", ground_delay_years=years)
        for life in [3, 5, 6]:
            add(f"life_{life}", life=life)
        for pct in [92, 94, 95, 98, 100]:
            add(f"earth_uptime_{pct}", ground_availability=pct / 100)
        for pct in [85, 90, 95]:
            add(f"area_{pct}", effective_area=pct / 100)
        for cents in [4, 8, 10, 15, 20]:
            add(f"power_{cents}", power=cents / 100)
        for pct in [2, 5, 10]:
            add(f"price_fall_{pct}", annual_price_decline=pct / 100)
        add("half_sold", utilisation=0.5)
        add("half_billed_length", billed_tokens_per_accepted=250)
        add("ground_cost_fall_10", ground_vintage_cost_decline=0.10)
        add("delay_5_price_fall_5", ground_delay_years=5, annual_price_decline=0.05)
        thresholds.append(dict(
            package=name, **base, full_load_ground_kwh=kwh,
            electricity_only_usd_kwh=flight / kwh,
            full_project_usd_kwh=crossing(lambda x: gap(power=x, **base), 0, 1),
            parity_ground_availability=crossing(lambda x: gap(ground_availability=x, **base), 0.5, 1),
        ))

    frontier = []
    # Each flight has the same number of spacecraft. Only their combined
    # purchase cost enters cash flows, so the boundary is exactly linear.
    budget = crossing(lambda x: gap(flight_cost_usd=x, spacecraft_ex_compute_usd=0), 0, 100e6)
    for i in range(41):
        flight = i * 500000
        ceiling = None if budget is None else (budget - flight) / m["units_per_flight"]
        frontier.append(dict(flight_cost_usd=flight, combined_budget_usd=budget,
                             max_spacecraft_ex_compute_usd=ceiling if ceiling is not None and ceiling >= 0 else None,
                             advantage_at_free_spacecraft_usd=gap(flight_cost_usd=flight, spacecraft_ex_compute_usd=0)))
    return dict(comparisons=rows, thresholds=thresholds, frontier=frontier)
