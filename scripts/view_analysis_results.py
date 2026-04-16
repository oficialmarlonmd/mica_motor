"""
scripts/view_analysis_results.py
Visualiza os resultados da análise FASE 2 de forma clara e interativa.

Uso:
    python scripts/view_analysis_results.py
"""
import sys
from pathlib import Path
import pandas as pd
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import get_logger

log = get_logger("MICA.view_results")


def display_metrics_summary():
    """Exibe resumo das métricas por corpus."""
    csv_path = Path("output_analysis/metrics_all_corpora.csv")
    
    if not csv_path.exists():
        log.error(f"Arquivo não encontrado: {csv_path}")
        return
    
    df = pd.read_csv(csv_path)
    
    print("\n" + "=" * 90)
    print("RESUMO DAS MÉTRICAS POR CORPUS".center(90))
    print("=" * 90)
    
    for corpus in ["A", "B", "C"]:
        subset = df[df["corpus"] == corpus]
        corpus_names = {"A": "Human (arXiv)", "B": "AI/IA", "C": "Híbrido"}
        
        print(f"\n┌─ Corpus {corpus}: {corpus_names[corpus]} ({len(subset)} documentos)")
        print("├")
        
        metrics = [
            ("MTLD", "mtld", "Diversidade Léxical"),
            ("Flesch-Kincaid Grade", "flesch_kincaid_grade", "Nível de Dificuldade"),
            ("Legibilidade (Ease)", "flesch_reading_ease", "Facilidade de Leitura"),
            ("Comp. Sentença (palavras)", "avg_sentence_len", "Tamanho Médio"),
            ("Comp. Parágrafo (palavras)", "avg_paragraph_len", "Tamanho Médio"),
            ("Conectivos (por 100w)", "connective_density", "Densidade"),
            ("Sentimento (Polaridade)", "sentiment_polarity", "Média"),
            ("Subjetividade", "sentiment_subjectivity", "Média"),
            ("TTR (Type-Token Ratio)", "type_token_ratio", "Proporção"),
        ]
        
        for display_name, col, label in metrics:
            if col in subset.columns:
                mean = subset[col].mean()
                std = subset[col].std()
                print(f"├  {display_name:30s} {label:15s}: {mean:8.3f} ± {std:6.3f}")
        
        print("└")


def display_statistical_tests():
    """Exibe resultados dos testes estatísticos."""
    json_path = Path("output_analysis/statistical_results.json")
    
    if not json_path.exists():
        log.error(f"Arquivo não encontrado: {json_path}")
        return
    
    with open(json_path, "r") as f:
        results = json.load(f)
    
    print("\n" + "=" * 90)
    print("TESTES ESTATÍSTICOS: KRUSKAL-WALLIS (A vs B vs C)".center(90))
    print("=" * 90)
    
    if "_kruskal_summary" in results and results["_kruskal_summary"]:
        df_kw = pd.DataFrame(results["_kruskal_summary"])
        print("\n┌─ Significância Estatística (α = 0.05)")
        print("├")
        
        for _, row in df_kw.iterrows():
            sig = "✓ SIG" if row["significant"] else "✗ NÃO"
            metric = row["metric"]
            h_stat = row["H_stat"]
            p_val = row["p_value"]
            
            print(f"├  {metric:35s} H={h_stat:8.3f}  p={p_val:8.6f}  [{sig}]")
        
        print("└")


