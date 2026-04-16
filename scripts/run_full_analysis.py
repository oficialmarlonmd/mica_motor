"""
run_full_analysis.py
Script principal para executar FASE 2 completa e gerar modelo de padrões lexicais.

Uso:
    python -m scripts.run_full_analysis
    ou
    mica-analyze  (após pip install -e .)
"""
import sys
from pathlib import Path

# Adicionar src ao path para permitir importações relativas
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from mica_motor.analysis.phase2_statistical_analysis import Phase2Analysis
from mica_motor.analysis.lexical_pattern_model import LexicalPatternModel
from mica_motor.utils.logger import get_logger
import pandas as pd

log = get_logger("MICA.run_full_analysis")


def main():
    """Executa análise completa."""
    
    log.info("\n" + "=" * 80)
    log.info("║" + " " * 78 + "║")
    log.info("║" + "MICA — Motor de Análise Linguística de Corpora".center(78) + "║")
    log.info("║" + "FASE 2: ANÁLISE ESTATÍSTICA E IDENTIFICAÇÃO DE PADRÕES".center(78) + "║")
    log.info("║" + " " * 78 + "║")
    log.info("=" * 80)

    output_dir = Path("./output_analysis")
    output_dir.mkdir(parents=True, exist_ok=True)

    # ========== PASSO 1: Análise Estatística ==========
    log.info("\n[ETAPA 1/2] Executando análise estatística...")
    analysis = Phase2Analysis(output_dir=output_dir)
    pdf_root = Path("./arxiv_quantum_computing_pdfs")
    
    if not pdf_root.exists():
        log.error(f"✗ Pasta de PDFs não encontrada: {pdf_root}")
        log.info("  Estrutura esperada:")
        log.info("    ./arxiv_quantum_computing_pdfs/")
        log.info("      ├── arxiv_pdfs_2019-2023/   (Corpus A)")
        log.info("      ├── arxiv_pdfs_2024-2026/   (Corpus B)")
        log.info("      └── corpus_c_50_docs/       (Corpus C)")
        return False

    try:
        analysis.run_full_analysis(pdf_root)
        log.info("✓ Análise estatística concluída")
    except Exception as e:
        log.error(f"✗ Erro na análise estatística: {e}")
        import traceback
        traceback.print_exc()
        return False

    # ========== PASSO 2: Modelo de Padrões Lexicais ==========
    log.info("\n[ETAPA 2/2] Treinando modelo de padrões lexicais...")
    
    metrics_csv = output_dir / "metrics_all_corpora.csv"
    if not metrics_csv.exists():
        log.error(f"✗ Arquivo de métricas não encontrado: {metrics_csv}")
        return False

    try:
        df_metrics = pd.read_csv(metrics_csv)
        log.info(f"  Carregadas métricas de {len(df_metrics)} documentos")

        # Treinar modelo
        model = LexicalPatternModel()
        model.train(df_metrics)

        # Análise de padrões
        df_analysis = model.analyze_patterns(df_metrics)
        model.export_analysis(df_analysis, output_dir / "lexical_pattern_analysis.csv")

        # Sumário
        summary = model.get_signature_summary(df_metrics)
        
        log.info("✓ Modelo de padrões lexicais treinado")

    except Exception as e:
        log.error(f"✗ Erro no treinamento do modelo: {e}")
        import traceback
        traceback.print_exc()
        return False

    # ========== GERAÇÃO DE RELATÓRIO FINAL ==========
    log.info("\n" + "=" * 80)
    log.info("RELATÓRIO EXECUTIVO")
    log.info("=" * 80)

    if os.path.exists(output_dir / "ANALISE_PHASE2.txt"):
        with open(output_dir / "ANALISE_PHASE2.txt", "r", encoding="utf-8") as f:
            content = f.read()
            print("\n" + content)

    log.info("\n" + "=" * 80)
    log.info("ARQUIVOS GERADOS:")
    log.info("=" * 80)
    
    files_generated = [
        ("metrics_all_corpora.csv", "Métricas de todos os documentos (3 corpora)"),
        ("statistical_results.json", "Resultados dos testes de Kruskal-Wallis e Mann-Whitney"),
        ("sliding_windows_metrics.csv", "Análise de janelas deslizantes (Corpus C)"),
        ("hybrid_classification_flags.json", "Flags de classificação híbrida"),
        ("lexical_pattern_analysis.csv", "Análise de padrões lexicais completa"),
        ("ANALISE_PHASE2.txt", "Relatório resumido em texto"),
    ]

    for filename, description in files_generated:
        filepath = output_dir / filename
        if filepath.exists():
            size_kb = filepath.stat().st_size / 1024
            log.info(f"  ✓ {filename:40s} ({size_kb:8.1f} KB) — {description}")
        else:
            log.info(f"  ✗ {filename:40s} (NÃO GERADO)")

    log.info("\n" + "=" * 80)
    log.info(f"Todos os resultados estão em: {output_dir.resolve()}")
    log.info("=" * 80 + "\n")

    return True


import os
if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
