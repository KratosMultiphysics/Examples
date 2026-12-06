import csv
import math

import KratosMultiphysics as KM
import KratosMultiphysics.IgaApplication
import KratosMultiphysics.StructuralMechanicsApplication
from KratosMultiphysics.StructuralMechanicsApplication.structural_mechanics_analysis import StructuralMechanicsAnalysis

from pathlib import Path
import os

os.chdir(Path(__file__).resolve().parent)

BEAM_LENGTH = 1.0


def calculate_reference_displacement(load_parameter):
    """Return the analytical tip displacement from paper Equation (86)."""
    angle = 2.0 * math.pi * load_parameter
    if abs(angle) < 1e-14:
        return 0.0, 0.0

    radius = BEAM_LENGTH / angle
    shortening = BEAM_LENGTH - radius * math.sin(angle)
    transverse_displacement = radius * (1.0 - math.cos(angle))
    return -shortening, transverse_displacement


class MainspringAnalysis(StructuralMechanicsAnalysis):
    def __init__(self, model, parameters):
        super().__init__(model, parameters)
        self.results = []

    def ModifyInitialGeometry(self):
        model_part = self.model["IgaModelPart"]
        variation_nodes = sorted(model_part.Nodes, key=lambda node: node.X0)[-2:]
        if len(variation_nodes) != 2:
            raise RuntimeError(
                f"Expected two nodes controlling the endpoint tangent, got {len(variation_nodes)}")

        properties = model_part.GetProperties()[1]
        for condition_id, node in enumerate(variation_nodes, 1):
            condition = model_part.CreateNewCondition(
                "PointLoadCondition3D1N", condition_id, [node.Id], properties)

    def FinalizeSolutionStep(self):
        super().FinalizeSolutionStep()
        model_part = self.model["IgaModelPart"]
        tip_node = next(iter(self.model["IgaModelPart.Tip"].Nodes))
        displacement = tip_node.GetSolutionStepValue(KM.DISPLACEMENT)
        load_parameter = model_part.ProcessInfo[KM.TIME]
        reference_x, reference_y = calculate_reference_displacement(load_parameter)
        self.results.append((
            load_parameter, displacement[0], displacement[1],
            reference_x, reference_y))

    def Finalize(self):
        super().Finalize()
        with open("load_displacement.csv", "w", newline="", encoding="utf-8") as output_file:
            writer = csv.writer(output_file)
            writer.writerow(("k", "ux", "uy", "reference_ux", "reference_uy"))
            writer.writerows(self.results)


if __name__ == "__main__":
    with open("ProjectParameters.json", "r", encoding="utf-8") as parameter_file:
        parameters = KM.Parameters(parameter_file.read())

    model = KM.Model()
    analysis = MainspringAnalysis(model, parameters)
    analysis.Run()

    _, ux, uy, reference_ux, reference_uy = analysis.results[-1]
    error_x = abs((ux - reference_ux) / BEAM_LENGTH)
    error_y = abs((uy - reference_uy) / BEAM_LENGTH)
    print(f"Final tip ux/L: {ux / BEAM_LENGTH:.15e} (reference {reference_ux / BEAM_LENGTH:.15e})")
    print(f"Final tip uy/L: {uy / BEAM_LENGTH:.15e} (reference {reference_uy / BEAM_LENGTH:.15e})")
    print(f"Absolute normalized errors: ux={error_x:.3e}, uy={error_y:.3e}")
    print("The full response is in load_displacement.csv and mainspring.vtkhdf.")
