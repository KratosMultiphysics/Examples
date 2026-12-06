import csv
import os
from pathlib import Path

import KratosMultiphysics as KM
import KratosMultiphysics.IgaApplication as IGA
import KratosMultiphysics.StructuralMechanicsApplication as SMA
from KratosMultiphysics.StructuralMechanicsApplication.structural_mechanics_analysis import StructuralMechanicsAnalysis

os.chdir(Path(__file__).resolve().parent)
MAX_DISPLACEMENT = 1.8
APEX_PARAMETER = 0.5


class ShallowArchAnalysis(StructuralMechanicsAnalysis):
    def __init__(self, model, parameters):
        super().__init__(model, parameters)
        self.results = [(0., 0., 0., 0., 0., 0.)]

    def ModifyInitialGeometry(self):
        super().ModifyInitialGeometry()
        mp = self.model['IgaModelPart']
        curve = mp.GetGeometry(2)
        ids, values = IGA.EvaluateNurbsCurveShapeFunctions(curve, APEX_PARAMETER)
        self.apex_basis = [(mp.GetNode(int(i)), float(n)) for i, n in zip(ids, values) if abs(n) > 1e-12]
        assert abs(sum(n for _, n in self.apex_basis) - 1.) < 1e-10
        self.apex_initial = [sum(n * getattr(node, component) for node, n in self.apex_basis) for component in ('X0', 'Y0', 'Z0')]
        assert abs(self.apex_initial[0] - 17.) < 1e-8
        # Auxiliary prescribed-displacement master. It is not a beam control point.
        node_id = max(node.Id for node in mp.Nodes) + 1
        self.control = mp.CreateNewNode(node_id, *self.apex_initial)
        self.control.AddDof(KM.DISPLACEMENT_Y, KM.REACTION_Y)
        self.control.Fix(KM.DISPLACEMENT_Y)
        print('Apex initial position:', self.apex_initial)
        print('Apex basis:', [(node.Id, n) for node, n in self.apex_basis])

    def ModifyAfterSolverInitialize(self):
        super().ModifyAfterSolverInitialize()

        model_part = self.model["IgaModelPart"]

        # NEW: Select control points directly
        beam_model_part = self.model["IgaModelPart.Beam"]

        control_points = sorted(
            beam_model_part.Nodes,
            key=lambda node: node.X0
        )

        left_support = control_points[0]
        left_variation = control_points[1]

        right_support = control_points[-1]
        right_variation = control_points[-2]

        self.support_nodes = [
            left_support,
            left_variation,
            right_variation,
            right_support
        ]

        # NEW: Correct the RightVariation submodelpart
        right_variation_model_part = self.model[
            "IgaModelPart.RightVariation"
        ]

        for node in list(right_variation_model_part.Nodes):
            right_variation_model_part.RemoveNode(node.Id)

        right_variation_model_part.AddNode(right_variation)
        # Fix both beam endpoints.
        for support in [left_support, right_support]:

            support.Fix(KM.DISPLACEMENT_X)
            support.Fix(KM.DISPLACEMENT_Y)
            support.Fix(KM.DISPLACEMENT_Z)
            support.Fix(KM.ROTATION_X)

        # Prevent out-of-plane tangent variation.
        for variation in [left_variation, right_variation]:

            variation.Fix(KM.DISPLACEMENT_Z)
            
        for name, support, variation in [
            ("Left", left_support, left_variation),
            ("Right", right_support, right_variation)
        ]:

            dx = variation.X0 - support.X0
            dy = variation.Y0 - support.Y0

            slope = dy / dx

            constraint_id = max(
                (
                    constraint.Id
                    for constraint in model_part.MasterSlaveConstraints
                ),
                default=0
            ) + 1

            model_part.CreateNewMasterSlaveConstraint(
                "LinearMasterSlaveConstraint",
                constraint_id,
                variation,
                KM.DISPLACEMENT_X,
                variation,
                KM.DISPLACEMENT_Y,
                slope,
                0.0
            )

            print(
                f"{name} support:", support.Id,
                "variation:", variation.Id,
                "tangent slope:", slope
            )
        
        self.apex_slave, self.slave_weight = max(self.apex_basis, key=lambda item: abs(item[1]))
        self.other_basis = [(node, n) for node, n in self.apex_basis if node.Id != self.apex_slave.Id]
        masters = [self.control.GetDof(KM.DISPLACEMENT_Y)] + [node.GetDof(KM.DISPLACEMENT_Y) for node, _ in self.other_basis]
        slaves = [self.apex_slave.GetDof(KM.DISPLACEMENT_Y)]
        relation = KM.Matrix(1, len(masters))
        relation[0, 0] = 1. / self.slave_weight
        for j, (_, n) in enumerate(self.other_basis, 1):
            relation[0, j] = -n / self.slave_weight
        constant = KM.Vector(1)
        constant[0] = 0.0
        constraint_id = max(
            (
                constraint.Id
                for constraint in model_part.MasterSlaveConstraints
            ),
            default=0
        ) + 1
        
        model_part.CreateNewMasterSlaveConstraint('LinearMasterSlaveConstraint', constraint_id, masters, slaves, relation, constant)
        print('Apex slave:', self.apex_slave.Id, 'control node:', self.control.Id)
        print('Number of constraints:', model_part.NumberOfMasterSlaveConstraints())

    def InitializeSolutionStep(self):
        mp = self.model['IgaModelPart']
        target = -MAX_DISPLACEMENT * mp.ProcessInfo[KM.TIME]
        self.control.SetSolutionStepValue(KM.DISPLACEMENT_Y, target)
        super().InitializeSolutionStep()
        # Start Newton with the apex constraint satisfied at the new prescribed value.
        other = sum(n * node.GetSolutionStepValue(KM.DISPLACEMENT_Y) for node, n in self.other_basis)
        self.apex_slave.SetSolutionStepValue(KM.DISPLACEMENT_Y, (target-other)/self.slave_weight)

    def FinalizeSolutionStep(self):
        super().FinalizeSolutionStep()
        mp = self.model['IgaModelPart']
        uy = sum(n * node.GetSolutionStepValue(KM.DISPLACEMENT_Y) for node, n in self.apex_basis)
        target = self.control.GetSolutionStepValue(KM.DISPLACEMENT_Y)
        # Positive P denotes downward applied force. Sum physical support reactions,
        # including both tangent-control nodes; exclude the auxiliary node.
        P = sum(node.GetSolutionStepValue(KM.REACTION_Y) for node in self.support_nodes)
        P_apex = -sum(node.GetSolutionStepValue(KM.REACTION_Y) for node, _ in self.apex_basis)
        constraint_error = uy-target
        self.results.append((mp.ProcessInfo[KM.TIME], -uy, P, P_apex, constraint_error, P-P_apex))
        print(f'v = {-uy:.8f}, P = {P:.8f}, P_apex = {P_apex:.8f}, constraint error = {constraint_error:.3e}, force balance error = {P-P_apex:.3e}')

    def Finalize(self):
        super().Finalize()
        with open('load_displacement.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['k', 'v', 'P', 'P_apex', 'constraint_error', 'force_balance_error'])
            writer.writerows(self.results)


if __name__ == '__main__':
    parameters = KM.Parameters(Path('ProjectParameters.json').read_text())
    analysis = ShallowArchAnalysis(KM.Model(), parameters)
    analysis.Run()
    print('Full equilibrium path written to load_displacement.csv.')
