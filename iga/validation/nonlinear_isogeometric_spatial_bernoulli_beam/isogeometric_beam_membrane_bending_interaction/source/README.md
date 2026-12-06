# Bauer membrane–bending interaction benchmark

This example reproduces Section 5.1 and Figure 7 of Bauer et al., *Nonlinear isogeometric spatial Bernoulli beam*.

It is a quarter-circle cantilever with:

- radius `R = 1.0 m`;
- tip load `F_y = -1.0 kN`;
- `E = 1.999e8 kN/m²` and `nu = 0.25`;
- rectangular section `h = 0.1 m`, `w = 0.01 m`;
- cross-section direction `A2 = [0, 0, 1]`;
- linear analysis, as used for the paper's analytical comparison.

The quadratic rational input curve represents the quadrant exactly. The refinement modeler elevates its degree by two and inserts 15 knots without changing its geometry.

The paper gives the tip-displacement references:

```text
ux = -0.300147573786893 m
uy = -0.471470706400852 m
```

Run from this directory:

```bash
python kratos_main_iga.py
```

The script prints the numerical values and relative errors. Open `beam.vtkhdf` in ParaView 5.11 or newer and apply **Warp By Vector** using `DISPLACEMENT`.
