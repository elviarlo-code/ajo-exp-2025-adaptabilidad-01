"""Genera la figura de rendimiento de las 24 parcelas de Vista Florida."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parents[1]
data = pd.read_csv(root / "data/processed/parcelas_cuantitativas.csv")
names = {"T1": "INIA 105 Donajus", "T2": "INIA 104 Blanco", "T3": "Ajo Chino",
         "T4": "Ajo Kiyan", "T5": "Ajo Santeño", "T6": "Ajo Cañetano"}
order = data.groupby("tratamiento_codigo").rendimiento_total_tn_ha.mean().sort_values(ascending=False).index
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharex=True, sharey=True)
for ax, col, title in zip(axes, ["rendimiento_total_tn_ha", "rendimiento_comercial_tn_ha"],
                          ["A  Rendimiento total", "B  Rendimiento comercial estimado"]):
    labels = []
    for y, code in enumerate(order):
        rows = data[data.tratamiento_codigo == code].sort_values("bloque")
        assert rows.bloque.tolist() == [1, 2, 3, 4]
        labels.append(f"{names[code]} · {int(rows.dds_cosecha.iloc[0])} DDS")
        ax.scatter(rows[col], [y + j for j in [-.16, -.055, .055, .16]],
                   s=32, facecolors="white", edgecolors="#276772", zorder=3)
        ax.scatter(rows[col].mean(), y, marker="D", color="#182e39", s=38, zorder=4)
    ax.set_yticks(range(len(order)), labels)
    ax.set_title(title, fontsize=12)
    ax.set_xlabel("Rendimiento (t/ha)")
    ax.set_xlim(left=0)
    ax.grid(axis="x", color="#d9dfe0")
    ax.spines[["right", "top"]].set_visible(False)
axes[0].invert_yaxis()
fig.tight_layout()
fig.savefig(root / "figures/rendimiento_ajo_2025.svg", bbox_inches="tight")
