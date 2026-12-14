"""Funções de EDA para séries temporais multivariadas (numpy, pandas,
scipy e statsmodels). Cada função devolve tabelas ou arrays; os gráficos
ficam a cargo do notebook.

Convenções: `df` é um DataFrame horário (índice de tempo ou inteiro), sem
NaN, a não ser quando dito; `inputs`/`outputs` são listas de colunas.
"""

from __future__ import annotations

import warnings
from collections.abc import Sequence

import numpy as np
import pandas as pd
from scipy import signal

# --------------------------------------------------------------------------
# 0. Qualidade
# --------------------------------------------------------------------------


def quality_flags(
    df: pd.DataFrame,
    rules: dict[str, tuple[float | None, float | None]],
    max_jump: dict[str, float] | None = None,
    stuck_hours: int = 12,
    guard: int = 3,
) -> pd.DataFrame:
    """Marca falhas por regras físicas, mais uma banda de guarda.

    Args:
        rules: coluna -> (mínimo válido, máximo válido); None ignora.
        max_jump: coluna -> |Δ| máximo por passo (ex.: nível 0,3 m/h).
        stuck_hours: valor repetido por tantas horas ou mais vira falha.
            Antes, meça quanto de repetição é legítimo (patamares).
        guard: linhas marcadas antes e depois de cada falha.

    Returns:
        DataFrame booleano com uma coluna por regra, mais `qualquer`.
    """
    flags = {}
    for col, (lo, hi) in rules.items():
        x = df[col]
        bad = pd.Series(False, index=df.index)
        if lo is not None:
            bad |= x < lo
        if hi is not None:
            bad |= x >= hi
        flags[f"{col}_faixa"] = bad
    for col, lim in (max_jump or {}).items():
        flags[f"{col}_salto"] = df[col].diff().abs() > lim
    for col in rules:
        same = df[col].diff().abs() < 1e-9
        run = same.groupby((~same).cumsum()).cumsum()
        flags[f"{col}_preso"] = run >= stuck_hours - 1
    out = pd.DataFrame(flags)
    anyb = out.any(axis=1).to_numpy().copy()
    idx = np.flatnonzero(anyb)
    for k in range(-guard, guard + 1):
        anyb[np.clip(idx + k, 0, len(anyb) - 1)] = True
    out["qualquer"] = anyb
    return out


def repeat_rates(df: pd.DataFrame, hours: Sequence[int] = (3, 6, 12, 24)) -> pd.DataFrame:
    """% das horas em que cada coluna está repetida há >= h horas."""
    rows = {}
    for col in df:
        same = df[col].diff().abs() < 1e-9
        run = same.groupby((~same).cumsum()).cumsum()
        rows[col] = {h: 100 * float((run >= h - 1).mean()) for h in hours}
    return pd.DataFrame(rows).T


# --------------------------------------------------------------------------
# 1. Baselines
# --------------------------------------------------------------------------


