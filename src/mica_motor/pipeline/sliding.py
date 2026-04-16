"""
pipeline/sliding.py
PASSO 3 — Análise de Inconsistência Interna (Janelas Deslizantes).
"""
from __future__ import annotations
from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from tqdm import tqdm

from pipeline.loader import Document
from pipeline.extractor import MetricsExtractor
from utils.config import Config
from utils.logger import get_logger

log = get_logger("MICA.sliding")


class SlidingWindowAnalyzer:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.extractor = MetricsExtractor(cfg)
        self.out_dir = cfg.output_dir / "sliding_windows"
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def analyze(self, docs: List[Document]) -> Tuple[pd.DataFrame, Dict]:
        corpus_c = [d for d in docs if d.corpus == "Hybrid"]
        
        # Se nenhum "Hybrid" foi encontrado, use o menor cluster como proxy
        if not corpus_c:
            log.warning("Nenhum documento 'Hybrid' encontrado para análise de janelas deslizantes.")
            # Usa todos os documentos e marca como análise em progresso
            corpus_c = docs
        
        if not corpus_c:
            log.warning("Nenhum documento encontrado.")
            return pd.DataFrame(), {}

        ref_a = self._corpus_ref(docs, "Human")
        ref_b = self._corpus_ref(docs, "AI")

        all_rows, hybrid_flags = [], {}

        for doc in tqdm(corpus_c, desc="Janelas deslizantes", unit="doc"):
            rows, is_hybrid = self._analyze_document(doc, ref_a, ref_b)
            all_rows.extend(rows)
            hybrid_flags[doc.doc_id] = {
                "filename":  doc.filename,
                "is_hybrid": is_hybrid,
                "n_windows": len(rows),
                "mtld_std":  round(np.std([r["mtld"] for r in rows]), 4) if rows else 0,
                "subj_std":  round(np.std([r["subjectivity"] for r in rows]), 4) if rows else 0,
            }
            status = "HIBRIDO" if is_hybrid else "uniforme"
            log.info("  %s (%s): %s", doc.doc_id, doc.filename[:40], status)

        df = pd.DataFrame(all_rows)
        n_hyb = sum(1 for v in hybrid_flags.values() if v["is_hybrid"])
        if len(corpus_c) > 0:
            log.info("  Corpus analisado: %d/%d documentos classificados como hibridos", n_hyb, len(corpus_c))
        return df, hybrid_flags

    def _corpus_ref(self, docs: List[Document], label: str) -> Dict:
        subset = [d for d in docs if d.corpus == label]
        if not subset:
            # Se não encontra o label exato, usa corpus parcial como fallback
            return {"mtld_mean": 50, "mtld_std": 10, "subj_mean": 0.3, "subj_std": 0.1}
        mtlds = [self.extractor._calc_mtld(d.tokens) for d in subset]
        subjs = [self.extractor._sentiment(d.clean_text)[1] for d in subset]
        return {
            "mtld_mean": float(np.mean(mtlds)) if mtlds else 50,
            "mtld_std":  max(float(np.std(mtlds)), 0.01) if mtlds else 10,
            "subj_mean": float(np.mean(subjs)) if subjs else 0.3,
            "subj_std":  max(float(np.std(subjs)), 0.01) if subjs else 0.1,
        }

    def _analyze_document(self, doc: Document, ref_a: Dict, ref_b: Dict):
        words = doc.tokens
        W, S  = self.cfg.window_size, self.cfg.window_step
        rows  = []

        for start in range(0, max(1, len(words) - W + 1), S):
            win_tokens = words[start: start + W]
            if len(win_tokens) < 20:
                break
            win_text = " ".join(win_tokens)
            mtld = self.extractor._calc_mtld(win_tokens)
            _, subj = self.extractor._sentiment(win_text)
            ttr  = self.extractor._ttr(win_tokens)
            rows.append({
                "doc_id":       doc.doc_id,
                "corpus":       doc.corpus,
                "window_start": start,
                "window_end":   start + len(win_tokens),
                "mtld":         mtld,
                "subjectivity": subj,
                "ttr":          ttr,
                "word_pos":     start + len(win_tokens) // 2,
            })

        is_hybrid = self._classify_hybrid(rows, ref_a, ref_b)
        return rows, is_hybrid

    def _classify_hybrid(self, rows: List[Dict], ref_a: Dict, ref_b: Dict) -> bool:
        if len(rows) < 3:
            return False
        mtlds = np.array([r["mtld"] for r in rows])
        subjs = np.array([r["subjectivity"] for r in rows])
        mtld_cv = np.std(mtlds) / (np.mean(mtlds) + 1e-9)
        subj_cv = np.std(subjs) / (np.mean(subjs) + 1e-9)
        zone_a, zone_b = ref_a["mtld_mean"], ref_b["mtld_mean"]
        alternates = False
        if abs(zone_a - zone_b) > 5:
            mid = (zone_a + zone_b) / 2
            crosses = sum(1 for i in range(1, len(mtlds))
                          if (mtlds[i-1] < mid) != (mtlds[i] < mid))
            alternates = crosses >= 2
        return (mtld_cv > 0.25) or (subj_cv > 0.4) or alternates

    def plot_all(self, df: pd.DataFrame, hybrid_flags: Dict):
        if df.empty:
            return
        for doc_id, info in hybrid_flags.items():
            sub = df[df["doc_id"] == doc_id]
            if sub.empty:
                continue
            self._plot_document(doc_id, sub, info)
        log.info("  Graficos salvos em: %s", self.out_dir)

    def _plot_document(self, doc_id: str, df: pd.DataFrame, info: Dict):
        fig = plt.figure(figsize=(12, 7))
        fig.patch.set_facecolor("#07090c")
        gs = gridspec.GridSpec(2, 1, hspace=0.45, top=0.86, bottom=0.10, left=0.08, right=0.96)

        BG   = "#0d1117"
        GRID = "#1c2830"
        C_MTLD = "#1ec89a"
        C_SUBJ = "#9b7fe8"
        C_TTR  = "#e8a82a"

        x = df["word_pos"].values

        ax1 = fig.add_subplot(gs[0])
        ax1.set_facecolor(BG)
        ax1.plot(x, df["mtld"].values, color=C_MTLD, lw=2, label="MTLD")
        ax1.fill_between(x, df["mtld"].values, alpha=0.15, color=C_MTLD)
        ax1.set_ylabel("MTLD", color=C_MTLD, fontsize=10)
        ax1.tick_params(colors="#5a7080")
        ax1.spines[:].set_color(GRID)
        ax1.set_title("MTLD por janela deslizante", color="#dde6ed", fontsize=10, pad=6)
        ax1.grid(color=GRID, linestyle="--", linewidth=0.5, alpha=0.7)
        ax1.legend(facecolor=BG, edgecolor=GRID, labelcolor="#dde6ed", fontsize=9)

        ax2 = fig.add_subplot(gs[1])
        ax2.set_facecolor(BG)
        ax2.plot(x, df["subjectivity"].values, color=C_SUBJ, lw=2, label="Subjetividade")
        ax2.fill_between(x, df["subjectivity"].values, alpha=0.15, color=C_SUBJ)
        ax2r = ax2.twinx()
        ax2r.plot(x, df["ttr"].values, color=C_TTR, lw=1.5, linestyle="--", label="TTR")
        ax2.set_ylabel("Subjetividade", color=C_SUBJ, fontsize=10)
        ax2r.set_ylabel("TTR", color=C_TTR, fontsize=10)
        ax2.set_xlabel("Posicao no documento (palavras)", color="#5a7080", fontsize=9)
        ax2.tick_params(colors="#5a7080")
        ax2r.tick_params(colors=C_TTR)
        ax2.spines[:].set_color(GRID)
        ax2r.spines[:].set_color(GRID)
        ax2.set_title("Subjetividade e TTR por janela", color="#dde6ed", fontsize=10, pad=6)
        ax2.grid(color=GRID, linestyle="--", linewidth=0.5, alpha=0.7)

        lines2, labels2 = ax2.get_legend_handles_labels()
        lines3, labels3 = ax2r.get_legend_handles_labels()
        ax2.legend(lines2 + lines3, labels2 + labels3,
                   facecolor=BG, edgecolor=GRID, labelcolor="#dde6ed", fontsize=9)

        hybrid_label = "PROVAVELMENTE HIBRIDO" if info["is_hybrid"] else "Uniforme"
        title_color  = "#e8622a" if info["is_hybrid"] else "#1ec89a"
        suptitle = (
            "MICA - Janelas Deslizantes | " + doc_id + "  [" + hybrid_label + "]\n" +
            info["filename"][:55] + "  |  " +
            "std(MTLD)=" + str(info["mtld_std"]) + "  std(subj)=" + str(info["subj_std"])
        )
        fig.suptitle(suptitle, color=title_color, fontsize=10, fontweight="bold")

        out_path = self.out_dir / (doc_id + "_sliding.png")
        plt.savefig(str(out_path), dpi=130, bbox_inches="tight", facecolor=fig.get_facecolor())
        plt.close(fig)
