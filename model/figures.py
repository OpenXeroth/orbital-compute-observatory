"""Self-contained SVG figures for the published v1.2 experiments."""
from html import escape

INK, TEAL, RUST, GREY = "#102e45", "#006c66", "#ad4123", "#455e70"
PALE, PEACH, RULE = "#def3ee", "#fff0e4", "#bacbd0"


def figures(result):
    rows = {(r["package"], r["scenario"]): r for r in result["comparisons"]}
    out = {}
    svg = []

    def txt(x, y, s, size=26, color=INK, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(s)}</text>')

    def line(x, y, u, v, color=RULE, w=2, dash="none"):
        svg.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}"/>')

    def box(x, y, w, h, fill, r=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{r}"/>')

    def dot(x, y, color, r=10):
        svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="white" stroke-width="3"/>')

    def begin(n, title, detail):
        svg.clear()
        svg.append('<svg xmlns="http://www.w3.org/2000/svg" width="2400" height="1480" viewBox="0 0 1200 740" font-family="Lato, Arial, sans-serif">')
        svg.append(f'<title>{escape(title)}</title><desc>{escape(detail)}</desc>')
        box(0, 0, 1200, 740, "#f8faf9")
        txt(44, 47, f"ORBITAL COMPUTE OBSERVATORY    /    01     +     FIG. {n}", 20, TEAL, 700)
        txt(1156, 47, "XEROTH     /     v1.2", 20, GREY, 700, "end")
        txt(44, 105, title, 45, INK, 700)
        txt(44, 150, detail, 26, GREY)

    def finish(name, note):
        line(44, 667, 1156, 667)
        txt(44, 710, note, 23, GREY)
        out[name + ".svg"] = "\n".join(svg + ["</svg>"]) + "\n"

    begin(1, "What gets replaced after four years?", "Both sites replace the computers. The difference is what happens to the rest of the equipment.")
    box(44, 188, 540, 451, PALE, 18)
    box(616, 188, 540, 451, PEACH, 18)
    for x, label, color in [(314, "ON EARTH", TEAL), (886, "IN ORBIT", RUST)]:
        txt(x, 239, label, 26, color, 700, "middle")
    # Electrical supply, cooling fans and three server racks.
    for x in (95, 173):
        for sign in (1, -1):
            line(x, 316, x + sign * 24, 444, TEAL, 5)
        for i in range(3):
            y = 330 + i * 24
            line(x - 22-i*4, y, x + 22+i*4, y, TEAL, 5)
    for y in (330, 354, 378):
        svg.append(f'<path d="M 73 {y} Q 126 {y+30} 151 {y} Q 210 {y+30} 244 {y}" stroke="{TEAL}" stroke-width="3" fill="none"/>')
    box(232, 334, 302, 112, TEAL, 4)
    box(222, 325, 322, 12, INK)
    for x in (261, 321, 381):
        box(x, 282, 49, 43, TEAL, 4)
        for y in (294, 305, 316):
            line(x+7, y, x+42, y, PALE, 3)
    for x in (249, 321, 393, 465):
        box(x, 350, 55, 82, INK)
        for y in range(361, 430, 14):
            line(x+8, y, x+36, y, PALE, 3)
            dot(x+44, y, PALE, 1)
    line(65, 446, 563, 446, TEAL, 4)
    # Stylised solar wings, central payload and twin radiator panels.
    svg.append('<g transform="rotate(-10 886 371)">')
    line(680, 371, 1092, 371, INK, 12)
    for x in (662, 960):
        box(x, 321, 150, 100, INK, 3)
        for j in range(1, 6):
            line(x+25*j, 321, x+25*j, 421, "#84afc3")
        for j in range(1, 4):
            line(x, 321+j*25, x+150, 321+j*25, "#84afc3")
    for y in (272, 417):
        box(822, y, 128, 53, RUST, 3)
        for x in range(831, 950, 12):
            line(x, y+6, x, y+47, PEACH, 3)
    box(837, 325, 98, 92, INK, 8)
    for y in (342, 360, 378, 396):
        line(855, y, 917, y, PEACH, 5)
    svg.append('</g>')
    for x, color, label, a, b in [(314, TEAL, "Reuse the site", "Keep the building, grid connection", "and much of the cooling system."),
                                   (886, RUST, "Launch a replacement", "Retire the solar panels and radiators", "with the satellite that carries them.")]:
        txt(x, 519, label, 34, color, 700, "middle")
        txt(x, 567, a, 27, INK, 400, "middle")
        txt(x, 604, b, 27, INK, 400, "middle")
    finish("01-infrastructure", "Scenario assumptions     /     Four years per computer and spacecraft. Ground buildings serve for 20 years.")

    begin(2, "How cheap must a satellite be?", "The line shows where both investments have the same value. Each flight carries 31 satellites.")
    txt(116, 209, "Cost per satellite excluding computers (US$ thousands)", 25, INK, 700)
    x = lambda flight: 116 + 50 * flight
    y = lambda cost: 575 - 0.57 * cost
    budget = result["frontier"][0]["combined_budget_usd"]
    cap = result["frontier"][20]["max_spacecraft_ex_compute_usd"]
    x1, y1 = x(budget/1e6), y(budget/31000)
    box(116, y(600), 1000, 342, PEACH)
    svg.append(f'<polygon points="116,575 {x1},575 116,{y1}" fill="{PALE}"/>')
    for n in range(0, 601, 100):
        line(116, y(n), 1116, y(n))
        txt(96, y(n)+8, str(n), 23, GREY, 400, "end")
    for n in range(0, 21, 5):
        txt(x(n), 609, str(n), 24, GREY, 400, "middle")
    line(116, y1, x1, 575, INK, 5)
    line(x(10), 575, x(10), y(cap/1000), INK, 2, "6 5")
    dot(x(10), y(cap/1000), INK)
    txt(657, 429, f"${cap/1000:.0f},000 at $10m per flight", 25, INK, 700)
    txt(719, 321, "Earth leads", 35, RUST, 700)
    txt(180, 492, "Orbit leads", 35, TEAL, 700)
    txt(616, 648, "Cost per flight (US$ millions)", 26, INK, 700, "middle")
    finish("02-costs", "Same start date    /    90% uptime at both sites    /    Four years of service    /    Electricity at 6 US cents per kWh")

    begin(3, "How much is an earlier start worth?", "Each dot shows the value of orbit minus Earth, in billions of US dollars at the 2035 start.")
    x = lambda years: 112 + 126 * years
    y = lambda gap: 317 - 52 * gap
    box(112, y(2), 756, 104, PALE)
    box(112, y(0), 756, 260, PEACH)
    for n in range(-5, 3):
        line(112, y(n), 868, y(n), INK if n == 0 else RULE, 3 if n == 0 else 1)
        txt(91, y(n)+8, str(n).replace("-", "−"), 24, GREY, 400, "end")
    for n in range(7):
        txt(x(n), 615, str(n), 24, GREY, 400, "middle")
    txt(490, 650, "Years the terrestrial project starts later", 25, INK, 700, "middle")
    for name, color, label in [("lower_fare", TEAL, "$10m flight"), ("reference", RUST, "$20m flight")]:
        for n in range(7):
            r = rows[name, f"delay_{n}" if n else "same_start"]
            gap = r["orbit_minus_earth_usd"] / 1e9
            if n:
                line(x(n-1), last, x(n), y(gap), color, 4)
            last = y(gap)
            dot(x(n), last, color, 9)
            if n == 5:
                txt(x(n), last-22, f"{gap:+.2f}".replace("-", "−"), 25, color, 700, "middle")
        txt(895, last+8, label, 28, color, 700)
    txt(895, 307, "Orbit leads above 0", 23, INK)
    txt(895, 348, "Earth leads below 0", 23, INK)
    finish("03-timing", "$500,000 per satellite before computers. All ground costs and sales shift together. Prices stay flat in real terms.")
    return out
