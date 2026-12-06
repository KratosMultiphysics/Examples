import csv
import math
import os

from pathlib import Path

import KratosMultiphysics as KM
import KratosMultiphysics.IgaApplication
import KratosMultiphysics.StructuralMechanicsApplication as SMA

from KratosMultiphysics.StructuralMechanicsApplication.structural_mechanics_analysis import (
    StructuralMechanicsAnalysis,
)


os.chdir(Path(__file__).resolve().parent)


RADIUS = 10.0
HEIGHT = 20.0
DIAMETER = 0.1

YOUNG_MODULUS = 1.0e10

I = math.pi * DIAMETER**4 / 64.0

MAX_LOAD = 25.0


class HelicoidalSpringAnalysis(StructuralMechanicsAnalysis):

    def __init__(self, model, parameters):

        super().__init__(model, parameters)

        self.results = []
        self.tip_condition = None
        self.tip_node = None


    def ModifyInitialGeometry(self):

        model_part = self.model["IgaModelPart"]

        tip_model_part = self.model["IgaModelPart.Tip"]

        self.tip_node = next(iter(tip_model_part.Nodes))

        properties = model_part.GetProperties()[1]

        condition_id = max(
            (
                condition.Id
                for condition in model_part.Conditions
            ),
            default=0
        ) + 1

        self.tip_condition = model_part.CreateNewCondition(
            "PointLoadCondition3D1N",
            condition_id,
            [self.tip_node.Id],
            properties
        )

        tip_model_part.AddCondition(
            self.tip_condition
        )

        print("\n--- Tip load condition ---")

        print(
            "Tip node:",
            self.tip_node.Id,
            "coordinates:",
            self.tip_node.X0,
            self.tip_node.Y0,
            self.tip_node.Z0
        )


    def ModifyAfterSolverInitialize(self):

        super().ModifyAfterSolverInitialize()

        model_part = self.model["IgaModelPart"]

        support_node = next(
            iter(self.model["IgaModelPart.Support"].Nodes)
        )

        variation_node = next(
            iter(
                self.model[
                    "IgaModelPart.SupportVariation"
                ].Nodes
            )
        )

        # Initial endpoint tangent from control points.
        tangent_x = variation_node.X0 - support_node.X0
        tangent_y = variation_node.Y0 - support_node.Y0
        tangent_z = variation_node.Z0 - support_node.Z0

        coefficient = tangent_z / tangent_x

        # Enforce UZ = coefficient * UX.
        constraint_id = max(
            (
                constraint.Id
                for constraint
                in model_part.MasterSlaveConstraints
            ),
            default=0
        ) + 1

        model_part.CreateNewMasterSlaveConstraint(
            "LinearMasterSlaveConstraint",
            constraint_id,
            variation_node,
            KM.DISPLACEMENT_X,
            variation_node,
            KM.DISPLACEMENT_Z,
            coefficient,
            0.0
        )

        print("\n--- Clamp diagnostics ---")

        print("Support node:", support_node.Id)
        print("Support variation node:", variation_node.Id)

        print(
            "Initial tangent:",
            tangent_x,
            tangent_y,
            tangent_z
        )

        print("Constraint coefficient:", coefficient)

        print(
            "Number of constraints:",
            model_part.NumberOfMasterSlaveConstraints()
        )


    def InitializeSolutionStep(self):

        super().InitializeSolutionStep()

        model_part = self.model["IgaModelPart"]

        load_factor = model_part.ProcessInfo[KM.TIME]
        load = MAX_LOAD * load_factor

        point_load = KM.Array3([
            0.0,
            0.0,
            -load
        ])

        self.tip_condition.SetValue(
            SMA.POINT_LOAD,
            point_load
        )

        print(
            f"k = {load_factor:.6f}, "
            f"P = {load:.6f}, "
            f"POINT_LOAD = {list(point_load)}"
        )


    def FinalizeSolutionStep(self):

        model_part = self.model["IgaModelPart"]

        displacement = self.tip_node.GetSolutionStepValue(
            KM.DISPLACEMENT
        )

        load_factor = model_part.ProcessInfo[KM.TIME]
        load = MAX_LOAD * load_factor

        self.results.append((
            load_factor,
            load,
            displacement[0],
            displacement[1],
            displacement[2],
            displacement[0] / RADIUS,
            displacement[1] / RADIUS,
            displacement[2] / RADIUS
        ))

        print(
            f"STEP = {model_part.ProcessInfo[KM.STEP]}, "
            f"P = {load:.6f}, "
            f"UX = {displacement[0]:.8f}, "
            f"UY = {displacement[1]:.8f}, "
            f"UZ = {displacement[2]:.8f}"
        )

        variation_node = next(
            iter(
                self.model[
                    "IgaModelPart.SupportVariation"
                ].Nodes
            )
        )

        ux = variation_node.GetSolutionStepValue(
            KM.DISPLACEMENT_X
        )

        uz = variation_node.GetSolutionStepValue(
            KM.DISPLACEMENT_Z
        )

        print(
            "Tangent constraint residual:",
            uz - ux / math.pi
        )

        super().FinalizeSolutionStep()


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
        encoding="utf-8"
    ) as parameter_file:

        parameters = KM.Parameters(
            parameter_file.read()
        )

    model = KM.Model()

    analysis = HelicoidalSpringAnalysis(
        model,
        parameters
    )

    analysis.Run()

    k, load, ux, uy, uz, _, _, _ = analysis.results[-1]

    print("\n--- Final results ---")

    print(f"Load parameter: {k:.6f}")
    print(f"Applied load: {load:.6f} kN")

    print(f"Final tip ux: {ux:.12e}")
    print(f"Final tip uy: {uy:.12e}")
    print(f"Final tip uz: {uz:.12e}")

    print(
        "Full equilibrium path written to "
        "load_displacement.csv."
    )