"""
analysis/phase2_statistical_analysis.py
FASE 2: Análise Estatística e Identificação de Padrões

Fluxo:
1. Carregar PDFs dos 3 corpora
2. Extrair métricas globais
3. Análise estatística (Kruskal-Wallis + Mann-Whitney U)
4. Análise de inconsistência interna (Sliding Windows)
5. Exportar resultados em CSV
"""
import sys
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict

# Adicionar projeto ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipeline.loader import CorpusLoader, Document
from pipeline.preprocessor import TextPreprocessor
from pipeline.extractor import MetricsExtractor
from pipeline.statistics import StatisticalAnalyzer
from pipeline.sliding import SlidingWindowAnalyzer
from utils.config import Config
from utils.logger import get_logger

log = get_logger("MICA.phase2")


class Phase2Analysis:
    """Orquestra a análise estatística completa dos 3 corpora."""

    def __init__(self, output_dir: Path = Path("./output_analysis")):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.cfg = Config()

    def run_full_analysis(self, pdf_root: Path = Path("./arxiv_quantum_computing_pdfs")):
        """
        Executa a análise completa nos PDFs.
        
        Estrutura esperada:
            pdf_root/
            ├── arxiv_pdfs_2019-2023/    (Corpus A - Human)
            ├── arxiv_pdfs_2024-2026/    (Corpus B - IA)
            └── corpus_c_50_docs/        (Corpus C - Híbrido)
        """
        log.info("=" * 70)
        log.info("  FASE 2: ANÁLISE ESTATÍSTICA E IDENTIFICAÇÃO DE PADRÕES")
        log.info("=" * 70)

        # Mapeamento de diretórios aos corpora
        corpus_dirs = {
            "A": pdf_root / "arxiv_pdfs_2019-2023",
            "B": pdf_root / "arxiv_pdfs_2024-2026",
            "C": pdf_root / "corpus_c_50_docs",
        }

        # 1. Carregar e preprocessar documentos
        log.info("\n[PASSO 0] Carregando e pré-processando documentos...")
        documents = self._load_all_documents(corpus_dirs)
        documents = self._preprocess_documents(documents)
        
        if not documents:
            log.error("Nenhum documento carregado!")
            return

        log.info(f"  Total de documentos válidos: {len(documents)}")

        # 2. Extrair métricas globais
        log.info("\n[PASSO 1] Extraindo métricas globais...")
        df_metrics = self._extract_metrics(documents)
        
        # Salvar CSV de métricas
        self._save_metrics_csv(df_metrics)

        # 3. Análise estatística comparativa
        log.info("\n[PASSO 2] Análise comparativa global (Kruskal-Wallis + Mann-Whitney)...")
        stats_results = self._statistical_analysis(df_metrics)

        # 4. Análise de inconsistência (Sliding Windows)
        log.info("\n[PASSO 3] Análise de inconsistência interna (Corpus C)...")
        df_sliding, hybrid_flags = self._sliding_window_analysis(documents)
        
        # Salvar resultados de sliding windows
        if not df_sliding.empty:
            df_sliding.to_csv(self.output_dir / "sliding_windows_metrics.csv", index=False)
            log.info(f"  Sliding windows salvo: {self.output_dir / 'sliding_windows_metrics.csv'}")

        # 5. Gerar relatório
        self._generate_report(df_metrics, stats_results, df_sliding)

        log.info("\n" + "=" * 70)
        log.info(f"  ✓ Análise concluída! Resultados em: {self.output_dir.resolve()}")
        log.info("=" * 70)

    def _load_all_documents(self, corpus_dirs: Dict[str, Path]) -> List[Document]:
        """Carrega PDFs de todos os corpora."""
        documents = []
        loader = CorpusLoader(self.cfg)

        for label, folder in corpus_dirs.items():
            if not folder.exists():
                log.warning(f"  ⚠ Pasta do Corpus {label} não encontrada: {folder}")
                continue

            log.info(f"\n  Carregando Corpus {label} de: {folder}")
            corpus_docs = loader._load_corpus(label, folder)
            log.info(f"    ✓ {len(corpus_docs)} documentos carregados")
            documents.extend(corpus_docs)

        return documents

    def _preprocess_documents(self, documents: List[Document]) -> List[Document]:
        """Pré-processa todos os documentos."""
        preprocessor = TextPreprocessor(self.cfg)
        valid_docs = preprocessor.process_all(documents)
        log.info(f"  Documentos válidos após pré-processamento: {len(valid_docs)}/{len(documents)}")
        return valid_docs

    def _extract_metrics(self, documents: List[Document]) -> pd.DataFrame:
        """Extrai métricas de todos os documentos."""
        extractor = MetricsExtractor(self.cfg)
        df = extractor.extract_all(documents)

        # Análise descritiva por corpus
        log.info("\n  Distribuição por corpus:")
        for corpus in sorted(df["corpus"].unique()):
            count = len(df[df["corpus"] == corpus])
            log.info(f"    Corpus {corpus}: {count} documentos")

        return df

    def _save_metrics_csv(self, df: pd.DataFrame):
        """Salva métricas em CSV."""
        csv_path = self.output_dir / "metrics_all_corpora.csv"
        df.to_csv(csv_path, index=False)
        log.info(f"  Métricas salvas em: {csv_path}")

    def _statistical_analysis(self, df: pd.DataFrame) -> Dict:
        """Executa testes estatísticos."""
        analyzer = StatisticalAnalyzer(self.cfg)
        results = analyzer.run(df)
        
        # Salvar resultados em JSON
        import json
        json_path = self.output_dir / "statistical_results.json"
        
        # Converter DataFrame a dict para serialização JSON
        results_serializable = {}
        for key, value in results.items():
            if isinstance(value, pd.DataFrame):
                results_serializable[key] = value.to_dict(orient="records")
            else:
                results_serializable[key] = value

        with open(json_path, "w") as f:
            json.dump(results_serializable, f, indent=2, default=str)

        log.info(f"  Resultados estatísticos salvos em: {json_path}")
        return results

    def _sliding_window_analysis(self, documents: List[Document]) -> tuple:
        """Executa análise de janelas deslizantes."""
        analyzer = SlidingWindowAnalyzer(self.cfg)
        df_sliding, hybrid_flags = analyzer.analyze(documents)
        
        # Salvar flags
        import json
        flags_path = self.output_dir / "hybrid_classification_flags.json"
        with open(flags_path, "w") as f:
            json.dump(hybrid_flags, f, indent=2, default=str)

        log.info(f"  Flags de hibridade salvos em: {flags_path}")

        if not df_sliding.empty:
            log.info(f"  {len(hybrid_flags)} documentos analisados")
            n_hybrid = sum(1 for v in hybrid_flags.values() if v["is_hybrid"])
            log.info(f"  Documentos classificados como híbridos: {n_hybrid}/{len(hybrid_flags)}")

        return df_sliding, hybrid_flags

    def _generate_report(self, df_metrics: pd.DataFrame, stats: Dict, df_sliding: pd.DataFrame):
        """Gera relatório resumido."""
        report_path = self.output_dir / "ANALISE_PHASE2.txt"

        with open(report_path, "w", encoding="utf-8") as f:
            f.write("=" * 70 + "\n")
            f.write("FASE 2: ANÁLISE ESTATÍSTICA E IDENTIFICAÇÃO DE PADRÕES\n")
            f.write("=" * 70 + "\n\n")

            # 1. Estatísticas descritivas
            f.write("1. ESTATÍSTICAS DESCRITIVAS POR CORPUS\n")
            f.write("-" * 70 + "\n")
            
            for corpus in sorted(df_metrics["corpus"].unique()):
                subset = df_metrics[df_metrics["corpus"] == corpus]
                f.write(f"\nCorpus {corpus}: {len(subset)} documentos\n")
                f.write(f"  MTLD (média ± std):         {subset['mtld'].mean():.2f} ± {subset['mtld'].std():.2f}\n")
                f.write(f"  Flesch-Kincaid Grade:      {subset['flesch_kincaid_grade'].mean():.2f} ± {subset['flesch_kincaid_grade'].std():.2f}\n")
                f.write(f"  Sentença (média):          {subset['avg_sentence_len'].mean():.2f} palavras\n")
                f.write(f"  Conectivos/100w:           {subset['connective_density'].mean():.2f}\n")
                f.write(f"  Subjetividade (média):     {subset['sentiment_subjectivity'].mean():.3f}\n")
                f.write(f"  TTR (média):               {subset['type_token_ratio'].mean():.3f}\n")

            # 2. Resultados estatísticos
            f.write("\n\n2. TESTES ESTATÍSTICOS\n")
            f.write("-" * 70 + "\n")
            
            if "_kruskal_summary" in stats and isinstance(stats["_kruskal_summary"], pd.DataFrame):
                kw_df = stats["_kruskal_summary"]
                if not kw_df.empty:
                    f.write("\nKruskal-Wallis H-test (A vs B vs C):\n")
                    for _, row in kw_df.iterrows():
                        sig = "✓ SIGNIFICATIVO" if row["significant"] else "  não signif."
                        f.write(f"  {row['metric']:30s}: H={row['H_stat']:7.3f}, p={row['p_value']:.4f} {sig}\n")

            # 3. Incidência de hibridade
            f.write("\n\n3. ANÁLISE DE INCONSISTÊNCIA INTERNA\n")
            f.write("-" * 70 + "\n")
            if not df_sliding.empty:
                f.write(f"Documentos analisados com Sliding Windows: {len(df_sliding.groupby('doc_id'))}\n")

        log.info(f"Relatório salvo em: {report_path}")


def main():
    """Ponto de entrada."""
    analysis = Phase2Analysis(output_dir=Path("./output_analysis"))
    
    # Usar PDFs já disponíveis
    pdf_root = Path("./arxiv_quantum_computing_pdfs")
    
    if not pdf_root.exists():
        log.error(f"Pasta de PDFs não encontrada: {pdf_root}")
        return
    
    analysis.run_full_analysis(pdf_root)


if __name__ == "__main__":
    main()
