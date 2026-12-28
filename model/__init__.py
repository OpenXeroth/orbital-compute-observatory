"""Reproducible physical bounds and equal-service cost comparisons."""

from math import ceil, isfinite

SIGMA = 5.670374419e-8
K = 273.15


def positive(**values):
    for name, x in values.items():
        if type(x) not in (int, float) or not isfinite(x) or x <= 0:
            raise ValueError(f"{name} must be positive and finite")


def coefficient(area, env, faces):
    eps, sink = env["emissivity"], env["sink_k"]
    positive(area=area, emissivity=eps)
    if eps > 1 or not isfinite(sink) or sink < 0 or faces not in (1, 2):
        raise ValueError("Invalid emissivity, background or area convention")
    return faces * area * eps * SIGMA / 1000


def required_c(kw, area, env, faces=2):
    positive(kw=kw)
    return (kw / coefficient(area, env, faces) + env["sink_k"] ** 4) ** 0.25 - K


def capacity_kw(cold, hot, area, env):
    """Exact area mean of T^4 for a linear wall gradient, including uniform walls."""
    a, b = cold + K, hot + K
    positive(cold_k=a, hot_k=b)
    if b < a:
        raise ValueError("Reversed gradient")
    mean_fourth = sum(a**i * b ** (4 - i) for i in range(5)) / 5
    return coefficient(area, env, 2) * (mean_fourth - env["sink_k"] ** 4)


def design_result(d, cfg):
    p, peak, area, solar = (d[k] for k in ("average_kw", "peak_kw", "area_m2", "solar_kw"))
    positive(average=p, peak=peak, solar=solar, area=area)
    if peak < p:
        raise ValueError("Peak below average")
    envs, t, f = (cfg[k] for k in ("environments", "thermal", "fleet"))
    env = envs["illustration"]
    positive(target=f["target_kw"], seconds=t["burst_seconds"])
    n = ceil(f["target_kw"] / p)
    panels = []
    for density in f["panel_kg_m2"]:
        positive(density=density)
        panels.append(dict(kg_m2=density, unit_kg=density * area, fleet_t=density * area * n / 1000))
    gradients = []
    for drop in t["wall_drop_k"]:
        if drop < 0:
            raise ValueError("Wall drop must be nonnegative")
        power = capacity_kw(t["coolant_cold_c"] - drop, t["coolant_hot_c"] - drop, area, env)
        gradients.append(dict(drop_k=drop, capacity_kw=power))
    return dict(
        units=n,
        total_panel_m2=n * area,
        kw_per_panel_m2=p / area,
        panels=panels,
        average_wall_c={name: required_c(p, area, e) for name, e in envs.items()},
        continuous_peak_wall_c=required_c(peak, area, env),
        total_emitting_area_convention_c=required_c(p, area, env, 1),
        wall_cases=[dict(wall_c=w, spare_kw=capacity_kw(w, w, area, env) - p) for w in t["wall_c"]],
        gradients=gradients,
        gross_electrical_margin_kw=solar - p,
        burst_excess_heat_mj=(peak - p) * t["burst_seconds"] / 1000,
        burst_min_electric_deficit_mj=max(0, peak - solar) * t["burst_seconds"] / 1000,
    )


def replacements(p, f):
    flights, payload = f["launches_year"], f["payload_ceiling_kg"]
    positive(launches_year=flights, payload=payload, power=p, target=f["target_kw"])
    result = []
    for case in f["cases"]:
        years, up = case["years"], case["availability"]
        positive(years=years, availability=up)
        if up > 1:
            raise ValueError("Availability exceeds one")
        units = ceil(f["target_kw"] / (p * flights * years * up))
        result.append(dict(**case, units_per_flight=units, kg_per_unit_ceiling=payload / units))
    return result


def costs(p, c):
    positive(power=p, **{k: v for k, v in c.items() if k not in ("refs", "work_ratios")})
    if c["pue"] < 1 or c["years"] > c["shell_years"]:
        raise ValueError("Invalid PUE or allocation period")
    mass, common = c["launch_mass_kg"], c["common_compute_usd"]
    launch = mass * c["launch_usd_kg"]
    energy = p * c["pue"] * 8760 * c["years"] * c["usd_kwh"]
    shell = p / 1000 * c["shell_usd_mw"] * c["years"] / c["shell_years"]
    out = dict(electricity_usd=energy, shell_allocation_usd=shell, launch_usd=launch)
    for name, budget in (("powered", energy), ("new_build", energy + shell)):
        rows = []
        for q in c["work_ratios"]:
            positive(work_ratio=q)
            rows.append(dict(work_ratio=q, net_premium_ceiling_usd=q * (common + budget) - common - launch))
        out[name] = dict(
            equal_work_launch_ceiling_usd_kg=budget / mass,
            equal_work_premium_usd=budget - launch,
            work_ratio_needed_zero_premium=(common + launch) / (common + budget),
            scenarios=rows,
        )
    return out


def standalone(cfg):
    designs = {name: design_result(d, cfg) for name, d in cfg["designs"].items()}
    small, big = designs["june"], designs["larger"]
    p = cfg["designs"]["larger"]["average_kw"]
    return dict(
        as_of=cfg["as_of"],
        designs=designs,
        units_saved=small["units"] - big["units"],
        area_saved_m2=small["total_panel_m2"] - big["total_panel_m2"],
        replacements=replacements(p, cfg["fleet"]),
        costs=costs(p, cfg["comparison"]),
    )


def evaluate(cfg):
    from .mission import integrated
    from .scenarios import sweep

    # Keep the v1.0 API for its archived configuration only.
    old = standalone(cfg)
    if "mission" not in cfg:
        if "version" in cfg:
            raise ValueError("Missing mission section")
        return old
    return dict(
        version=cfg["version"],
        as_of=cfg["as_of"],
        mission=integrated(cfg),
        scenarios=sweep(cfg),
        independent_bounds=old,
    )
