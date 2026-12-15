import os

import KratosMultiphysics
import KratosMultiphysics.IgaApplication
from KratosMultiphysics.StructuralMechanicsApplication.structural_mechanics_analysis import StructuralMechanicsAnalysis

if __name__ == "__main__":
    with open("ProjectParameters.json", "r") as parameter_file:
        parameters = KratosMultiphysics.Parameters(parameter_file.read())

    # The IGA output processes do not create their output folders
    for output_list in ["iga_vtk_output", "iga_bezier_vtu_output"]:
        for output in parameters["output_processes"][output_list].values():
            output_file_name = output["Parameters"]["output_file_name"].GetString()
            os.makedirs(os.path.dirname(output_file_name), exist_ok=True)

    model = KratosMultiphysics.Model()
    StructuralMechanicsAnalysis(model, parameters).Run()
