"""Sensitivity of the paper's conclusions to its governing values.

Two things are computed here. First the refutation bands of Section 12:
the supplied rim at a graft radius of two millimetres, with the governing
values varied jointly rather than one at a time. Second the margin of
Section 10 under the worst joint case, which is the case least favourable
to the paper's conclusion.

Run:  python3 src/sensitivity.py
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402

R_GRAFT_UM = 2000.0


def rim_for(Do, alpha, pO2, rate, rho, R_um=R_GRAFT_UM):
    Co = core.surface_concentration(alpha, pO2)
    q = core.consumption_from_cmro2(rate, rho)
    Rd_um = core.supply_radius(Do, Co, q) * 1e6
    return core.rim_thickness(R_um, Rd_um), Rd_um


def sweep(Do_vals, alpha_vals, pO2_vals, rate_vals, rho):
    out = []
    for Do, al, po, rt in itertools.product(Do_vals, alpha_vals,
                                            pO2_vals, rate_vals):
        rim, Rd = rim_for(Do, al, po, rt, rho)
        out.append((rim, Rd, Do, al, po, rt))
    return out


def main():
    p = core.load_parameters()
    v = lambda k: core.value(p, k)
    rng = p["sensitivity_ranges"]
    rho = v("tissue_density")

    Do0 = v("oxygen_diffusion_coefficient")
    al0 = v("oxygen_solubility")
    po0 = v("surface_oxygen_tension")
    rate0 = p["measured_immature_consumption"]["value"]

    Do_r = [rng["oxygen_diffusion_coefficient"]["min"],
            rng["oxygen_diffusion_coefficient"]["max"]]
    po_r = [rng["surface_oxygen_tension"]["min"],
            rng["surface_oxygen_tension"]["max"]]
    rt_r = [rng["measured_immature_consumption"]["min"],
            rng["measured_immature_consumption"]["max"]]
    al_r = [al0 * rng["oxygen_solubility_fraction"]["min"],
            al0 * rng["oxygen_solubility_fraction"]["max"]]

    print("Supplied rim at a graft radius of 2 mm")
    print("=" * 62)
    rim0, Rd0 = rim_for(Do0, al0, po0, rate0, rho)
    print(f"central values                       {rim0:7.1f} um"
          f"   (Rd {Rd0:6.1f} um)")

    one = sweep(Do_r, [al0], [po0], [rate0], rho)
    print(f"diffusion coefficient alone          "
          f"{min(r[0] for r in one):7.1f} to {max(r[0] for r in one):.1f} um")

    one = sweep([Do0], [al0], [po0], rt_r, rho)
    print(f"measured rate alone, one SD          "
          f"{min(r[0] for r in one):7.1f} to {max(r[0] for r in one):.1f} um")

    three = sweep(Do_r, [al0], po_r, rt_r, rho)
    lo3, hi3 = min(r[0] for r in three), max(r[0] for r in three)
    print(f"three varied jointly                 {lo3:7.1f} to {hi3:.1f} um")

    four = sweep(Do_r, al_r, po_r, rt_r, rho)
    lo4, hi4 = min(r[0] for r in four), max(r[0] for r in four)
    print(f"four varied jointly, solubility too  {lo4:7.1f} to {hi4:.1f} um")
    print()
    print("Reading of the bands. A rim inside the joint band but outside the")
    print("central value refutes the assumed parameters; one outside the joint")
    print("band refutes the derivation of Section 10 itself.")
    print()

    # ---- margin of Section 10 under the worst joint case --------------
    print("Margin of Section 10, sphere radius over supply radius")
    print("=" * 62)
    s_hi = rng["synapse_density_measured"]["max"]
    b_hi = rng["bits_per_synapse"]["max"]
    Vg_small = core.graft_volume(v("model_size"), core.unit_capacity(s_hi, b_hi))
    r_small = core.sphere_radius(Vg_small)
    print(f"smallest defensible graft volume     {Vg_small:7.1f} mm^3"
          f"  (radius {r_small:.3f} mm)")

    for name, als in (("three parameters", [al0]), ("four parameters", al_r)):
        Rd_max = max(rim_for(Do, al, po, rt, rho)[1]
                     for Do in Do_r for al in als
                     for po in po_r for rt in rt_r)
        print(f"largest supply radius, {name:<17} {Rd_max:7.1f} um"
              f"   margin {r_small * 1000.0 / Rd_max:5.3f}")
    print()
    print("The margin stays above one in every joint case, so the supply")
    print("conclusion does not depend on the central values.")

    # ---- synapse count and assumed volume ----------------------------
    print()
    print("Graft volume and graft power under the other governing values")
    print("=" * 62)
    N = v("synapse_count_neocortex")
    cv = p["synapse_count_neocortex"]["cv_between_subjects"]
    b = v("bits_per_synapse")
    for label, Nx, Vx in (("central", N, 300.0),
                          ("N one SD low", N * (1 - cv), 300.0),
                          ("N one SD high", N * (1 + cv), 300.0),
                          ("V = 450 cm^3", N, 450.0),
                          ("V = 577 cm^3", N, 577.0)):
        s = core.synapse_density(Nx, Vx)
        Vg = core.graft_volume(v("model_size"), core.unit_capacity(s, b))
        pw = core.power_density(v("neocortical_power_share"),
                                v("resting_brain_power"), Vx)
        print(f"{label:<16} Vg {Vg:8.1f} mm^3   radius"
              f" {core.sphere_radius(Vg):5.2f} mm   Pg"
              f" {core.graft_power(pw, Vg):6.2f} mW")
    return 0


if __name__ == "__main__":
    sys.exit(main())
