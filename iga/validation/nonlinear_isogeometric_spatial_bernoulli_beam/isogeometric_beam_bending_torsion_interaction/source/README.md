# Bauer bending–torsion interaction benchmark

This example reproduces Section 5.2 and Figure 10 of Bauer et al., *Nonlinear isogeometric spatial Bernoulli beam*.

It uses the same quarter-circle cantilever as the membrane–bending example, with:

- radius `R = 1.0 m`;
- out-of-plane tip load `F_z = 1.0 kN`;
- `E = 1.999e8 kN/m²` and `nu = 0.25`;
- rectangular section `h = 0.1 m`, `w = 0.01 m`;
- cross-section direction `A2 = [0, 0, 1]`;
- linear analysis, as used for the paper's analytical comparison.

The out-of-plane loading activates bending and torsion simultaneously. The quadratic rational curve represents the quadrant exactly. The refinement modeler elevates its degree by two and inserts 15 knots without changing the geometry.

Evaluating Equations (81) and (82) with the published section constants gives:

```text
uz  = 0.138354500052540 m
psi = 0.075801200345745 rad
```

The decimal printed beside Equation (81) is `0.1385450005254 m`, but this does not equal the preceding analytical expression: the digits `35` and `54` are transposed. The value above follows the equation and is independently reproduced by the numerical solution.

The analytical clamp resultants are `M2 = -1.0 kNm` and `MT = 1.0 kNm`.

Run from this directory:

```bash
python kratos_main_iga.py
```

The script prints the tip values and relative errors. Open `beam.vtkhdf` in ParaView 5.11 or newer and apply **Warp By Vector** using `DISPLACEMENT`. The `ROTATION` field contains the torsional degree of freedom in its x-component.
