import json
from pathlib import Path

import numpy as np
from scipy.interpolate import make_interp_spline


RADIUS = 10.0
HEIGHT = 20.0
DEGREE = 3
NUMBER_OF_SPANS = 24

OUTPUT_DIRECTORY = Path(__file__).resolve().parent


def helix(theta):
    return np.column_stack((
        RADIUS * np.sin(2.0 * np.pi * theta),
        RADIUS * np.cos(2.0 * np.pi * theta),
        HEIGHT * theta
    ))


# Generate interpolation points.
parameters = np.linspace(
    0.0,
    1.0,
    NUMBER_OF_SPANS + 1
)

coordinates = helix(parameters)


# Prescribe exact endpoint tangents.
start_tangent = np.array([
    2.0 * np.pi * RADIUS,
    0.0,
    HEIGHT
])

end_tangent = start_tangent.copy()


# Construct cubic B-spline.
curve = make_interp_spline(
    parameters,
    coordinates,
    k=DEGREE,
    bc_type=(
        [(1, start_tangent)],
        [(1, end_tangent)]
    )
)

control_points = curve.c
knots = curve.t


# Convert control points to Kratos CAD format.
cad_control_points = [
    [
        i + 1,
        [
            float(point[0]),
            float(point[1]),
            float(point[2]),
            1.0
        ]
    ]
    for i, point in enumerate(control_points)
]


# Construct CAD geometry.
cad_data = {
    "breps": [
        {
            "brep_id": 1,
            "faces": [],
            "edges": [
                {
                    "brep_id": 2,
                    "3d_curve": {
                        "is_rational": False,
                        "degree": DEGREE,
                        "knot_vector": knots.tolist(),
                        "control_points": cad_control_points,
                        "active_range": [0.0, 1.0]
                    },
                    "topology": []
                }
            ],
            "vertices": []
        }
    ]
}


# Write CAD geometry.
output_file = OUTPUT_DIRECTORY / "geometry.cad.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(cad_data, file, indent=4)


# Verify geometric approximation.
test_parameters = np.linspace(
    0.0,
    1.0,
    10001
)

exact_coordinates = helix(test_parameters)
spline_coordinates = curve(test_parameters)

errors = np.linalg.norm(
    spline_coordinates - exact_coordinates,
    axis=1
)


# Print diagnostics.
print("\n--- Geometry diagnostics ---")
print("Degree:", DEGREE)
print("Number of control points:", len(control_points))
print("Number of knots:", len(knots))
print("Number of spans:", len(np.unique(knots)) - 1)

print("\nFirst control point:", control_points[0])
print("Second control point:", control_points[1])
print("Last control point:", control_points[-1])

print("\nInitial tangent:", curve(0.0, nu=1))
print("Final tangent:", curve(1.0, nu=1))

print("\nMaximum geometry error:", np.max(errors))
print("CAD geometry written to:", output_file)