def display_lexical_patterns():
    """Exibe padrões lexicais identificados."""
    csv_path = Path("output_analysis/lexical_pattern_analysis.csv")
    
    if not csv_path.exists():
        log.error(f"Arquivo não encontrado: {csv_path}")
        return
    
    df = pd.read_csv(csv_path)
    
    print("\n" + "=" * 90)
    print("PADRÕES LEXICAIS IDENTIFICADOS".center(90))
    print("=" * 90)
    
    # Estatísticas de assinaturas por corpus
    print("\n┌─ Assinaturas Lexicais Médias (Derivadas)")
    print("├")
    
    for corpus in ["A", "B", "C"]:
        subset = df[df["corpus"] == corpus]
        corpus_names = {"A": "Human", "B": "AI", "C": "Híbrido"}
        
        ai_sig = subset["ai_signature_score"].mean()
        human_sig = subset["human_signature_score"].mean()
        hybrid_sig = subset["hybrid_signature_score"].mean()
        
        print(f"├  {corpus_names[corpus]:10s}: AI={ai_sig:.3f}  Human={human_sig:.3f}  Hybrid={hybrid_sig:.3f}")
    
    print("└")
    
    # Confiança da classificação
    print("\n┌─ Confiança da Classificação por Corpus")
    print("├")
    
    for corpus in ["A", "B", "C"]:
        subset = df[df["corpus"] == corpus]
        corpus_names = {"A": "Human", "B": "AI", "C": "Híbrido"}
        
        confidence = subset["confidence"].mean()
        n_uncertain = (subset["confidence"] < 0.6).sum()
        
        print(f"├  {corpus_names[corpus]:10s}: Confiança média={confidence:.1%}  Incertos (<60%)={n_uncertain}/{len(subset)}")
    
    print("└")
    
    # Documentos possivelmente híbridos
    hybrid_count = (df["is_possibly_hybrid"]).sum()
    hybrid_pct = (hybrid_count / len(df)) * 100
    
    print(f"\n┌─ Documentos Possivelmente Híbridos")
    print(f"├  {hybrid_count}/{len(df)} ({hybrid_pct:.1f}%)")
    print("└")


def display_hybrid_classification():
    """Exibe resultados da classificação de hibridade por Sliding Windows."""
    json_path = Path("output_analysis/hybrid_classification_flags.json")
    
    if not json_path.exists():
        log.error(f"Arquivo não encontrado: {json_path}")
        return
    
    with open(json_path, "r") as f:
        flags = json.load(f)
    
    print("\n" + "=" * 90)
    print("ANÁLISE DE INCONSISTÊNCIA INTERNA (SLIDING WINDOWS)".center(90))
    print("=" * 90)
    
    hybrid_count = sum(1 for v in flags.values() if v["is_hybrid"])
    
    print(f"\n┌─ Documentos Classificados como Híbridos: {hybrid_count}/{len(flags)}")
    print("├")
    
    # Amostra de documentos híbridos
    hybrid_docs = [(k, v) for k, v in flags.items() if v["is_hybrid"]][:5]
    
    for doc_id, info in hybrid_docs:
        mtld_std = info.get("mtld_std", 0)
        subj_std = info.get("subj_std", 0)
        print(f"├  {doc_id:15s}: MTLD_std={mtld_std:6.3f}  Subj_std={subj_std:6.3f}  ({info['n_windows']} janelas)")
    
    if len(hybrid_docs) < hybrid_count:
        print(f"├  ... e mais {hybrid_count - len(hybrid_docs)} documentos")
    
    print("└")


def main():
    """Exibe relatório completo."""
    
    print("\n" + "╔" + "=" * 88 + "╗")
    print("║" + " MICA — RELATÓRIO DE FASE 2 ".center(88) + "║")
    print("║" + " Análise Estatística e Identificação de Padrões Lexicais ".center(88) + "║")
    print("╚" + "=" * 88 + "╝")
    
    try:
        display_metrics_summary()
        display_statistical_tests()
        display_lexical_patterns()
        display_hybrid_classification()
        
        print("\n" + "=" * 90)
        print("PRÓXIMOS PASSOS".center(90))
        print("=" * 90)
        print("""
1. Revisar os resultados em:
   - output_analysis/metrics_all_corpora.csv (todas as métricas)
   - output_analysis/lexical_pattern_analysis.csv (com predições)
   - output_analysis/ANALISE_PHASE2.txt (relatório estadístico)

2. Validação:
   - Verificar que os padrões encontrados correspondem aos corpora
   - Testar o modelo em novos documentos

3. Refinamento:
   - Ajustar thresholds de classificação se necessário
   - Coletar mais dados para melhorar o treinamento
""")
        
        print("=" * 90)
        print(f"Análise concluída em: {Path('output_analysis').resolve()}")
        print("=" * 90 + "\n")
        
    except Exception as e:
        log.error(f"Erro ao exibir resultados: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
