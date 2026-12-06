import csv

import KratosMultiphysics as KM
import KratosMultiphysics.IgaApplication
import KratosMultiphysics.StructuralMechanicsApplication as SMA
from KratosMultiphysics.StructuralMechanicsApplication.structural_mechanics_analysis import (
    StructuralMechanicsAnalysis,
)

from pathlib import Path
import os

os.chdir(Path(__file__).resolve().parent)


RADIUS = 100.0
YOUNG_MODULUS = 1.0e7
I = 1.0 / 12.0
MAX_LOAD = 600.0

REFERENCE_UX = -23.5
REFERENCE_UY = -13.4
REFERENCE_UZ = 53.4


class FortyFiveDegreeBeamAnalysis(StructuralMechanicsAnalysis):

    def __init__(self, model, parameters):
        super().__init__(model, parameters)
        self.results = []
        self.tip_condition = None

    def ModifyInitialGeometry(self):
        model_part = self.model["IgaModelPart"]
        tip_model_part = self.model["IgaModelPart.Tip"]

        tip_node = next(iter(tip_model_part.Nodes))

        properties = model_part.GetProperties()[1]

        self.tip_condition = model_part.CreateNewCondition(
            "PointLoadCondition3D1N",
            1,
            [tip_node.Id],
            properties
        )

        tip_model_part.AddCondition(
            self.tip_condition
        )

        print(
            "Tip node:",
            tip_node.Id,
            "coordinates:",
            tip_node.X0,
            tip_node.Y0,
            tip_node.Z0
        )

    def InitializeSolutionStep(self):
        super().InitializeSolutionStep()

        model_part = self.model["IgaModelPart"]

        load_factor = model_part.ProcessInfo[KM.TIME]
        load = MAX_LOAD * load_factor

        point_load = KM.Array3([
            0.0,
            0.0,
            load
        ])

        self.tip_condition.SetValue(
            SMA.POINT_LOAD,
            point_load
        )

        print(
            f"P = {load:.6f}, "
            f"POINT_LOAD = {list(point_load)}"
        )

    def FinalizeSolutionStep(self):
        super().FinalizeSolutionStep()

        model_part = self.model["IgaModelPart"]
        tip_node = next(
            iter(self.model["IgaModelPart.Tip"].Nodes)
        )

        displacement = tip_node.GetSolutionStepValue(
            KM.DISPLACEMENT
        )

        load_factor = model_part.ProcessInfo[KM.TIME]
        load = MAX_LOAD * load_factor

        load_parameter = (
            load * RADIUS**2
            / (YOUNG_MODULUS * I)
        )

        if model_part.ProcessInfo[KM.STEP] in [1, 2, 60]:

            print("\n--- Boundary condition diagnostics ---")

            for name in ["Support", "SupportVariation", "Tip"]:

                sub_model_part = self.model[f"IgaModelPart.{name}"]

                for node in sub_model_part.Nodes:

                    print(f"\n{name}: Node {node.Id}")

                    print("Fixed UX:", node.IsFixed(KM.DISPLACEMENT_X))
                    print("Fixed UY:", node.IsFixed(KM.DISPLACEMENT_Y))
                    print("Fixed UZ:", node.IsFixed(KM.DISPLACEMENT_Z))
                    print("Fixed RX:", node.IsFixed(KM.ROTATION_X))

                    print(
                        "Displacement:",
                        list(node.GetSolutionStepValue(KM.DISPLACEMENT))
                    )

                    print(
                        "Reaction:",
                        list(node.GetSolutionStepValue(KM.REACTION))
                    )

            print(
                "Actual point load:",
                list(self.tip_condition.GetValue(SMA.POINT_LOAD))
            )

        print(
            f"STEP = {model_part.ProcessInfo[KM.STEP]}, "
            f"P = {load:.3f}, "
            f"UX = {displacement[0]:.8f}, "
            f"UY = {displacement[1]:.8f}, "
            f"UZ = {displacement[2]:.8f}"
        )

        self.results.append(
            (
                load_parameter,
                load,
                displacement[0],
                displacement[1],
                displacement[2],
                displacement[0] / RADIUS,
                displacement[1] / RADIUS,
                displacement[2] / RADIUS,
            )
        )
    
    def Finalize(self):
        super().Finalize()

        with open(
            "load_displacement.csv",
            "w",
            newline="",
            encoding="utf-8"
        ) as output_file:

            writer = csv.writer(output_file)

            writer.writerow([
                "k",
                "P",
                "ux",
                "uy",
                "uz",
                "ux_over_R",
                "uy_over_R",
                "uz_over_R"
            ])

            writer.writerows(self.results)

if __name__ == "__main__":

    with open(
        "ProjectParameters.json",
        "r",
        encoding="utf-8",
    ) as parameter_file:
        parameters = KM.Parameters(
            parameter_file.read()
        )

    model = KM.Model()

    analysis = FortyFiveDegreeBeamAnalysis(
        model,
        parameters,
    )

    analysis.Run()

    _, _, ux, uy, uz, _, _, _ = analysis.results[-1]

    error_x = abs(
        (ux - REFERENCE_UX) / REFERENCE_UX
    )

    error_y = abs(
        (uy - REFERENCE_UY) / REFERENCE_UY
    )

    error_z = abs(
        (uz - REFERENCE_UZ) / REFERENCE_UZ
    )

    print(
        f"Final tip ux: {ux:.12e} "
        f"(reference {REFERENCE_UX:.12e})"
    )

    print(
        f"Final tip uy: {uy:.12e} "
        f"(reference {REFERENCE_UY:.12e})"
    )

    print(
        f"Final tip uz: {uz:.12e} "
        f"(reference {REFERENCE_UZ:.12e})"
    )

    print(
        "Relative errors: "
        f"ux={error_x:.3e}, "
        f"uy={error_y:.3e}, "
        f"uz={error_z:.3e}"
    )

    print(
        "Full equilibrium path written to "
        "load_displacement.csv."
    )
