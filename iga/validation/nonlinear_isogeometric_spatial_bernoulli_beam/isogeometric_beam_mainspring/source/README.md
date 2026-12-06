# Bauer mainspring benchmark

This example reproduces Section 5.4 and Figures 15–17 of Bauer et al., *Nonlinear isogeometric spatial Bernoulli beam*.

A straight cantilever is subjected to an end bending moment. The load parameter is

```text
k = M L / (2 pi E I)
```

so the beam forms a half-circle at `k = 0.5` and a closed circle at `k = 1.0`. The model uses the paper's degree `p = 6`, ten elements and eight output configurations.

The parameters are:

- `L = 1.0 m` (the paper reports normalized displacements, so the length is arbitrary);
- `E = 2.0e8 kN/m²` and `nu = 0.0`;
- rectangular section `h = 0.1 m`, `w = 0.01 m`;
- cross-section direction `A2 = [0, 0, 1]`.

For this planar deformation, the implementation uses `E*I_N`, with `I_N = 8.333333333e-9 m^4`; therefore the full-circle moment is `2*pi*E*I_N/L = 10.471975512 kNm`.

The analytical tip displacement is evaluated in `kratos_main_iga.py` from Equation (86) for every load step.

The IGA beam has no independent bending-rotation DOF. Therefore, `apply_end_moment_process.py` applies the moment through the force pair work-conjugate to the endpoint tangent angle and rotates it from the previous converged configuration at each small load step.

Run from this directory:

```bash
python kratos_main_iga.py
```

The complete numerical and analytical response is written to `load_displacement.csv`. Open `mainspring.vtkhdf` in ParaView 5.11 or newer and apply **Warp By Vector** using `DISPLACEMENT`.
