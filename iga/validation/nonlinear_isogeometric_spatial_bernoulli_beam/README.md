# # Nonlinear Isogeometric Spatial Bernoulli Beam — Benchmark Examples

This collection contains six numerical benchmark examples for the nonlinear isogeometric spatial Bernoulli beam element implemented in the Kratos Multiphysics IgaApplication. The examples reproduce the benchmark configurations presented in Sections 5.1–5.6 of Bauer et al. (2016), covering linear membrane–bending and bending–torsion coupling as well as geometrically nonlinear planar and spatial beam deformation.

The examples were originally developed and evaluated on the `iga/3d_beam_implementation` branch and subsequently migrated to the official Kratos `master` branch. All six simulations ran successfully on the tested master revision and reproduced the previously obtained endpoint results to the available numerical precision.

## Contents

- [Requirements](#requirements)
- [Running the examples](#running-the-examples)
- [Numerical benchmarks](#numerical-benchmarks)
- [Visualisation in ParaView](#visualisation-in-paraview)
- [Compatibility with Kratos master](#compatibility-with-kratos-master)
- [Verification scope](#verification-scope)
- [Reference](#reference)

## Requirements

The examples use the following Kratos applications:

- `KratosMultiphysics.IgaApplication`
- `KratosMultiphysics.StructuralMechanicsApplication`
- `KratosMultiphysics.ConstitutiveLawsApplication`

The verified installation used Kratos **10.4.2**, branch `master`, commit `8bf80e7600d`, compiled in Release mode on Linux with GCC 11.4 and Python 3.10. Other revisions have not been tested in this verification. Any additional applications required by a particular local solver configuration must also be available.

ParaView 5.11 or newer is recommended for VTKHDF visualisation (5.12.1 was used during benchmark development). For installation instructions, see the [Kratos repository](https://github.com/KratosMultiphysics/Kratos).

## Running the examples

Ensure that Python can import the intended Kratos installation. For a custom installation, for example:

```bash
export PYTHONPATH="$HOME/kratos_install:$PYTHONPATH"
```

If your Kratos installation was built with Intel MKL, initialise the corresponding environment as required by your build. This is not necessary for every Kratos installation.

Navigate to the directory of the desired benchmark and execute its analysis script:

```bash
cd isogeometric_beam_45_degree_bending
python3 kratos_main_iga.py
```

Run each example from its own directory so that relative input and output paths resolve correctly.

### Input files

| File | Purpose |
| --- | --- |
| `kratos_main_iga.py` | Analysis entry point, benchmark-specific boundary conditions, loading and result evaluation. |
| `ProjectParameters.json` | Modelers, solver settings, analysis processes and output configuration. |
| `geometry.cad.json` | Initial CAD/NURBS beam geometry. |
| `refinements.iga.json` | Geometry refinement settings, including knot insertion and degree elevation where applicable. |
| `physics.iga.json` | Element generation and definition of support, loading and other submodel parts. |
| `materials.json` | Constitutive law and cross-sectional/material properties. |

The table describes the common input structure; individual examples may contain additional files or use different filenames.

## Numerical benchmarks

### 5.1 — Membrane–bending interaction

A curved beam benchmark in the linear regime, used to assess the interaction between axial and bending deformation. The tip displacement components are compared with the analytical solution.

| Quantity | Kratos master | Analytical reference | Relative error |
| --- | ---: | ---: | ---: |
| Tip displacement $u_x$ | -0.300150067524 | -0.300147573787 | 0.000831% |
| Tip displacement $u_y$ | -0.471490320866 | -0.471470706401 | 0.004160% |

<!-- Replace the placeholder with the ParaView screenshot. -->
<!-- ![Membrane–bending interaction: undeformed and deformed beam](images/01_membrane_bending.png) -->

> **Figure placeholder:** ParaView visualisation of the undeformed and deformed membrane–bending beam.

### 5.2 — Bending–torsion interaction

A linear benchmark assessing coupled bending and torsion of a spatial Bernoulli beam. The out-of-plane tip displacement and twist are compared with Equations (81) and (82) of the reference paper.

| Quantity | Kratos master | Analytical reference | Relative error |
| --- | ---: | ---: | ---: |
| Tip displacement $u_z$ | 0.138354499929 | 0.138354500053 | 8.899 × 10⁻¹⁰ |
| Tip twist $\psi$ | 0.075801200403 | 0.075801200346 | 7.580 × 10⁻¹⁰ |

Errors in this table are dimensionless relative errors, not percentages.

<!-- ![Bending–torsion interaction](images/02_bending_torsion.png) -->

> **Figure placeholder:** ParaView visualisation of the spatial deformation and twist.

### 5.3 — Shallow arch

Directory: `isogeometric_beam_shallow_arch`

A clamped shallow arch subjected to a prescribed vertical displacement at its apex. Displacement control allows the equilibrium path to be traced through the limit points and descending load branch associated with snap-through behaviour. Multipoint constraints enforce the support tangent conditions and the interpolated apex displacement.

The tested discretisation contains 19 control points and 64 integration-point elements.

| Quantity | Kratos master |
| --- | ---: |
| Final apex displacement magnitude | 1.8 m |
| Final reaction force | 45.21725736 kN |
| Final Newton iterations | 5 |
| Final residual norm | 3.15548 × 10⁻¹¹ |
| Apex constraint error | -4.441 × 10⁻¹⁶ |
| Force balance error | 1.109 × 10⁻¹¹ |

<!-- ![Shallow arch at selected displacement increments](images/03_shallow_arch.png) -->

> **Figure placeholder:** Superimposed undeformed and deformed arch configurations at selected displacement increments.

<!-- ![Shallow arch equilibrium path](images/03_shallow_arch_equilibrium.png) -->

> **Optional plot placeholder:** Reaction force versus apex displacement.

### 5.4 — Mainspring

Directory: `isogeometric_beam_mainspring`

An initially straight beam subjected to an end moment, undergoing large rotations until it forms an approximately closed circular configuration. The normalized analytical solution is given by

$$
k = \frac{ML}{2\pi EI}, \qquad
\frac{u_x}{L}=\frac{\sin(2\pi k)}{2\pi k}-1, \qquad
\frac{u_y}{L}=\frac{1-\cos(2\pi k)}{2\pi k}.
$$

Here, $M$ is the applied moment, $L$ the beam length, $E$ Young's modulus and $I$ the relevant bending moment of inertia. At $k=0$, the displacement expressions are interpreted by their continuous limits.

| Quantity at $k=1$ | Kratos master | Analytical reference |
| --- | ---: | ---: |
| $u_x/L$ | -1.002408539865 | -1.0 |
| $u_y/L$ | 0.000018299464 | 0.0 |

The closure discrepancy is approximately 0.241% of the initial beam length. The current time-stepping configuration produces an additional increment at $k=1.0125$ because of floating-point accumulation; use the CSV row nearest $k=1$ for the closure comparison.

<!-- ![Mainspring deformation at selected moment increments](images/04_mainspring.png) -->

> **Figure placeholder:** Progressive bending of the straight beam into an approximately closed circle.

<!-- ![Mainspring analytical and numerical displacement curves](images/04_mainspring_equilibrium.png) -->

> **Optional plot placeholder:** Normalized tip displacement versus load parameter, with analytical reference curves.

### 5.5 — 45° bending beam

Directory: `isogeometric_beam_45_degree_bending`

An initially curved 45° cantilever beam subjected to an out-of-plane tip force. The benchmark assesses large spatial deformation and the coupling of bending and torsion. The maximum applied load is 600 kN, reached in 60 increments. The tested discretisation contains 19 control points and 64 integration-point elements.

| Tip displacement | Kratos master [m] | Reference [m] | Relative discrepancy |
| --- | ---: | ---: | ---: |
| $u_x$ | -23.56033108 | -23.5 | 0.257% |
| $u_y$ | -13.60422591 | -13.4 | 1.524% |
| $u_z$ | 53.47131203 | 53.4 | 0.134% |

The reference components are expressed in the coordinate convention used by this example (the two in-plane components are exchanged relative to the original reference listing). The coordinate correspondence should be checked against the original reference geometry when using these values for formal validation.

<!-- ![45-degree beam at selected force increments](images/05_45_degree_bending.png) -->

> **Figure placeholder:** Undeformed beam and spatial deformation at selected loads, e.g. 200, 400 and 600 kN.

<!-- ![45-degree beam load-displacement curves](images/05_45_degree_bending_equilibrium.png) -->

> **Optional plot placeholder:** Tip displacement components versus applied force.

### 5.6 — Helicoidal spring

Directory: `isogeometric_beam_helicoidal_spring`

A spatial helical beam subjected to a vertical tip force. The example assesses the response of an initially curved and twisted beam under large spatial deformation. The maximum applied force magnitude is 25 kN. The tested geometry uses 27 control points and 96 integration-point elements.

| Tip displacement | Kratos master [m] |
| --- | ---: |
| $u_x$ | -1.568374607392 |
| $u_y$ | 2.897044134965 |
| $u_z$ | -8.138615581220 |

All three endpoint displacement components reproduce the development-branch results to the displayed precision.

<!-- ![Helicoidal spring at selected force increments](images/06_helicoidal_spring.png) -->

> **Figure placeholder:** Undeformed helix and deformed configurations at selected force increments, e.g. 5, 10, 15, 20 and 25 kN.

<!-- ![Helicoidal spring load-displacement curves](images/06_helicoidal_spring_equilibrium.png) -->

> **Optional plot placeholder:** Tip displacement components versus applied force.

## Visualisation in ParaView

The examples use the IGA VTK output process to export beam geometry and solution data in VTKHDF format. Depending on the example, the output file is named `beam.vtkhdf`, `mainspring.vtkhdf` or another name defined in the project parameters.

1. Open the generated `.vtkhdf` file in ParaView and select **Apply**.
2. Add **Warp By Vector** and select `DISPLACEMENT` as the vector field.
3. Set the scale factor to `1` for true-scale deformation, or use a clearly documented amplification factor for small-displacement examples.
4. If a tubular representation is desired, apply **Extract Surface** followed by **Tube**, and select an appropriate display radius. This radius is a visualisation setting, not necessarily the physical cross-section radius.
5. To display several deformation stages simultaneously, create separate **Force Time** filters from the same time-dependent pipeline and select the required time values. Enable **Ignore Pipeline Time** where needed.
6. Show the original, unwarped geometry alongside the deformed configurations for comparison. Export the scene using **File → Save Screenshot**.

For nonlinear benchmarks, CSV output (where configured) can also be used to plot the equilibrium path. The nonlinear runs documented here generated `load_displacement.csv`.

### Adding screenshots to this README

Create an `images/` directory alongside this README and save the screenshots using the filenames specified in the commented Markdown image links above. Uncomment each link and remove its placeholder text once the corresponding image is available. The optional equilibrium-path plots can be included in the same way.

## Compatibility with Kratos master

The migration from the development branch to the tested master revision required changes to the benchmark input definitions, but no further modification or recompilation of the merged C++ beam implementation after the master installation.

| Previous input | Updated input |
| --- | --- |
| `"geometry_type": "GeometryCurve"` in the beam element definition | Omit the `geometry_type` entry to use the default quadrature-point geometry generation. |
| `HEIGHT`, `WIDTH` | Remove from material variables; use the calculated section properties directly. |
| `I_N` | `I22` |
| `I_V` | `I33` |
| `I_T` | Retain the prescribed torsional constant. |

The inertia mapping above is the mapping used for these six benchmark configurations. For other geometries and asymmetric cross-sections, verify the local axis convention before assigning the moments of inertia. Retain the explicit `GeometryCurveNodes` and `GeometryCurveVariationNodes` entries used for boundary and support definitions.

## Verification scope

| Paper section | Benchmark | Execution on master | Endpoint agreement with development branch |
| --- | --- | --- | --- |
| 5.1 | Membrane–bending interaction | Passed | Confirmed |
| 5.2 | Bending–torsion interaction | Passed | Confirmed |
| 5.3 | Shallow arch | Passed | Confirmed |
| 5.4 | Mainspring | Passed | Confirmed at $k=1$ |
| 5.5 | 45° bending beam | Passed | Confirmed |
| 5.6 | Helicoidal spring | Passed | Confirmed |

The verification establishes successful execution of all six examples and numerical consistency of the reported endpoint quantities between the development and master revisions. It does not establish complete equivalence of all intermediate solution states or a comprehensive validation of the beam formulation.

Remaining work includes quantitative comparison of complete nonlinear equilibrium paths, internal force and moment distributions for the linear interaction benchmarks, and mesh/polynomial-degree convergence studies. The mainspring extra time increment and deprecated analysis-stage hook (`ModifyAfterSolverInitialize`) are also candidates for future cleanup.

## Reference

Bauer et al. (2016). *Nonlinear isogeometric spatial Bernoulli beam*. Computer Methods in Applied Mechanics and Engineering, **303**, 101–127. [https://doi.org/10.1016/j.cma.2015.12.027](https://doi.org/10.1016/j.cma.2015.12.027).
