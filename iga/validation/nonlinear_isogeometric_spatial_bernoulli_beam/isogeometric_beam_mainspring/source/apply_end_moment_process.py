import KratosMultiphysics as KM
import KratosMultiphysics.StructuralMechanicsApplication as SMA


def Factory(settings, model):
    return ApplyEndMomentProcess(model, settings["Parameters"])


class ApplyEndMomentProcess(KM.Process):
    """Apply a planar end moment through its work-conjugate control-point forces."""

    def __init__(self, model, settings):
        super().__init__()
        settings.ValidateAndAssignDefaults(KM.Parameters(r'''{
            "model_part_name": "IgaModelPart",
            "maximum_moment": 1.0
        }'''))
        self.model_part = model[settings["model_part_name"].GetString()]
        self.maximum_moment = settings["maximum_moment"].GetDouble()

    def ExecuteInitializeSolutionStep(self):
        self._UpdateLoads()

    def _UpdateLoads(self):
        nodes = sorted(self.model_part.Nodes, key=lambda node: node.X0)
        previous_node, tip_node = nodes[-2], nodes[-1]

        dx = (tip_node.X0 + tip_node.GetSolutionStepValue(KM.DISPLACEMENT_X)
              - previous_node.X0 - previous_node.GetSolutionStepValue(KM.DISPLACEMENT_X))
        dy = (tip_node.Y0 + tip_node.GetSolutionStepValue(KM.DISPLACEMENT_Y)
              - previous_node.Y0 - previous_node.GetSolutionStepValue(KM.DISPLACEMENT_Y))
        tangent_norm_squared = dx * dx + dy * dy
        moment = self.maximum_moment * self.model_part.ProcessInfo[KM.TIME]

        tip_force = KM.Array3([
            -moment * dy / tangent_norm_squared,
            moment * dx / tangent_norm_squared,
            0.0
        ])
        previous_force = KM.Array3([-tip_force[0], -tip_force[1], 0.0])

        conditions = sorted(self.model_part.Conditions, key=lambda condition: condition.Id)
        conditions[0].SetValue(SMA.POINT_LOAD, previous_force)
        conditions[1].SetValue(SMA.POINT_LOAD, tip_force)
