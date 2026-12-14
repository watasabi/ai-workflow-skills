"""Testes de validação de modelos de séries temporais (numpy, scipy, mpl).

Funções independentes de projeto; aceitam NaN (falhas, separação de folds).

    from ts_validation import (
        stack_folds, xcorr, ljung_box, residual_report,
        friedman_nemenyi, cd_diagram, acf_grid, ccf_grid, describe_choices,
    )

Convenções: `e` é o resíduo `(n, n_saidas)`; `u` são as entradas
`(n, n_entradas)`, alinhadas a `e` no tempo; `xcorr(x, y, lags)` devolve
corr(x(t-τ), y(t)), ou seja, τ > 0 significa que `x` antecede `y`.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence

import numpy as np
from scipy import stats

Z95 = 1.96


def stack_folds(parts: Sequence[np.ndarray], gap: int) -> np.ndarray:
    """Concatena folds com `gap` linhas de NaN entre eles.

    Use `gap` maior ou igual ao maior atraso testado, para nenhum atraso
    cruzar dois folds.
    """
    width = parts[0].shape[1:] if parts[0].ndim > 1 else ()
    sep = np.full((gap, *width), np.nan)
    out = []
    for p in parts:
        out += [np.asarray(p, float), sep]
    return np.concatenate(out[:-1])


def band(x: np.ndarray) -> float:
    """Faixa de 95 % (±1,96/√N) sob a hipótese de ruído branco."""
    return Z95 / np.sqrt(np.sum(~np.isnan(x)))


def xcorr(x: np.ndarray, y: np.ndarray, lags: Sequence[int]) -> np.ndarray:
    """Correlação normalizada corr(x(t-τ), y(t)), ignorando pares com NaN.

    Normaliza pelas variâncias da série inteira, como a ACF clássica, para
    que a faixa ±1,96/√N valha.
    """
    xc, yc = x - np.nanmean(x), y - np.nanmean(y)
    n = np.sum(~np.isnan(x) & ~np.isnan(y))
    den = np.sqrt(np.nansum(xc**2) * np.nansum(yc**2)) / n
    out = []
    for tau in lags:
        if tau >= 0:
            a, b = xc[: len(xc) - tau], yc[tau:]
        else:
            a, b = xc[-tau:], yc[: len(yc) + tau]
        out.append(np.nanmean(a * b) / den)
    return np.array(out)


def ljung_box(e: np.ndarray, h: int = 24) -> tuple[float, float, np.ndarray]:
    """Q de Ljung-Box nos atrasos 1..h; devolve (Q, p, acf[1..h])."""
    lags = np.arange(1, h + 1)
    r = xcorr(e, e, lags)
    n = np.sum(~np.isnan(e))
    q = n * (n + 2) * np.sum(r**2 / (n - lags))
    return float(q), float(stats.chi2.sf(q, h)), r


def residual_report(
    e: np.ndarray, u: np.ndarray, max_lag: int = 24
) -> list[dict]:
    """Testes de Billings, Ljung-Box, teste t e Shapiro-Wilk por saída.

    As frações `*_fora` são a parcela de (entrada, atraso) fora da faixa
    de ±1,96/√N; os atrasos cruzados vão de 0 a `max_lag` (a entrada
    antecede o resíduo).
    """
    lags = np.arange(0, max_lag + 1)
    rows = []
    for j in range(e.shape[1]):
        ej = e[:, j]
        x = ej[~np.isnan(ej)]
        b = band(ej)
        q, p, r = ljung_box(ej, max_lag)

        def frac(arr: np.ndarray, lim: float = b) -> float:
            return float(np.mean(np.abs(arr) > lim))

        uq = [u[:, q_] for q_ in range(u.shape[1])]
        ue = np.array([xcorr(v, ej, lags) for v in uq])
        u2e = np.array([xcorr(v**2, ej, lags) for v in uq])
        eeu = np.array([xcorr(ej * v, ej, lags + 1) for v in uq])
        u2e2 = np.array([xcorr(v**2, ej**2, lags) for v in uq])
        others = [i for i in range(e.shape[1]) if i != j]
        cross = np.array([xcorr(e[:, i], ej, lags) for i in others])
        rows.append(
            {
                "saida": j,
                "n": int(len(x)),
                "media": float(x.mean()),
                "desvio": float(x.std()),
                "t_p": float(stats.ttest_1samp(x, 0).pvalue),
                "shapiro_p": float(stats.shapiro(x[:5000]).pvalue),
                "curtose_excesso": float(stats.kurtosis(x)),
                "assimetria": float(stats.skew(x)),
                "ljung_box_q": q,
                "ljung_box_p": p,
                "ljung_box_critico": float(stats.chi2.ppf(0.95, max_lag)),
                "acf_1": float(r[0]),
                "acf_fora": frac(r),
                "ue_fora": frac(ue),
                "ue_max": float(np.abs(ue).max()),
                "u2e_fora": frac(u2e),
                "e_eu_fora": frac(eeu),
                "u2e2_fora": frac(u2e2),
                "eiej_fora": frac(cross) if len(others) else float("nan"),
                "eiej_0": float(np.abs(cross[:, 0]).max())
                if len(others)
                else float("nan"),
            }
        )
    return rows


def friedman_nemenyi(
    scores: np.ndarray, names: Sequence[str], higher_is_better: bool = True
) -> dict:
    """Friedman (+ Iman-Davenport) e Nemenyi sobre `scores` (blocos, modelos).

    Blocos são folds × cenários × conjuntos de dados; cada célula é a
    métrica agregada do modelo naquele bloco.
    """
    n, k = scores.shape
    sign = -1 if higher_is_better else 1
    ranks = np.array([stats.rankdata(sign * row) for row in scores])
    mean_rank = ranks.mean(axis=0)
    chi2, p = stats.friedmanchisquare(*scores.T)
    f_id = (n - 1) * chi2 / (n * (k - 1) - chi2)
    p_id = stats.f.sf(f_id, k - 1, (k - 1) * (n - 1))
    se = np.sqrt(k * (k + 1) / (6 * n))
    q_alpha = stats.studentized_range.ppf(0.95, k, np.inf) / np.sqrt(2)
    pvals = np.ones((k, k))
    for i in range(k):
        for j in range(k):
            if i != j:
                z = abs(mean_rank[i] - mean_rank[j]) / se
                pvals[i, j] = stats.studentized_range.sf(
                    z * np.sqrt(2), k, np.inf
                )
    return {
        "blocos": n,
        "posicao_media": dict(zip(names, mean_rank.tolist(), strict=True)),
        "chi2": float(chi2),
        "p": float(p),
        "iman_davenport_F": float(f_id),
        "iman_davenport_p": float(p_id),
        "cd": float(q_alpha * se),
        "nemenyi_p": {
            names[i]: dict(zip(names, pvals[i].tolist(), strict=True))
            for i in range(k)
        },
    }


def rm_anova_tukey(scores: np.ndarray, names: Sequence[str]) -> dict:
    """Alternativa paramétrica: ANOVA de medidas repetidas + Tukey HSD.

    Só quando a normalidade dos erros por bloco foi verificada. O Tukey
    abaixo ignora a estrutura pareada (aproximação comum); para pares,
    prefira testes t pareados com correção de Holm.
    """
    n, k = scores.shape
    grand = scores.mean()
    ss_models = n * ((scores.mean(0) - grand) ** 2).sum()
    ss_blocks = k * ((scores.mean(1) - grand) ** 2).sum()
    ss_total = ((scores - grand) ** 2).sum()
    ss_err = ss_total - ss_models - ss_blocks
    df_m, df_e = k - 1, (k - 1) * (n - 1)
    f = (ss_models / df_m) / (ss_err / df_e)
    tukey = stats.tukey_hsd(*scores.T)
    return {
        "F": float(f),
        "p": float(stats.f.sf(f, df_m, df_e)),
        "tukey_p": {
            names[i]: dict(zip(names, tukey.pvalue[i].tolist(), strict=True))
            for i in range(k)
        },
    }


def describe_choices(values: list) -> str:
    """Moda (contagem/total) para categóricos e inteiros; mediana para floats."""
    if all(isinstance(v, float) for v in values):
        v = np.array(values)
        return f"mediana {np.median(v):.3g} [{v.min():.3g}; {v.max():.3g}]"
    mode, count = Counter(values).most_common(1)[0]
    return f"{mode} ({count}/{len(values)})"


# --------------------------------------------------------------------------
# Figuras
# --------------------------------------------------------------------------
def cd_diagram(res: dict, path: str, labels: dict | None = None) -> None:  # noqa: PLR0914
    """Diagrama de diferença crítica (Demšar, 2006), vírgula decimal."""
    import matplotlib.pyplot as plt  # noqa: PLC0415

    ranks = res["posicao_media"]
    labels = labels or {m: m for m in ranks}
    order = sorted(ranks, key=ranks.get)
    k, cd, half = len(order), res["cd"], (len(order) + 1) // 2
    groups = []
    for i in range(k):
        j = i
        while j + 1 < k and ranks[order[j + 1]] - ranks[order[i]] < cd:
            j += 1
        if j > i and not any(g[0] <= i and j <= g[1] for g in groups):
            groups.append((i, j))
    y_bars = [-0.25 - 0.18 * g for g in range(len(groups))]
    y_first, step = min(y_bars, default=-0.2) - 0.45, 0.45
    fig, ax = plt.subplots(figsize=(6.3, 0.45 * half + 1.6))
    ax.axis("off")
    ax.hlines(0, 1, k, color="k", lw=0.8)
    for t in range(1, k + 1):
        ax.vlines(t, 0, 0.12, color="k", lw=0.8)
        ax.text(t, 0.2, str(t), ha="center", va="bottom")
    ax.hlines(0.75, 1, 1 + cd, color="k", lw=1.2)
    ax.text(1 + cd / 2, 0.85, f"CD = {cd:.2f}".replace(".", ","), ha="center")
    for i, m in enumerate(order):
        left = i < half
        yy = y_first - (i if left else k - 1 - i) * step
        xe = 0.2 if left else k + 0.8
        ax.plot([ranks[m], ranks[m], xe], [0, yy, yy], color="k", lw=0.6)
        ax.text(
            xe - 0.1 if left else xe + 0.1,
            yy,
            f"{labels[m]} ({ranks[m]:.1f})".replace(".", ","),
            ha="right" if left else "left",
            va="center",
        )
    for y, (i, j) in zip(y_bars, groups, strict=True):
        ax.hlines(y, ranks[order[i]] - 0.08, ranks[order[j]] + 0.08, lw=2.2)
    ax.set_xlim(-3.2, k + 4.2)
    ax.set_ylim(y_first - (half - 1) * step - 0.3, 1.2)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def acf_grid(
    residuals: dict[str, np.ndarray],
    outputs: Sequence[str],
    path: str,
    max_lag: int = 24,
) -> None:
    """ACF dos resíduos: linhas = modelos, colunas = saídas, com faixa."""
    import matplotlib.pyplot as plt  # noqa: PLC0415

    lags = np.arange(1, max_lag + 1)
    models = list(residuals)
    fig, axes = plt.subplots(
        len(models), len(outputs), figsize=(6.3, 1.6 * len(models) + 0.6),
        sharex=True, sharey=True, squeeze=False,
    )
    for i, m in enumerate(models):
        for j, name in enumerate(outputs):
            e = residuals[m][:, j]
            ax = axes[i, j]
            ax.vlines(lags, 0, xcorr(e, e, lags), color="#1f4e79", lw=1.2)
            ax.axhspan(-band(e), band(e), color="0.85")
            ax.axhline(0, color="k", lw=0.5)
            if i == 0:
                ax.set_title(name)
            if j == 0:
                ax.set_ylabel(m)
            if i == len(models) - 1:
                ax.set_xlabel("atraso (h)")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def ccf_grid(
    residuals: dict[str, np.ndarray],
    inputs: dict[str, np.ndarray],
    input_names: Sequence[str],
    outputs: Sequence[str],
    path: str,
    max_lag: int = 24,
) -> None:
    """Correlação cruzada entrada-resíduo: linhas = entradas, colunas = saídas."""
    import matplotlib.pyplot as plt  # noqa: PLC0415

    lags = np.arange(-max_lag, max_lag + 1)
    fig, axes = plt.subplots(
        len(input_names), len(outputs),
        figsize=(6.3, 1.6 * len(input_names) + 0.6),
        sharex=True, sharey=True, squeeze=False,
    )
    for m, e in residuals.items():
        u = inputs[m]
        for q in range(len(input_names)):
            for j in range(len(outputs)):
                axes[q, j].plot(lags, xcorr(u[:, q], e[:, j], lags), lw=0.9,
                                label=m)
    first = next(iter(residuals.values()))[:, 0]
    for q, qn in enumerate(input_names):
        for j, name in enumerate(outputs):
            ax = axes[q, j]
            ax.axhspan(-band(first), band(first), color="0.85")
            ax.axhline(0, color="k", lw=0.5)
            ax.axvline(0, color="k", lw=0.4, ls=":")
            if q == 0:
                ax.set_title(name)
            if j == 0:
                ax.set_ylabel(qn)
            if q == len(input_names) - 1:
                ax.set_xlabel("atraso τ (h)")
    axes[0, 0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    # Autoteste: resíduo branco passa; resíduo AR(1) e ligado à entrada não.
    rng = np.random.default_rng(0)
    n = 1000
    u = rng.random((n, 2))
    white = rng.normal(size=(n, 1))
    ar = np.zeros((n, 1))
    for t in range(1, n):
        ar[t] = 0.6 * ar[t - 1] + rng.normal()
    leak = rng.normal(size=(n, 1)) + 2 * (u[:, :1] - 0.5)
    for name, e in (("branco", white), ("AR(1)", ar), ("vaza u", leak)):
        r = residual_report(e, u)[0]
        print(
            f"{name:7s} Q={r['ljung_box_q']:7.1f} p={r['ljung_box_p']:.3f} "
            f"acf1={r['acf_1']:+.2f} ue_fora={r['ue_fora']:.0%} "
            f"ue_max={r['ue_max']:.2f} (faixa {Z95 / np.sqrt(n):.2f})"
        )
    scores = rng.normal(size=(10, 4)) + np.array([0.0, 0.2, 1.0, 1.5])
    res = friedman_nemenyi(scores, ["A", "B", "C", "D"])
    print("Friedman p=%.4f CD=%.2f" % (res["p"], res["cd"]), res["posicao_media"])
