"""Distribución de calibres y ACP por parcela de la campaña 2025."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
VARIABLES = ["rendimiento_total_tn_ha", "peso_bulbo_gr", "ancho_bulbo_mm",
             "longitud_bulbo_mm", "num_dientes"]
NAMES = ["Rendimiento", "Peso", "Ancho", "Longitud", "Dientes"]


def main():
    plots = pd.read_csv(DATA / "parcelas_cuantitativas.csv")
    bulbs = pd.read_csv(DATA / "biometria_con_calibre.csv")
    design = pd.crosstab(plots.bloque, plots.tratamiento_codigo)
    assert design.shape == (4, 6) and (design == 1).all().all()
    assert not bulbs.duplicated(["parcela", "num_planta"]).any()
    assert set(plots.parcela) == set(bulbs.parcela)
    assert bulbs.groupby("parcela").size().eq(10).all()
    assert bulbs.calibre_com.isin(range(3, 8)).all()
    counts = pd.crosstab(bulbs.tratamiento, bulbs.calibre_com)
    assert counts.sum(axis=1).eq(40).all()
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    counts.to_csv(RESULTS / "calibres_ajo_2025.csv")
    adjusted = plots[VARIABLES] - plots.groupby("bloque")[VARIABLES].transform("mean")
    z = adjusted / adjusted.std(ddof=1)
    u, singular, vt = np.linalg.svd(z, full_matrices=False)
    # Orientar CP1 hacia mayor peso y CP2 hacia mayor número de dientes.
    signs = np.sign([vt[0, 1], vt[1, 4]])
    scores = u[:, :2] * singular[:2] * signs
    corr = vt[:2].T * singular[:2] / np.sqrt(len(z) - 1) * signs
    pct = 100 * singular**2 / sum(singular**2)
    coords = plots[["parcela", "bloque", "tratamiento_nombre"]].copy()
    coords[["CP1", "CP2"]] = scores
    coords.to_csv(RESULTS / "acp_parcelas_2025.csv", index=False)
    correlations = pd.DataFrame(corr, index=VARIABLES, columns=["CP1", "CP2"])
    correlations.to_csv(RESULTS / "acp_correlaciones_2025.csv")
    print(pct, correlations, coords.groupby("tratamiento_nombre")[["CP1","CP2"]].mean(), sep="\n")
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(10, 4.8), layout="constrained")
    labels = {"AJO CANETANO":"Cañetano", "AJO CHINO":"Chino", "AJO KIYAN":"Kiyan",
              "AJO SANTENO":"Santeño", "INIA 104 BLANCO":"INIA 104 Blanco",
              "INIA 105 DONAJUS":"INIA 105 Donajus"}
    for (name, group), marker in zip(coords.groupby("tratamiento_nombre"), "os^DvP", strict=True):
        points = ax.scatter(group.CP1, group.CP2, marker=marker, s=28, label=labels[name])
        ax.scatter(group.CP1.mean(), group.CP2.mean(), marker=marker, s=95,
                   color=points.get_facecolor(), edgecolor="black")
    ax.axhline(0, color="0.8", zorder=0)
    ax.axvline(0, color="0.8", zorder=0)
    ax.set(xlabel=f"CP1 ({pct[0]:.1f} %)", ylabel=f"CP2 ({pct[1]:.1f} %)")
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5,-0.14), ncol=2)
    y = np.arange(len(NAMES))
    for j, offset in enumerate([-0.18,0.18]):
        bars.barh(y + offset, corr[:,j], height=.34, label=f"CP{j+1}")
    bars.set(yticks=y, yticklabels=NAMES, xlim=(-1,1), xlabel="Correlación con el componente")
    bars.axvline(0,color="0.4",linewidth=.8)
    bars.legend()
    with plt.rc_context({"svg.fonttype":"none"}):
        fig.savefig(FIGURES / "acp_perfiles_2025.svg")
    plt.close(fig)


if __name__ == "__main__":
    main()
