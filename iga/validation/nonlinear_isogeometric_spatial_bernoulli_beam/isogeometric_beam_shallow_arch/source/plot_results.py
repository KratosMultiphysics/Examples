import csv
import matplotlib.pyplot as plt

displacement = []
force = []

with open("load_displacement.csv", "r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        displacement.append(float(row["v"]))
        force.append(float(row["P"]))

plt.figure(figsize=(8, 5))

plt.plot(
    [0.0] + displacement,
    [0.0] + force,
    label="IGA Bernoulli Beam, p=3, n=16",
    linewidth=2
)

plt.xlabel("Apex displacement [m]")
plt.ylabel("Reaction force [kN]")
plt.title("Shallow arch — nonlinear equilibrium path")

plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig("load_displacement.png", dpi=300)
plt.close()