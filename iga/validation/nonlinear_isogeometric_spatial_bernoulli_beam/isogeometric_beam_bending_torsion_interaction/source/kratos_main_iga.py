import math

import KratosMultiphysics as KM
import KratosMultiphysics.IgaApplication
import KratosMultiphysics.StructuralMechanicsApplication as SMA
from KratosMultiphysics.StructuralMechanicsApplication.structural_mechanics_analysis import StructuralMechanicsAnalysis

from pathlib import Path
import os

os.chdir(Path(__file__).resolve().parent)

def calculate_reference_values():
    """Evaluate the analytical tip solution from paper Eqs. (81)-(82)."""
    force = 1.0
    radius = 1.0
    young_modulus = 1.999e8
    poisson_ratio = 0.25
    height = 0.1
    width = 0.01

    shear_modulus = young_modulus / (2.0 * (1.0 + poisson_ratio))
    bending_inertia_3 = width * height**3 / 12.0
    torsional_inertia = height * width**3 / 3.0

    reference_uz = (
        force * radius**3 * math.pi / (4.0 * young_modulus * bending_inertia_3)
        + force * radius**3 / (shear_modulus * torsional_inertia)
        * (3.0 * math.pi / 4.0 - 2.0)
    )
    reference_psi = (
        -force * radius**2 * math.pi / (4.0 * young_modulus * bending_inertia_3)
        + force * radius**2 / (shear_modulus * torsional_inertia)
        * (1.0 - math.pi / 4.0)
    )

    return reference_uz, reference_psi


class BendingTorsionInteractionAnalysis(StructuralMechanicsAnalysis):
    def ModifyInitialGeometry(self):
        model_part = self.model["IgaModelPart"]
        tip_model_part = self.model["IgaModelPart.Tip"]
        tip_node = next(iter(tip_model_part.Nodes))

        condition = model_part.CreateNewCondition(
            "PointLoadCondition3D1N", 1, [tip_node.Id],
            model_part.GetProperties()[1])
        tip_model_part.AddCondition(condition)


if __name__ == "__main__":
    reference_uz, reference_psi = calculate_reference_values()

    with open("ProjectParameters.json", "r", encoding="utf-8") as parameter_file:
        parameters = KM.Parameters(parameter_file.read())

    model = KM.Model()
    BendingTorsionInteractionAnalysis(model, parameters).Run()

    tip_node = next(iter(model["IgaModelPart.Tip"].Nodes))
    displacement = tip_node.GetSolutionStepValue(KM.DISPLACEMENT)
    rotation = tip_node.GetSolutionStepValue(KM.ROTATION)
    error_z = abs((displacement[2] - reference_uz) / reference_uz)
    error_psi = abs((rotation[0] - reference_psi) / reference_psi)

    print(f"Tip uz:  {displacement[2]:.15e} (Eq. 81: {reference_uz:.15e})")
    print(f"Tip psi: {rotation[0]:.15e} (Eq. 82: {reference_psi:.15e})")
    print(f"Relative errors: uz={error_z:.3e}, psi={error_psi:.3e}")
    print("Open beam.vtkhdf in ParaView and apply Warp By Vector using DISPLACEMENT.")
