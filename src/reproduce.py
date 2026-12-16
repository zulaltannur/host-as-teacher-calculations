"""Reproduce every numbered expression of the paper and check it.

Each row states the paper's printed value, recomputes it from
parameters.json, and rounds the computed value to the same number of
significant figures the paper prints. A row passes when the two agree at
that precision.

Run:  python3 src/reproduce.py
"""
import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402

ROWS = []


def sigfig(x, n):
    if x == 0:
        return 0.0
    return round(x, -int(math.floor(math.log10(abs(x)))) + (n - 1))


def check(section, expr, label, printed, computed, sf, unit=""):
    ok = sigfig(computed, sf) == printed
    ROWS.append((section, expr, label, printed, computed, unit, ok))
    return computed


def main():
    p = core.load_parameters()
    v = lambda k: core.value(p, k)

    # ---- Section 6: capacity, volume and rate -------------------------
    s = check("6", "(1)", "synapse density s",
              5.47e8, core.synapse_density(v("synapse_count_neocortex"),
                                           v("neocortical_grey_volume")),
              3, "mm^-3")
    c = check("6", "(2)", "unit capacity c",
              2.24e9, core.unit_capacity(s, v("bits_per_synapse")), 3, "bit/mm^3")
    Vg = check("6", "(3)", "graft volume Vg",
               450.0, core.graft_volume(v("model_size"), c), 2, "mm^3")
    R = check("6", "(4)", "required rate R",
              3.2e4, core.required_rate(v("model_size"), v("writing_window")),
              2, "bit/s")
    check("6", "(5)", "rate shortfall R/L",
          1.6e4, core.rate_shortfall(R, v("durable_writing_rate")), 2, "fold")
    check("6", "(6)", "annual ceiling A",
          6.3e7, core.annual_ceiling(v("durable_writing_rate"),
                                     v("writing_window")), 2, "bit")

    # ---- Section 7: efficiency ---------------------------------------
    check("7", "(8)", "required efficiency Ereq",
          1.1e-4, core.required_efficiency(R, 3.0e8), 2, "")

    # ---- Section 9: power --------------------------------------------
    pw = check("9", "(9)", "power density p",
               29.0, core.power_density(v("neocortical_power_share"),
                                        v("resting_brain_power"),
                                        v("neocortical_grey_volume")),
               2, "uW/mm^3")
    check("9", "(10)", "graft power Pg",
          13.0, core.graft_power(pw, Vg), 2, "mW")
    check("9", "(11)", "external ceiling Pmax",
          34.0, core.max_external_power(v("thermal_slope")), 2, "mW")

    # ---- Section 10: oxygen supply -----------------------------------
    Co = core.surface_concentration(v("oxygen_solubility"),
                                    v("surface_oxygen_tension"))
    check("10", "table", "surface concentration Co",
          5.2e-2, Co, 2, "mol/m^3")
    q_ox = core.consumption_from_power(core.power_density_SI(pw),
                                       v("energy_per_mole_oxygen"))
    check("10", "table", "consumption q (fully oxidative)",
          6.1e-2, q_ox, 2, "mol m^-3 s^-1")
    Rd_ox = core.supply_radius(v("oxygen_diffusion_coefficient"), Co, q_ox) * 1e6
    check("10", "(12)", "supply radius Rd (fully oxidative)",
          100.0, Rd_ox, 2, "um")
    check("10", "(12b)", "one-dimensional limit Rd/sqrt(3)",
          58.0, core.limiting_rim(Rd_ox), 2, "um")
    # The paper prints 4.75 mm. That follows from the volume as the paper
    # states it, 450 mm^3. From the unrounded volume of expression (3),
    # 446.16 mm^3, the radius is 4.74 mm. The margin below is 47-fold on
    # either reading, so nothing downstream turns on the choice; both are
    # reported here so the difference is visible rather than buried.
    r450 = check("10", "geometry", "radius of a 450 mm^3 sphere",
                 4.75, core.sphere_radius(450.0), 3, "mm")
    check("10", "geometry", "same radius from the unrounded Vg",
          4.74, core.sphere_radius(Vg), 3, "mm")
    check("10", "Fig 10", "margin, sphere radius over Rd",
          47.0, r450 * 1000.0 / Rd_ox, 2, "fold")
    check("10", "Fig 10", "same margin from the unrounded Vg",
          47.0, core.sphere_radius(Vg) * 1000.0 / Rd_ox, 2, "fold")

    # ---- Section 12: the rim at the measured immature rate ------------
    rate = p["measured_immature_consumption"]
    q_imm = core.consumption_from_cmro2(rate["value"], v("tissue_density"))
    Rd_imm = core.supply_radius(v("oxygen_diffusion_coefficient"), Co, q_imm) * 1e6
    check("12", "(12)", "supply radius Rd (measured central rate)",
          307.0, Rd_imm, 3, "um")
    check("12", "(12b)", "limiting rim at the central rate",
          177.0, core.limiting_rim(Rd_imm), 3, "um")
    check("12", "(12a)", "rim at R = 2 mm",
          183.0, core.rim_thickness(2000.0, Rd_imm), 3, "um")
    check("12", "(12a)", "rim at R = 1 mm",
          189.0, core.rim_thickness(1000.0, Rd_imm), 3, "um")
    check("12", "(12a)", "rim at R = 0.5 mm",
          208.0, core.rim_thickness(500.0, Rd_imm), 3, "um")

    # ---- report -------------------------------------------------------
    width = max(len(r[2]) for r in ROWS)
    print(f"{'S':>3}  {'expr':<7} {'quantity':<{width}}  "
          f"{'paper':>12}  {'computed':>14}  unit")
    print("-" * (width + 50))
    failed = 0
    for sec, expr, label, printed, computed, unit, ok in ROWS:
        mark = "ok " if ok else "FAIL"
        if not ok:
            failed += 1
        print(f"{sec:>3}  {expr:<7} {label:<{width}}  "
              f"{printed:>12.4g}  {computed:>14.6g}  {unit}  {mark}")
    print("-" * (width + 50))
    print(f"{len(ROWS)} quantities checked, {failed} disagreeing with the paper.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
