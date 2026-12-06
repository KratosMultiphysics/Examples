import KratosMultiphysics as KM
import KratosMultiphysics.IgaApplication
import KratosMultiphysics.StructuralMechanicsApplication as SMA
from KratosMultiphysics.StructuralMechanicsApplication.structural_mechanics_analysis import StructuralMechanicsAnalysis

from pathlib import Path
import os

os.chdir(Path(__file__).resolve().parent)

REFERENCE_UX = -0.300147573786893
REFERENCE_UY = -0.471470706400852


class MembraneBendingInteractionAnalysis(StructuralMechanicsAnalysis):
    def ModifyInitialGeometry(self):
        model_part = self.model["IgaModelPart"]
        tip_model_part = self.model["IgaModelPart.Tip"]
        tip_node = next(iter(tip_model_part.Nodes))

        condition = model_part.CreateNewCondition(
            "PointLoadCondition3D1N", 1, [tip_node.Id],
            model_part.GetProperties()[1])
        tip_model_part.AddCondition(condition)


if __name__ == "__main__":
    with open("ProjectParameters.json", "r", encoding="utf-8") as parameter_file:
        parameters = KM.Parameters(parameter_file.read())

    model = KM.Model()
    MembraneBendingInteractionAnalysis(model, parameters).Run()

    tip_node = next(iter(model["IgaModelPart.Tip"].Nodes))
    displacement = tip_node.GetSolutionStepValue(KM.DISPLACEMENT)
    error_x = abs((displacement[0] - REFERENCE_UX) / REFERENCE_UX)
    error_y = abs((displacement[1] - REFERENCE_UY) / REFERENCE_UY)

    print(f"Tip ux: {displacement[0]:.15e} (reference {REFERENCE_UX:.15e})")
    print(f"Tip uy: {displacement[1]:.15e} (reference {REFERENCE_UY:.15e})")
    print(f"Relative errors: ux={error_x:.3e}, uy={error_y:.3e}")
    # print("Open beam.vtkhdf in ParaView and apply Warp By Vector using DISPLACEMENT.")
