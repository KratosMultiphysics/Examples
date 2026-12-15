# Scordelis-Lo Roof with THB Local Refinement

**Author:** Juan Ignacio Camarotti

**Kratos version:** 10.4 (branch `iga_local_refinement_master_thesis`, [PR #14975](https://github.com/KratosMultiphysics/Kratos/pull/14975))

**Kratos applications:** IgaApplication, StructuralMechanicsApplication, LinearSolversApplication

**Source files:** [Scordelis-Lo Roof with THB Local Refinement](https://github.com/KratosMultiphysics/Examples/tree/master/iga/use_cases/scordelis_lo_roof_thb/source)


## Problem definition

The Scordelis-Lo roof benchmark [1] is solved with the Kirchhoff-Love shell element `Shell3pElement` on a single NURBS patch that is locally refined with truncated hierarchical B-splines (THB). The same setup as in the [single patch validation case](../../validation/geometric_linear_analysis_single_patch_scordelis_lo_roof/README.md) is used:

- Length L = 50, radius R = 25, opening angle 2 x 40°, thickness t = 0.25
- Young's modulus E = 4.32e8, Poisson's ratio ν = 0
- Self-weight load of 90 per unit area in -z
- Rigid diaphragms at both curved ends (u_y = u_z = 0), longitudinal edges free

The displacement field has a steep gradient towards the free edges, especially at their midpoints, which makes this case a good candidate for local refinement.

The example also shows how to set up the two IGA output processes:

- `IgaVTKOutputProcess`: samples the solution on a grid per active cell and writes a VTKHDF file.
- `IgaBezierVtuOutputProcess`: writes the exact geometry and solution as rational Bézier cells in a VTU file.


## Model setup

The analysis is built by three modelers that run in the order listed in `ProjectParameters.json`:

```json
"modelers": [
    {
        "modeler_name": "CadIoModeler",
        "Parameters": {
            "cad_model_part_name": "IgaModelPart",
            "geometry_file_name": "geometry.cad.json",
            "local_ref_file_name": "local_refinement.json"
        }
    },
    {
        "modeler_name": "RefinementModeler",
        "Parameters": {
            "refinements_file_name": "refinements.iga.json"
        }
    },
    {
        "modeler_name": "IgaModeler",
        "Parameters": {
            "cad_model_part_name": "IgaModelPart",
            "analysis_model_part_name": "IgaModelPart",
            "physics_file_name": "physics.iga.json"
        }
    }
]
```

1. **CadIoModeler** reads the base geometry (`geometry.cad.json`), a cubic NURBS patch with 4 x 4 spans. The optional `local_ref_file_name` sets the THB refinement for each brep.
2. **RefinementModeler** refines the patch globally (`refinements.iga.json`). It inserts 3 knots per span, giving 16 x 16 spans. Global refinement also works on THB patches, and the hierarchy is built on top of the refined patch.
3. **IgaModeler** creates the elements, conditions and support nodes (`physics.iga.json`) on the active THB cells.

### Local refinement with THB

`local_refinement.json` contains a list of refined regions for each brep. Each region has a hierarchy level, a refinement method (`h`, `p` or `k`) and a range in the parameter space of the surface:

```json
{
    "breps": [
        {
            "brep_id": 2,
            "locally_refined": true,
            "local_refinement": [
                {
                    "type": "THB",
                    "refinement_level": 1,
                    "refinement_method": "h",
                    "refined_region": { "u_range": [0.0, 1.0], "v_range": [0.0, 0.25] }
                },
                ...
                {
                    "type": "THB",
                    "refinement_level": 2,
                    "refinement_method": "h",
                    "refined_region": { "u_range": [0.25, 0.75], "v_range": [0.75, 1.0] }
                }
            ]
        }
    ]
}
```

Each level halves the knot spans of the previous one. In this example:

- Level 1 covers a strip along each free edge (v ∈ [0, 0.25] and v ∈ [0.75, 1]).
- Level 2 covers the middle half of these strips (u ∈ [0.25, 0.75]), where the largest displacement occurs.

The result is 1408 active Bézier cells:

<div align="center">
<img src="data/thb_mesh_top_view.png" alt="THB mesh" width="700">

*Active THB cells (top view)*
</div>


## Output setup

Both output processes are added under `output_processes` in `ProjectParameters.json`. They only work on the breps listed in `brep_surface_ids`, here the roof surface with id 2.

### IGA VTK output (VTKHDF)

```json
"iga_vtk_output": [
    {
        "python_module": "iga_vtk_output_process",
        "kratos_module": "KratosMultiphysics.IgaApplication",
        "Parameters": {
            "model_part_name": "IgaModelPart",
            "brep_surface_ids": [2],
            "nodal_solution_step_data_variables": ["DISPLACEMENT"],
            "output_control_type": "step",
            "output_frequency": 1,
            "output_file_name": "vtk_output/scordelis_lo_roof_thb",
            "output_refinement_surface": [2, 2]
        }
    }
]
```

- `output_refinement_surface` sets the number of sample points inserted per knot span in u and v. With `[2, 2]` each active cell is split into 3 x 3 linear quads, so here 1408 x 9 = 12672 VTK cells are written. Because the sampling follows the active THB cells, the refined regions are also sampled more finely.
- All time steps go into a single `vtk_output/scordelis_lo_roof_thb.vtkhdf` file. An existing file is removed when a new analysis starts.
- Curves can be written in the same way with `brep_curve_ids` and `output_refinement_curve`.

### IGA Bézier VTU output

```json
"iga_bezier_vtu_output": [
    {
        "python_module": "iga_bezier_vtu_output_process",
        "kratos_module": "KratosMultiphysics.IgaApplication",
        "Parameters": {
            "model_part_name": "IgaModelPart",
            "brep_surface_ids": [2],
            "nodal_solution_step_data_variables": ["DISPLACEMENT"],
            "output_control_type": "step",
            "output_frequency": 1,
            "output_file_name": "bezier_output/scordelis_lo_roof_thb"
        }
    }
]
```

- Each active THB cell is extracted to a rational Bézier cell (`VTK_BEZIER_QUADRILATERAL`). The control point weights are written as `RationalWeights`, so the geometry and the solution are exact and not sampled. Trimmed cells are written as rational Bézier triangles.
- One `bezier_output/scordelis_lo_roof_thb_<step>.vtu` is written per output step. They are collected in `bezier_output/scordelis_lo_roof_thb.pvd`.
- In ParaView, increase *Nonlinear Subdivision Level* (Display section, advanced properties) to draw the cells smoothly.

Neither process creates its output folder, so `MainKratos.py` creates the folders before the analysis starts.


## Running the example

From inside the `source` folder:

```bash
python MainKratos.py
```

The run takes around 20 s on a workstation. The `.vtkhdf` file can be opened in ParaView 5.12 or newer, and the `.pvd` file in any recent ParaView version.


## Results

The vertical displacement at the midpoint of the free edge is **u_z = -0.3006**. The converged reference value is -0.3024 [1].

<div align="center">
<img src="data/vtk_output_displacement.png" alt="IgaVTKOutputProcess" width="700">

*Vertical displacement, IgaVTKOutputProcess (VTKHDF)*
</div>

<div align="center">
<img src="data/bezier_output_displacement.png" alt="IgaBezierVtuOutputProcess" width="700">

*Vertical displacement and active Bézier cells, IgaBezierVtuOutputProcess (VTU)*
</div>


## References

1. Josef M. Kiendl, *Isogeometric Analysis and Shape Optimal Design of Shell Structures*, PhD Dissertation, pp. 51–52. [Link](https://mediatum.ub.tum.de/doc/1002634/464162.pdf)
