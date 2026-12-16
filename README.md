# Calculations for "The host as teacher"

Reproducible computations for the paper *The host as teacher: in vivo
training of artificial intelligence in the human brain* / *Öğretici olarak
konak: yapay zekânın insan beyninde yerinde eğitimi* (Zülal Tannur).

The paper's argument is arithmetic throughout: every claim rests on a chain
running from a measured synapse count to a required writing rate, a graft
volume, a metabolic power and an oxygen supply radius. This repository lets
a reader put their own values into that chain and see what changes.

## What is here

| File | What it does |
|---|---|
| `parameters.json` | Every governing value, in one place, with its source and whether it is measured, assumed, stoichiometric or derived |
| `src/core.py` | One function per numbered expression. Nothing hard-coded |
| `src/reproduce.py` | Recomputes each of the paper's printed values and checks it at the precision the paper prints |
| `src/sensitivity.py` | The refutation bands of Section 12 and the margin of Section 10, with the governing values varied jointly |
| `search/` | The twelve query blocks behind the literature map, and the screening counts |

## Running it

Python 3.8 or later. No dependencies beyond the standard library.

```
python3 src/reproduce.py
python3 src/sensitivity.py
```

`reproduce.py` exits non-zero if any quantity disagrees with the paper.

## Which expression goes with which script

| Expression | Quantity | Section |
|---|---|---|
| (1) | synapse density `s = N / V` | 6 |
| (2) | unit capacity `c = s × b` | 6 |
| (3) | graft volume `Vg = M / c` | 6 |
| (4) | required writing rate `R = M / T` | 6 |
| (5) | rate shortfall `R / L` | 6 |
| (6) | annual ceiling `A = L × T` | 6 |
| (8) | required efficiency `Ereq = R / Dint` | 7 |
| (9) | power density `p = f × P / V` | 9 |
| (10) | graft power `Pg = p × Vg` | 9 |
| (11) | external ceiling `Pmax = 1 °C / k` | 9 |
| (12) | supply radius `Rd = √(6 × Do × Co / q)` | 10 |
| (12a) | supplied rim `R²(3u² − 2u³) = Rd²` | 10, 12 |
| (12b) | one-dimensional limit `Rd / √3` | 10, 12 |

## Two points a reader should know

**The tissue density is not stated in the paper.** Section 12 takes the
measured consumption rate of immature tissue as 38.3 ± 17.7 micromoles per
100 grams per minute and converts it to a volumetric rate. That conversion
needs a tissue density, and the paper does not print one. The value in
`parameters.json` is 1040 kg/m³, which is the density for which the paper's
own reported figures follow — it returns the limiting rim of 177
micrometres and the rim of 183 micrometres at a graft radius of two
millimetres. It is recorded as `status: implied` rather than as a measured
or assumed value, so that a reader can substitute their own.

**Two readings of one radius.** The paper gives the radius of the transfer
route's sphere as 4.75 millimetres, which follows from the volume as the
paper states it, 450 cubic millimetres. From the unrounded volume of
expression (3), 446.16 cubic millimetres, the same radius is 4.74
millimetres. The margin of Section 10 is 47-fold on either reading, so
nothing downstream turns on the choice. `reproduce.py` reports both.

## Bands this reproduces

At a graft radius of two millimetres, the supplied rim:

| Varied | Rim |
|---|---|
| central values | 183 µm |
| diffusion coefficient alone | 157–205 µm |
| measured rate alone, one SD | 150–252 µm |
| three parameters jointly | 112–319 µm |
| four parameters, solubility too | 100–352 µm |

A measured rim inside the joint band but away from the central value
refutes the assumed parameters; one outside it refutes the derivation of
Section 10.

## Citing

Please cite the paper. If you use this code on its own, cite this
repository by its archived DOI.

## Licence

Code: MIT (see `LICENSE`). The paper's text and figures are not covered by
that licence.