def r2(y: np.ndarray, p: np.ndarray) -> float:
    m = ~(np.isnan(y) | np.isnan(p))
    y, p = y[m], p[m]
    return float(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def naive_baselines(
    df: pd.DataFrame, outputs: Sequence[str], horizons: Sequence[int] = (1, 6, 12),
    season: int = 24,
) -> pd.DataFrame:
    """R² da persistência e do sazonal ingênuo em cada horizonte.

    Persistência em h: ŷ(t+h) = y(t). Sazonal: ŷ(t+h) = y(t+h-season),
    válido para h <= season.
    """
    rows = []
    for col in outputs:
        y = df[col].to_numpy(float)
        for h in horizons:
            pers = np.r_[np.full(h, np.nan), y[:-h]]
            seas = np.r_[np.full(season, np.nan), y[:-season]]
            rows.append({"saida": col, "h": h, "persistencia": r2(y, pers),
                         "sazonal": r2(y, seas)})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# 3. Decomposição causal
# --------------------------------------------------------------------------


def atrous_haar(x: np.ndarray, levels: int = 4) -> np.ndarray:
    """À trous de Haar causal: `(n, levels+1)` = detalhes d1..dJ + aproximação.

    Cada nível j média o sinal com o valor 2^(j-1) passos atrás (só o
    passado). A soma das colunas reconstrói `x` exatamente.
    """
    x = np.asarray(x, float)
    comps, c = [], x.copy()
    for j in range(levels):
        step = 2**j
        prev = np.r_[np.full(step, c[0]), c[:-step]]
        smooth = 0.5 * (c + prev)
        comps.append(c - smooth)
        c = smooth
    comps.append(c)
    return np.stack(comps, axis=1)


def band_variance(df: pd.DataFrame, cols: Sequence[str], levels: int = 4) -> pd.DataFrame:
    """% da variância de cada coluna por banda do à trous (2-4 h ... >2^J h)."""
    names = [f"{2**j}-{2**(j+1)} h" for j in range(1, levels + 1)]
    names[-1] = names[-1]
    names.append(f">{2**(levels+1)} h")
    rows = {}
    for col in cols:
        comps = atrous_haar(df[col].to_numpy(float), levels)
        var = comps.var(axis=0)
        rows[col] = 100 * var / var.sum()
    return pd.DataFrame(rows, index=names).T


def causality_check(transform, x: np.ndarray, t0: int, seed: int = 0) -> float:
    """Maior mudança em t <= t0 quando o futuro (t > t0) é trocado por ruído.

    `transform(x) -> array` com o mesmo comprimento. Deve dar ~0; se não
    der, a transformação vaza o futuro (ex.: EWT, Savgol centrado).
    """
    rng = np.random.default_rng(seed)
    x2 = np.asarray(x, float).copy()
    x2[t0 + 1:] = rng.normal(size=len(x2) - t0 - 1)
    a, b = np.asarray(transform(x)), np.asarray(transform(x2))
    return float(np.abs(a[: t0 + 1] - b[: t0 + 1]).max())


# --------------------------------------------------------------------------
# 4-5. Estacionariedade e memória
# --------------------------------------------------------------------------


def stationarity(df: pd.DataFrame) -> pd.DataFrame:
    """ADF (H0: raiz unitária) e KPSS (H0: estacionária), lado a lado."""
    from statsmodels.tsa.stattools import adfuller, kpss  # noqa: PLC0415

    rows = []
    for col in df:
        x = df[col].dropna().to_numpy(float)
        if np.ptp(x) == 0:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            kp = kpss(x, regression="c", nlags="auto")[1]
        rows.append({"coluna": col, "adf_p": adfuller(x, autolag="AIC")[1],
                     "kpss_p": kp})
    out = pd.DataFrame(rows).set_index("coluna")
    out["leitura"] = np.where(
        (out.adf_p < 0.05) & (out.kpss_p > 0.05), "estacionária",
        np.where((out.adf_p >= 0.05) & (out.kpss_p <= 0.05),
                 "não estacionária", "ambígua"))
    return out


# --------------------------------------------------------------------------
# 6. Frequência
# --------------------------------------------------------------------------


def welch_peaks(df: pd.DataFrame, k: int = 3, nperseg: int = 256) -> pd.DataFrame:
    """Os k maiores picos da PSD de Welch de cada coluna, em horas."""
    rows = []
    for col in df:
        f, p = signal.welch(df[col].to_numpy(float) - df[col].mean(),
                            fs=1.0, nperseg=min(nperseg, len(df)))
        f, p = f[1:], p[1:]
        peaks, _ = signal.find_peaks(p)
        top = peaks[np.argsort(p[peaks])[::-1][:k]]
        rows.append({"coluna": col, **{f"pico{i+1}_h": 1 / f[j] for i, j in enumerate(top)}})
    return pd.DataFrame(rows).set_index("coluna").round(1)


def coherence_table(
    df: pd.DataFrame, inputs: Sequence[str], outputs: Sequence[str],
    band_h: tuple[float, float] = (2, 32), nperseg: int = 128,
) -> pd.DataFrame:
    """Maior coerência quadrática entrada→saída e o período do pico."""
    rows = []
    for u in inputs:
        for y in outputs:
            f, c = signal.coherence(df[u].to_numpy(float), df[y].to_numpy(float),
                                    fs=1.0, nperseg=min(nperseg, len(df)))
            m = (f > 1 / band_h[1]) & (f < 1 / band_h[0])
            j = np.argmax(np.where(m, c, -1))
            rows.append({"entrada": u, "saida": y, "coerencia": c[j],
                         "periodo_h": 1 / f[j]})
    return pd.DataFrame(rows).sort_values("coerencia", ascending=False)


# --------------------------------------------------------------------------
# 7. Dependência
# --------------------------------------------------------------------------


def granger_pairwise(df: pd.DataFrame, maxlag: int = 12) -> pd.DataFrame:
    """Granger par a par (teste F): menor p e o lag correspondente."""
    from statsmodels.tsa.stattools import grangercausalitytests  # noqa: PLC0415

    rows = []
    for cause in df:
        for effect in df:
            if cause == effect or np.ptp(df[cause]) == 0:
                continue
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res = grangercausalitytests(df[[effect, cause]], maxlag)
            p = {lag: r[0]["ssr_ftest"][1] for lag, r in res.items()}
            best = min(p, key=p.get)
            rows.append({"causa": cause, "efeito": effect, "lag": best,
                         "p": p[best]})
    return pd.DataFrame(rows).sort_values("p")


def granger_var(df: pd.DataFrame, maxlags: int = 24) -> pd.DataFrame:
    """Granger **condicional**: VAR de todas as séries (ordem por AIC), Wald.

    Responde se o passado de A ajuda a prever B descontada a memória de B
    e de todas as outras séries.
    """
    from statsmodels.tsa.api import VAR  # noqa: PLC0415

    cols = [c for c in df if np.ptp(df[c]) > 0]
    fit = VAR(df[cols]).fit(maxlags=maxlags, ic="aic")
    rows = []
    for cause in cols:
        for effect in cols:
            if cause != effect:
                t = fit.test_causality(effect, [cause], kind="wald")
                rows.append({"causa": cause, "efeito": effect, "p": t.pvalue,
                             "ordem_var": fit.k_ar})
    return pd.DataFrame(rows).sort_values("p")


def prewhitened_ccf(x: np.ndarray, y: np.ndarray, ar_order: int = 24,
                    max_lag: int = 24) -> tuple[np.ndarray, np.ndarray, int]:
    """Correlação cruzada x→y após pré-branquear x por um AR.

    O mesmo filtro AR estimado em x é aplicado a y (Box-Jenkins). Devolve
    (lags, ccf, lag do pico); lag > 0 significa que x antecede y.
    """
    from statsmodels.tsa.ar_model import AutoReg  # noqa: PLC0415

    x = np.asarray(x, float) - np.mean(x)
    y = np.asarray(y, float) - np.mean(y)
    phi = AutoReg(x, lags=ar_order, trend="n").fit().params
    filt = np.r_[1.0, -phi]
    ax, ay = signal.lfilter(filt, 1, x)[ar_order:], signal.lfilter(filt, 1, y)[ar_order:]
    lags = np.arange(-max_lag, max_lag + 1)
    n = len(ax)
    den = ax.std() * ay.std() * n
    ccf = np.array([
        np.sum(ax[: n - k] * ay[k:]) / den if k >= 0 else np.sum(ax[-k:] * ay[: n + k]) / den
        for k in lags
    ])
    return lags, ccf, int(lags[np.argmax(np.abs(ccf))])


def cointegration(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Engle-Granger por par e traço de Johansen (rank)."""
    from statsmodels.tsa.stattools import coint  # noqa: PLC0415
    from statsmodels.tsa.vector_ar.vecm import coint_johansen  # noqa: PLC0415

    cols = [c for c in df if np.ptp(df[c]) > 0]
    pairs = []
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            pairs.append({"a": a, "b": b, "p": coint(df[a], df[b])[1]})
    jo = coint_johansen(df[cols], det_order=0, k_ar_diff=1)
    johansen = pd.DataFrame({"traco": jo.lr1, "critico_95": jo.cvt[:, 1]})
    johansen["rejeita"] = johansen.traco > johansen.critico_95
    return pd.DataFrame(pairs).sort_values("p"), johansen


# --------------------------------------------------------------------------
# 9. Similaridade
# --------------------------------------------------------------------------


def dtw_distance(a: np.ndarray, b: np.ndarray, window: int = 48) -> float:
    """DTW com banda de Sakoe-Chiba (`window` passos), séries padronizadas."""
    a = (a - a.mean()) / (a.std() or 1)
    b = (b - b.mean()) / (b.std() or 1)
    n, m = len(a), len(b)
    d = np.full((n + 1, m + 1), np.inf)
    d[0, 0] = 0
    for i in range(1, n + 1):
        lo, hi = max(1, i - window), min(m, i + window)
        for j in range(lo, hi + 1):
            c = abs(a[i - 1] - b[j - 1])
            d[i, j] = c + min(d[i - 1, j], d[i, j - 1], d[i - 1, j - 1])
    return float(d[n, m] / (n + m))


def dtw_matrix(df: pd.DataFrame, window: int = 48) -> pd.DataFrame:
    """Matriz de distância DTW entre colunas (use com scipy linkage)."""
    cols = list(df)
    out = pd.DataFrame(0.0, index=cols, columns=cols)
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            out.loc[a, b] = out.loc[b, a] = dtw_distance(
                df[a].to_numpy(float), df[b].to_numpy(float), window)
    return out


# --------------------------------------------------------------------------
# 10-12. Identificação, física e simulação livre
# --------------------------------------------------------------------------


def arx_poles(df: pd.DataFrame, inputs: Sequence[str], outputs: Sequence[str],
              na: int = 2, nb: int = 2) -> pd.DataFrame:
    """ARX(na, nb) por par entrada→saída, por mínimos quadrados: RMSE de 1
    passo, polos, estabilidade e constante de tempo do polo dominante."""
    rows = []
    for u_col in inputs:
        for y_col in outputs:
            y, u = df[y_col].to_numpy(float), df[u_col].to_numpy(float)
            k0 = max(na, nb)
            X = np.column_stack(
                [y[k0 - i: len(y) - i] for i in range(1, na + 1)]
                + [u[k0 - i: len(u) - i] for i in range(0, nb)]
                + [np.ones(len(y) - k0)])
            t = y[k0:]
            theta, *_ = np.linalg.lstsq(X, t, rcond=None)
            poles = np.roots(np.r_[1, -theta[:na]])
            dom = np.max(np.abs(poles))
            rows.append({
                "entrada": u_col, "saida": y_col,
                "rmse": float(np.sqrt(np.mean((t - X @ theta) ** 2))),
                "polos": np.round(np.abs(poles), 3).tolist(),
                "estavel": bool(dom < 1),
                "tau_h": float(-1 / np.log(dom)) if 0 < dom < 1 else np.inf,
            })
    return pd.DataFrame(rows).sort_values("rmse")


def mass_balance_fit(level: np.ndarray, q_in: np.ndarray, q_out: np.ndarray,
                     bad: np.ndarray | None = None, intercept: bool = True) -> dict:
    """Δnível[k] = a·½(q[k] + q[k-1]) (+ b), q = entrada − saída (trapézio).

    `a` em m por (l/s·h): área ≈ 3,6/a m² com vazões em l/s e nível em m.
    """
    q = np.asarray(q_in, float) - np.asarray(q_out, float)
    dy = np.diff(level)
    qt = 0.5 * (q[1:] + q[:-1])
    m = np.ones(len(dy), bool) if bad is None else ~(bad[1:] | bad[:-1])
    X = np.column_stack([qt[m], np.ones(m.sum())]) if intercept else qt[m, None]
    theta, *_ = np.linalg.lstsq(X, dy[m], rcond=None)
    pred = X @ theta
    return {"a": float(theta[0]), "b": float(theta[1]) if intercept else 0.0,
            "area_m2": float(3.6 / theta[0]) if theta[0] else np.inf,
            "r2": r2(dy[m], pred)}


def free_run(level0: float, q: np.ndarray, a: float, b: float = 0.0,
             leak: float = 0.0) -> np.ndarray:
    """Simulação livre do nível só pelas entradas (sem realimentar a medida).

    y[k] = y[k-1] + a·½(q[k] + q[k-1]) + b − leak·y[k-1]. Com leak = 0 é um
    integrador puro, que costuma divergir; leak > 0 (fuga) estabiliza e
    indica um fluxo não instrumentado.
    """
    y = np.empty(len(q))
    y[0] = level0
    for k in range(1, len(q)):
        y[k] = y[k - 1] + a * 0.5 * (q[k] + q[k - 1]) + b - leak * y[k - 1]
    return y


if __name__ == "__main__":
    # Autoteste com um "reservatório" sintético: a saída segue a entrada com
    # 3 h de atraso, e o nível integra o desbalanço (área de 1.200 m²).
    rng = np.random.default_rng(0)
    n = 24 * 60
    t = np.arange(n)
    q_in = 60 + 20 * np.sin(2 * np.pi * t / 24) + rng.normal(0, 3, n)
    q_out = 0.8 * np.r_[np.full(3, 60.0), q_in[:-3]] + 12 + rng.normal(0, 2, n)
    q = q_in - q_out
    level = 2.4 + np.cumsum(3.0e-3 * 0.5 * (q + np.r_[q[0], q[:-1]]))
    df = pd.DataFrame({"q_in": q_in, "q_out": q_out, "nivel": level})
    df.loc[100:105, "nivel"] = 0.0  # falha
    fl = quality_flags(df, {"nivel": (1.0, None)}, {"nivel": 0.3})
    print("falhas marcadas:", int(fl.qualquer.sum()), "(6 + guarda)")
    clean = df.copy()
    clean.loc[fl.qualquer, "nivel"] = np.nan
    clean["nivel"] = clean["nivel"].interpolate()
    mb = mass_balance_fit(clean.nivel.to_numpy(), q_in, q_out, fl.qualquer.to_numpy())
    print("balanço: a=%.2e área=%.0f m² R²=%.3f (esperado área=1200)"
          % (mb["a"], mb["area_m2"], mb["r2"]))
    sim = free_run(2.4, q, mb["a"], mb["b"])
    print("simulação livre, R²: %.3f" % r2(level, sim))
    print(naive_baselines(clean, ["nivel", "q_out"]).round(3).to_string())
    print(welch_peaks(clean[["q_in", "q_out"]]).to_string())
    print(coherence_table(clean, ["q_in"], ["q_out"]).round(2).to_string())
    _, _, peak = prewhitened_ccf(q_in, q_out, ar_order=24)
    print("pico da ccf pré-branqueada (esperado 3):", peak)
    print(granger_pairwise(clean[["q_in", "q_out"]], 6).round(4).to_string())
    print(granger_var(clean[["q_in", "q_out"]], 6).round(4).to_string())
    pairs, jo = cointegration(clean[["q_in", "q_out"]])
    print(pairs.round(4).to_string(), jo.round(1).to_string(), sep="\n")
    print(stationarity(clean[["q_in", "nivel"]]).round(4).to_string())
    print(band_variance(clean, ["q_in", "nivel"]).round(1).to_string())
    print("à trous causal (deve ser 0):",
          causality_check(lambda x: atrous_haar(x, 3)[:, 0], q_in, 500))
    print("soma das bandas = sinal:",
          np.allclose(atrous_haar(q_in, 4).sum(1), q_in))
    print(dtw_matrix(clean.iloc[:300], 24).round(2).to_string())
    print(arx_poles(clean, ["q_in"], ["q_out"]).to_string())
