"""
pipeline/exporter.py
Exporta dataset CSV, graficos e relatorio HTML.
"""
from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from typing import Dict
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from utils.config import Config
from utils.logger import get_logger

log = get_logger("MICA.exporter")

BG    = "#07090c"
CARD  = "#0d1117"
GRID  = "#1c2830"
TEXT  = "#dde6ed"
MUTED = "#5a7080"
COLORS = {"A": "#1ec89a", "B": "#e8622a", "C": "#9b7fe8"}


class DatasetExporter:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.out = cfg.output_dir
        self.out.mkdir(parents=True, exist_ok=True)

    def export(self, df_metrics, stats, df_sliding, hybrid_flags):
        # CSV principal
        csv_path = self.out / "mica_dataset.csv"
        df_metrics.to_csv(csv_path, index=False, encoding="utf-8")
        log.info("  CSV salvo: %s", csv_path)

        # CSV sliding
        if not df_sliding.empty:
            sl_path = self.out / "mica_sliding_windows.csv"
            df_sliding.to_csv(sl_path, index=False, encoding="utf-8")
            log.info("  CSV sliding salvo: %s", sl_path)

        # JSON estatísticas
        json_path = self.out / "mica_statistics.json"
        self._save_json(stats, json_path)
        log.info("  JSON salvo: %s", json_path)

        # Gráficos
        self._plot_boxplots(df_metrics)
        self._plot_heatmap(df_metrics)

        # HTML
        html_path = self.out / "mica_relatorio.html"
        self._generate_html(df_metrics, stats, hybrid_flags, html_path)
        log.info("  Relatorio HTML salvo: %s", html_path)

    def _save_json(self, stats, path):
        out = {}
        for k, v in stats.items():
            if isinstance(v, pd.DataFrame):
                out[k] = v.to_dict(orient="records")
            else:
                out[k] = v
        with open(path, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2, default=str)

    def _plot_boxplots(self, df):
        metrics = [c for c in self.cfg.metric_cols if c in df.columns]
        n = len(metrics)
        cols = 3
        rows = (n + cols - 1) // cols
        fig, axes = plt.subplots(rows, cols, figsize=(cols * 5, rows * 4))
        fig.patch.set_facecolor(BG)
        axes_flat = axes.flatten() if hasattr(axes, "flatten") else [axes]
        corpora = sorted(df["corpus"].unique())

        for i, metric in enumerate(metrics):
            ax = axes_flat[i]
            ax.set_facecolor(CARD)
            data   = [df.loc[df["corpus"] == c, metric].dropna().values for c in corpora]
            colors = [COLORS.get(c, "#888") for c in corpora]
            bp = ax.boxplot(data, patch_artist=True, notch=False,
                            medianprops=dict(color=TEXT, linewidth=2),
                            whiskerprops=dict(color=MUTED),
                            capprops=dict(color=MUTED),
                            flierprops=dict(marker="o", markerfacecolor=MUTED, markersize=3, alpha=0.5))
            for patch, color in zip(bp["boxes"], colors):
                patch.set_facecolor(color); patch.set_alpha(0.6)
            ax.set_xticks(range(1, len(corpora) + 1))
            ax.set_xticklabels(["Corpus " + c for c in corpora], color=TEXT, fontsize=9)
            ax.set_title(metric, color=TEXT, fontsize=9, pad=5)
            ax.tick_params(colors=MUTED)
            ax.spines[:].set_color(GRID)
            ax.grid(color=GRID, linestyle="--", linewidth=0.5, alpha=0.7)

        for j in range(i + 1, len(axes_flat)):
            axes_flat[j].set_visible(False)

        fig.suptitle("MICA - Distribuicao de Metricas por Corpus",
                     color=TEXT, fontsize=13, fontweight="bold", y=1.01)
        plt.tight_layout()
        path = self.out / "mica_boxplots.png"
        plt.savefig(str(path), dpi=130, bbox_inches="tight", facecolor=BG)
        plt.close(fig)
        log.info("  Boxplots salvos: %s", path)

    def _plot_heatmap(self, df):
        metrics = [c for c in self.cfg.metric_cols if c in df.columns]
        corr = df[metrics].corr()
        fig, ax = plt.subplots(figsize=(10, 8))
        fig.patch.set_facecolor(BG); ax.set_facecolor(CARD)
        cmap = LinearSegmentedColormap.from_list("mica", ["#e8622a", CARD, "#1ec89a"])
        im = ax.imshow(corr.values, cmap=cmap, vmin=-1, vmax=1, aspect="auto")
        cb = plt.colorbar(im, ax=ax); cb.ax.tick_params(colors=MUTED)
        ax.set_xticks(range(len(metrics))); ax.set_yticks(range(len(metrics)))
        ax.set_xticklabels(metrics, rotation=45, ha="right", color=TEXT, fontsize=8)
        ax.set_yticklabels(metrics, color=TEXT, fontsize=8)
        for i in range(len(metrics)):
            for j in range(len(metrics)):
                ax.text(j, i, str(round(corr.values[i,j], 2)),
                        ha="center", va="center", fontsize=7,
                        color=TEXT if abs(corr.values[i,j]) < 0.7 else BG)
        ax.set_title("Correlacao entre Metricas", color=TEXT, fontsize=11, pad=12)
        ax.spines[:].set_color(GRID)
        plt.tight_layout()
        path = self.out / "mica_heatmap.png"
        plt.savefig(str(path), dpi=130, bbox_inches="tight", facecolor=BG)
        plt.close(fig)
        log.info("  Heatmap salvo: %s", path)

    def _generate_html(self, df, stats, hybrid_flags, path):
        ts       = datetime.now().strftime("%d/%m/%Y %H:%M")
        kw_df    = stats.get("_kruskal_summary", pd.DataFrame())
        desc     = stats.get("_descriptive",     pd.DataFrame())
        n_hybrid = sum(1 for v in hybrid_flags.values() if v.get("is_hybrid"))
        n_corpus = {c: len(df[df["corpus"] == c]) for c in sorted(df["corpus"].unique())}
        sig_count = int(kw_df["significant"].sum()) if not kw_df.empty and "significant" in kw_df.columns else 0

        kw_html   = kw_df.to_html(index=False, classes="tbl", border=0) if not kw_df.empty else "<p>Sem dados</p>"
        desc_html = desc.to_html(index=False, classes="tbl", border=0) if not desc.empty else "<p>Sem dados</p>"

        hyb_rows_list = []
        for doc_id, v in hybrid_flags.items():
            cls = "hib" if v.get("is_hybrid") else "uni"
            lbl = "HIBRIDO" if v.get("is_hybrid") else "Uniforme"
            hyb_rows_list.append(
                "<tr><td>" + doc_id + "</td><td>" + v["filename"][:50] + "</td>"
                "<td class='" + cls + "'>" + lbl + "</td>"
                "<td>" + str(v["mtld_std"]) + "</td>"
                "<td>" + str(v["subj_std"]) + "</td></tr>"
            )
        hyb_rows = "\n".join(hyb_rows_list)

        html_parts = [
            "<!DOCTYPE html><html lang=\"pt-BR\">",
            "<head><meta charset=\"UTF-8\">",
            "<title>MICA - Relatorio</title>",
            "<style>",
            ":root{--bg:#07090c;--surface:#0d1117;--card:#111820;",
            "--border:#1c2830;--text:#dde6ed;--muted:#5a7080;",
            "--orange:#e8622a;--teal:#1ec89a;--purple:#9b7fe8;}",
            "*{box-sizing:border-box;margin:0;padding:0;}",
            "body{background:var(--bg);color:var(--text);",
            "font-family:'Segoe UI',system-ui,sans-serif;padding:32px;}",
            "h1{font-size:28px;font-weight:800;color:var(--orange);margin-bottom:4px;}",
            "h2{font-size:16px;font-weight:700;color:var(--text);",
            "margin:28px 0 12px;padding-bottom:8px;border-bottom:1px solid var(--border);}",
            "p{color:var(--muted);font-size:13px;margin-bottom:8px;}",
            ".subtitle{font-size:13px;color:var(--muted);margin-bottom:24px;}",
            ".cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));",
            "gap:12px;margin:16px 0 24px;}",
            ".card{background:var(--card);border:1px solid var(--border);",
            "border-radius:10px;padding:16px;}",
            ".card .num{font-size:32px;font-weight:800;line-height:1;margin-bottom:4px;}",
            ".card .lbl{font-size:10px;color:var(--muted);letter-spacing:.1em;",
            "text-transform:uppercase;}",
            ".tbl{width:100%;border-collapse:collapse;font-size:12px;margin-bottom:20px;}",
            ".tbl th{background:var(--surface);color:var(--muted);text-align:left;",
            "padding:8px 12px;font-size:10px;letter-spacing:.08em;",
            "text-transform:uppercase;border-bottom:1px solid var(--border);}",
            ".tbl td{padding:8px 12px;border-bottom:1px solid var(--card);color:var(--text);}",
            ".tbl tr:hover td{background:var(--card);}",
            ".hib{color:var(--orange);font-weight:700;}",
            ".uni{color:var(--teal);}",
            "img{max-width:100%;border-radius:10px;border:1px solid var(--border);",
            "margin:8px 0 20px;display:block;}",
            "footer{margin-top:48px;padding-top:16px;border-top:1px solid var(--border);",
            "font-size:11px;color:var(--muted);text-align:center;}",
            "</style></head><body>",
            "<h1>MICA - Relatorio de Analise Linguistica</h1>",
            "<p class=\"subtitle\">Mapeamento de Indicadores de Contaminacao em Acervos Digitais &middot; Gerado em " + ts + "</p>",
            "<div class=\"cards\">",
            "  <div class=\"card\"><div class=\"num\" style=\"color:var(--teal)\">" + str(n_corpus.get("A",0)) + "</div><div class=\"lbl\">Corpus A (Humano)</div></div>",
            "  <div class=\"card\"><div class=\"num\" style=\"color:var(--orange)\">" + str(n_corpus.get("B",0)) + "</div><div class=\"lbl\">Corpus B (IA Pura)</div></div>",
            "  <div class=\"card\"><div class=\"num\" style=\"color:var(--purple)\">" + str(n_corpus.get("C",0)) + "</div><div class=\"lbl\">Corpus C (Hibrido)</div></div>",
            "  <div class=\"card\"><div class=\"num\" style=\"color:var(--orange)\">" + str(sig_count) + "</div><div class=\"lbl\">Metricas significativas</div></div>",
            "  <div class=\"card\"><div class=\"num\" style=\"color:var(--purple)\">" + str(n_hybrid) + "</div><div class=\"lbl\">Docs hibridos detectados</div></div>",
            "</div>",
            "<h2>Passo 1 - Estatisticas Descritivas</h2>",
            desc_html,
            "<h2>Passo 2 - Kruskal-Wallis (A vs B vs C)</h2>",
            "<p>Nivel de significancia: alpha = " + str(self.cfg.alpha) + "</p>",
            kw_html,
            "<h2>Distribuicao das Metricas por Corpus</h2>",
            "<img src=\"mica_boxplots.png\" alt=\"Boxplots\">",
            "<h2>Correlacao entre Metricas</h2>",
            "<img src=\"mica_heatmap.png\" alt=\"Heatmap\">",
            "<h2>Passo 3 - Janelas Deslizantes (Corpus C)</h2>",
            "<table class=\"tbl\"><thead>",
            "<tr><th>Doc ID</th><th>Arquivo</th><th>Classificacao</th><th>std MTLD</th><th>std Subj</th></tr>",
            "</thead><tbody>",
            hyb_rows,
            "</tbody></table>",
            "<footer>MICA &middot; Marlon Marques &middot; Paulo Ricardo &middot; " + ts + "</footer>",
            "</body></html>",
        ]
        path.write_text("\n".join(html_parts), encoding="utf-8")
