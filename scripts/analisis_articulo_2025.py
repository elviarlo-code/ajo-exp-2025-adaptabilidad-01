"""Compara seis cultivares de ajo en cuatro bloques completos (campaña 2025)."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import f, shapiro, studentized_range


DEFAULT_INPUT = Path(__file__).resolve().parents[1] / "data/processed/parcelas_cuantitativas.csv"
RESPONSES = {
    "rendimiento_total_tn_ha": "Rendimiento total (t/ha)",
    "rendimiento_comercial_tn_ha": "Rendimiento comercial estimado (t/ha)",
    "peso_bulbo_gr": "Peso medio del bulbo (g)",
    "ancho_bulbo_mm": "Ancho del bulbo (mm)",
    "longitud_bulbo_mm": "Longitud del bulbo (mm)",
}


def analyze(frame, column, label):
    values = frame.pivot(index="bloque", columns="tratamiento_nombre", values=column)
    if values.shape != (4, 6) or not np.isfinite(values.to_numpy()).all():
        raise ValueError(f"{column} requiere seis cultivares completos en cuatro bloques")

    n_blocks, n_cultivars = values.shape
    means = values.mean()
    grand_mean = means.mean()
    residuals = values.sub(means).sub(values.mean(axis=1), axis=0) + grand_mean
    df_cultivar = n_cultivars - 1
    df_error = (n_blocks - 1) * df_cultivar
    mse = np.square(residuals.to_numpy()).sum() / df_error
    if mse <= 0:
        raise ValueError(f"{column} requiere varianza residual positiva")

    ms_cultivar = n_blocks * np.square(means - grand_mean).sum() / df_cultivar
    f_stat = ms_cultivar / mse
    p_global = f.sf(f_stat, df_cultivar, df_error)
    p_shapiro = shapiro(residuals.to_numpy().ravel()).pvalue
    scale = np.sqrt(mse / n_blocks)
    margin = studentized_range.ppf(0.95, n_cultivars, df_error) * scale

    print(f"\n{label}")
    print(f"F({df_cultivar}, {df_error}) = {f_stat:.4f}, p = {p_global:.6f}")
    print(f"Shapiro–Wilk de residuos (orientativo), p = {p_shapiro:.4f}")
    print(means.to_string(float_format=lambda value: f"{value:.3f}"))
    print("Contrastes Tukey, diferencia, IC simultáneo 95 % y p ajustado")
    for first, second in combinations(means.index, 2):
        diff = means[first] - means[second]
        p_adjusted = studentized_range.sf(abs(diff) / scale, n_cultivars, df_error)
        lower, upper = diff - margin, diff + margin
        print(f"{first} / {second}\t{diff:.3f}\t[{lower:.3f}, {upper:.3f}]\t{p_adjusted:.6f}")

    fitted = values - residuals
    return label, fitted.to_numpy().ravel(), residuals.to_numpy().ravel()


def plot_diagnostics(diagnostics, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.stats import probplot

    plt.rcParams["svg.fonttype"] = "none"
    fig, axes = plt.subplots(len(diagnostics), 2, figsize=(10, 14), layout="constrained")
    for (label, fitted, residuals), (scatter, qq) in zip(diagnostics, axes, strict=True):
        scatter.scatter(fitted, residuals, color="#17665e", s=20)
        scatter.axhline(0, color="#707883", linestyle="--", linewidth=1)
        scatter.set(title=label, xlabel="Valor ajustado", ylabel="Residuo")

        (theoretical, ordered), (slope, intercept, _) = probplot(residuals)
        qq.scatter(theoretical, ordered, color="#17665e", s=20)
        qq.plot(theoretical, slope * theoretical + intercept, "--", color="#707883")
        qq.set(title="Gráfico Q–Q", xlabel="Cuantil normal teórico", ylabel="Residuo ordenado")

    fig.suptitle("Ajo 2025 · Diagnóstico de residuos del ANOVA en bloques", fontsize=16)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--diagnostics", type=Path, help="Ruta de salida del gráfico (SVG, PNG o PDF)")
    args = parser.parse_args()
    frame = pd.read_csv(args.input)
    diagnostics = [analyze(frame, column, label) for column, label in RESPONSES.items()]
    if args.diagnostics:
        plot_diagnostics(diagnostics, args.diagnostics)


if __name__ == "__main__":
    main()
