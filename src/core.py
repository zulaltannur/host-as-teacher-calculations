"""Core derivations for 'The host as teacher'.

Every function here implements one numbered expression of the paper, or a
quantity the paper derives from them. Nothing is hard-coded: all parameters
come from parameters.json through params.load().
"""
import json
import math
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)


def load_parameters(path=None):
    with open(path or os.path.join(_ROOT, "parameters.json")) as fh:
        return json.load(fh)


def value(params, key):
    return params[key]["value"]


# ---------------------------------------------------------------- capacity

def synapse_density(N, V_cm3):
    """Expression (1): s = N / V, in synapses per cubic millimetre."""
    return N / (V_cm3 * 1000.0)


def unit_capacity(s, b):
    """Expression (2): c = s * b, in bits per cubic millimetre."""
    return s * b


def graft_volume(M, c):
    """Expression (3): Vg = M / c, in cubic millimetres."""
    return M / c


def sphere_radius(volume_mm3):
    """Radius in millimetres of a ball of the given volume."""
    return (3.0 * volume_mm3 / (4.0 * math.pi)) ** (1.0 / 3.0)


# -------------------------------------------------------------------- rate

def required_rate(M, T):
    """Expression (4): R = M / T, in bits per second."""
    return M / T


def rate_shortfall(R, L):
    """Expression (5): R / L, dimensionless."""
    return R / L


def annual_ceiling(L, T):
    """Expression (6): A = L * T, in bits."""
    return L * T


def required_efficiency(R, D_interface):
    """Expression (8): Ereq = R / Dint, dimensionless."""
    return R / D_interface


# ------------------------------------------------------------------ power

def power_density(f, P_W, V_cm3):
    """Expression (9): p = f * P / V, in microwatts per cubic millimetre."""
    return f * P_W * 1e6 / (V_cm3 * 1000.0)


def graft_power(p_uW_mm3, Vg_mm3):
    """Expression (10): Pg = p * Vg, in milliwatts."""
    return p_uW_mm3 * Vg_mm3 / 1000.0


def max_external_power(k_degC_per_mW, rise_degC=1.0):
    """Expression (11): Pmax = rise / k, in milliwatts."""
    return rise_degC / k_degC_per_mW


# ------------------------------------------------------------ oxygen supply

def power_density_SI(p_uW_mm3):
    """Microwatts per cubic millimetre to watts per cubic metre."""
    return p_uW_mm3 * 1e-6 / 1e-9


def consumption_from_power(p_W_m3, energy_per_mole):
    """q from a volumetric power density, in mol per cubic metre per second."""
    return p_W_m3 / energy_per_mole


def consumption_from_cmro2(cmro2_umol_100g_min, density_kg_m3):
    """q from a measured CMRO2, in mol per cubic metre per second.

    The paper reports the measured rate in micromoles per 100 grams per
    minute and does not state the tissue density used to make it
    volumetric; see parameters.json, tissue_density.
    """
    per_kg_per_s = cmro2_umol_100g_min * 1e-6 / (0.1 * 60.0)
    return per_kg_per_s * density_kg_m3


def surface_concentration(alpha, pO2):
    """Co = alpha * pO2, in moles per cubic metre."""
    return alpha * pO2


def supply_radius(Do, Co, q):
    """Expression (12): Rd = sqrt(6 * Do * Co / q), in metres."""
    return math.sqrt(6.0 * Do * Co / q)


def limiting_rim(Rd):
    """Expression (12b): the rim a sphere approaches from above, Rd / sqrt(3)."""
    return Rd / math.sqrt(3.0)


def rim_thickness(R, Rd):
    """Expression (12a): solve R^2 (3u^2 - 2u^3) = Rd^2 for u, return t = uR.

    R and Rd in the same length unit. The left side rises monotonically on
    u in [0, 1], so a bisection is exact to machine precision. When Rd >= R
    the sphere is supplied throughout and the rim equals the radius.
    """
    if Rd >= R:
        return R
    target = (Rd / R) ** 2
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if 3.0 * mid ** 2 - 2.0 * mid ** 3 < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi) * R
