"""
pipeline/statistics.py
PASSO 2 — Análise Comparativa Global.

Fluxo:
  1. Kruskal-Wallis (A vs B vs C) para cada métrica
  2. Se p < alpha → Mann-Whitney U (par a par) com correção Holm-Bonferroni
  3. Retorna DataFrame de resultados e imprime tabela resumo
"""
from __future__ import annotations
from typing import Dict, List, Tuple
import pandas as pd
import numpy as np
from scipy import stats
from utils.config import Config
from utils.logger import get_logger

log = get_logger("MICA.statistics")


class StatisticalAnalyzer:
    def __init__(self, cfg: Config):
        self.cfg = cfg

    def run(self, df: pd.DataFrame) -> Dict:
        results = {}
        corpora = sorted(df["corpus"].unique())

        log.info("  Kruskal-Wallis H-test (A vs B vs C):")
        kw_rows = []

        # Se temos menos de 2 grupos, não podemos fazer teste estatístico
        if len(corpora) < 2:
            log.warning(f"  ⚠ Apenas {len(corpora)} grupo(s) encontrado(s). Teste estatístico requer ≥2 grupos.")
            log.warning(f"    Grupos: {corpora}")
            results["_kruskal_summary"] = pd.DataFrame(kw_rows)
            results["_descriptive"]     = self._descriptive(df, corpora)
            self._print_descriptive(results["_descriptive"])
            return results

        for col in self.cfg.metric_cols:
            if col not in df.columns:
                continue
            groups = [df.loc[df["corpus"] == c, col].dropna().values for c in corpora]
            if any(len(g) < 2 for g in groups):
                continue

            h_stat, p_val = stats.kruskal(*groups)
            significant = p_val < self.cfg.alpha
            kw_rows.append({
                "metric": col, "H_stat": round(h_stat, 4),
                "p_value": round(p_val, 6), "significant": significant,
            })
            marker = "✓ SIGNIFICATIVO" if significant else "  não signif."
            log.info(f"    {col:35s} H={h_stat:7.3f}  p={p_val:.4f}  {marker}")

            # Mann-Whitney par a par com Holm-Bonferroni
            if significant:
                mw = self._mann_whitney_holm(df, col, corpora)
                results[col] = {"kruskal": {"H": h_stat, "p": p_val}, "mann_whitney": mw}
            else:
                results[col] = {"kruskal": {"H": h_stat, "p": p_val}, "mann_whitney": {}}

        df_kw = pd.DataFrame(kw_rows)
        results["_kruskal_summary"] = df_kw
        results["_descriptive"]     = self._descriptive(df, corpora)

        self._print_descriptive(results["_descriptive"])
        return results

    def _mann_whitney_holm(self, df: pd.DataFrame, col: str, corpora: List[str]) -> Dict:
        """Mann-Whitney U com correção Holm-Bonferroni."""
        pairs = [(corpora[i], corpora[j])
                 for i in range(len(corpora)) for j in range(i+1, len(corpora))]
        raw = {}
        for a, b in pairs:
            ga = df.loc[df["corpus"] == a, col].dropna().values
            gb = df.loc[df["corpus"] == b, col].dropna().values
            if len(ga) < 2 or len(gb) < 2:
                continue
            u, p = stats.mannwhitneyu(ga, gb, alternative="two-sided")
            raw[f"{a}_vs_{b}"] = {"U": round(u, 2), "p_raw": round(p, 6)}

        # Correção Holm-Bonferroni
        if not raw:
            return raw
        keys  = list(raw.keys())
        pvals = [raw[k]["p_raw"] for k in keys]
        adj   = self._holm_bonferroni(pvals)
        for k, p_adj in zip(keys, adj):
            raw[k]["p_adj"]       = round(p_adj, 6)
            raw[k]["significant"] = p_adj < self.cfg.alpha

        log.info(f"      Mann-Whitney ({col}):")
        for k, v in raw.items():
            sig = "✓" if v["significant"] else "✗"
            log.info(f"        {k:12s}  U={v['U']:.1f}  p_adj={v['p_adj']:.4f}  {sig}")
        return raw

    def _holm_bonferroni(self, pvals: List[float]) -> List[float]:
        """Correção Holm-Bonferroni."""
        n = len(pvals)
        order  = sorted(range(n), key=lambda i: pvals[i])
        adj    = [0.0] * n
        for rank, i in enumerate(order):
            adj[i] = min(pvals[i] * (n - rank), 1.0)
        # garante monotonicidade
        for i in range(1, n):
            adj[order[i]] = max(adj[order[i]], adj[order[i-1]])
        return adj

    def _descriptive(self, df: pd.DataFrame, corpora: List[str]) -> pd.DataFrame:
        rows = []
        for c in corpora:
            sub = df[df["corpus"] == c]
            for col in self.cfg.metric_cols:
                if col not in sub.columns:
                    continue
                vals = sub[col].dropna()
                rows.append({
                    "corpus": c, "metric": col,
                    "mean":   round(vals.mean(), 4),
                    "median": round(vals.median(), 4),
                    "std":    round(vals.std(), 4),
                    "min":    round(vals.min(), 4),
                    "max":    round(vals.max(), 4),
                    "n":      len(vals),
                })
        return pd.DataFrame(rows)

    def _print_descriptive(self, df_desc: pd.DataFrame):
        log.info("  Estatisticas descritivas (media +/- dp):")
        for metric in df_desc["metric"].unique():
            sub = df_desc[df_desc["metric"] == metric]
            parts = []
            for _, row in sub.iterrows():
                m = row["mean"]; s = row["std"]
                parts.append("%s: %.3f+/-%.3f" % (row["corpus"], m, s))
            log.info("    %-35s  %s", metric, "  |  ".join(parts))
