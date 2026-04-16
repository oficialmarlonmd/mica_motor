"""
analysis/lexical_pattern_model.py
Modelo para identificação de padrões lexicais e assinaturas de autoria.

Baseado nas assinaturas esperadas:
- Corpus A (Human): MTLD baixo (50-70), subjetividade alta, variação natural
- Corpus B (IA): MTLD alto (100+), subjetividade baixa, muito uniforme
- Corpus C (Híbrido): MTLD instável, subjetividade variável, alternância
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Tuple
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

from utils.logger import get_logger

log = get_logger("MICA.lexical_pattern_model")


class LexicalPatternModel:
    """
    Modelo que identifica padrões lexicais e classifica documentos
    como Human, AI, ou Hybrid baseado em métricas linguísticas.
    """

    def __init__(self):
        self.scaler = StandardScaler()
        self.classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        self.feature_names = None
        self.class_labels = {0: "A_Human", 1: "B_AI", 2: "C_Hybrid"}

    def _compute_lexical_signatures(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula assinaturas lexicais derivadas das métricas brutas.
        
        Novas features:
        - mtld_to_subj_ratio: MTLD / (subjetividade + 0.1) → AI tem ratio alto
        - sentence_variability: std de sentence_len → Human tem variação alta
        - connective_consistency: baixo std em conectivos → AI é consistente
        - flesch_consistency: grau de variação em legibilidade
        """
        df = df.copy()

        # Ratio MTLD / Subjetividade
        df["mtld_subj_ratio"] = df["mtld"] / (df["sentiment_subjectivity"] + 0.1)

        # Variabilidade em conectivos (por partes do texto)
        # Aproximado: usando correlação entre conectivos e outras métricas
        df["connective_to_words_norm"] = df["connective_density"] / (df["word_count"] / 100.0 + 1)

        # Índice de "uniformidade AI"
        # IA: MTLD alto + subj baixa + conectivos baixos
        df["ai_signature_score"] = (
            (df["mtld"] / 150.0) * 0.4
            + (1 - df["sentiment_subjectivity"]) * 0.3
            + (1 - df["connective_density"] / 5.0) * 0.3
        )

        # Índice de "variação Human"
        # Human: MTLD baixo + subj alta + variação
        df["human_signature_score"] = (
            (1 - df["mtld"] / 150.0) * 0.4
            + (df["sentiment_subjectivity"]) * 0.3
            + (df["flesch_kincaid_grade"] / 25.0) * 0.3
        )

        # Índice de "hibridade"
        # Híbrido: alternância entre padrões
        df["hybrid_signature_score"] = np.abs(df["ai_signature_score"] - df["human_signature_score"])

        return df

    def train(self, df_metrics: pd.DataFrame) -> None:
        """
        Treina o modelo usando as métricas e seus rótulos de corpus.
        
        Args:
            df_metrics: DataFrame com colunas 'corpus' contendo rótulos (A, B, C)
        """
        log.info("=" * 70)
        log.info("  TREINAMENTO DO MODELO DE PADRÕES LEXICAIS")
        log.info("=" * 70)

        # Verificar que temos os 3 corpora
        corpora_present = df_metrics["corpus"].unique()
        if len(corpora_present) < 3:
            log.warning(f"  ⚠ Apenas {len(corpora_present)} corpus encontrados: {corpora_present}")

        # Computar assinaturas
        df = self._compute_lexical_signatures(df_metrics)

        # Features para treinamento
        feature_cols = [
            "mtld",
            "flesch_kincaid_grade",
            "avg_sentence_len",
            "avg_paragraph_len",
            "connective_density",
            "sentiment_polarity",
            "sentiment_subjectivity",
            "type_token_ratio",
            "mtld_subj_ratio",
            "connective_to_words_norm",
            "ai_signature_score",
            "human_signature_score",
            "hybrid_signature_score",
        ]

        # Remover colunas que não existem
        feature_cols = [c for c in feature_cols if c in df.columns]
        self.feature_names = feature_cols

        X = df[feature_cols].fillna(0).values
        y = df["corpus"].map({"A": 0, "B": 1, "C": 2}).values

        # Normalizar
        X_scaled = self.scaler.fit_transform(X)

        # Treinar
        self.classifier.fit(X_scaled, y)

        # Avaliar importância de features
        log.info("\n  Importância das Features:")
        for feat, importance in sorted(zip(feature_cols, self.classifier.feature_importances_), 
                                      key=lambda x: x[1], reverse=True):
            log.info(f"    {feat:30s}: {importance:.4f}")

        # Relatório de treinamento (se houver todas as classes)
        if len(np.unique(y)) == 3:
            y_pred = self.classifier.predict(X_scaled)
            log.info("\n  Matriz de Confusão (Treinamento):")
            log.info(classification_report(y, y_pred, 
                                          target_names=["A_Human", "B_AI", "C_Hybrid"]))

    def predict(self, df_metrics: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Classifica documentos como Human (A), AI (B), ou Hybrid (C).
        
        Args:
            df_metrics: DataFrame com métricas
        
        Returns:
            (predictions, probabilities) onde predictions está em [0, 1, 2]
        """
        df = self._compute_lexical_signatures(df_metrics)

        X = df[self.feature_names].fillna(0).values
        X_scaled = self.scaler.transform(X)

        predictions = self.classifier.predict(X_scaled)
        probabilities = self.classifier.predict_proba(X_scaled)

        return predictions, probabilities

    def get_signature_summary(self, df_metrics: pd.DataFrame) -> Dict:
        """
        Retorna um sumário das assinaturas por corpus.
        """
        df = self._compute_lexical_signatures(df_metrics)

        summary = {}
        for corpus in sorted(df["corpus"].unique()):
            subset = df[df["corpus"] == corpus]
            summary[corpus] = {
                "n_docs": len(subset),
                "mtld_mean": float(subset["mtld"].mean()),
                "mtld_std": float(subset["mtld"].std()),
                "subjectivity_mean": float(subset["sentiment_subjectivity"].mean()),
                "subjectivity_std": float(subset["sentiment_subjectivity"].std()),
                "ai_signature_mean": float(subset["ai_signature_score"].mean()),
                "human_signature_mean": float(subset["human_signature_score"].mean()),
                "hybrid_signature_mean": float(subset["hybrid_signature_score"].mean()),
            }

        return summary

    def analyze_patterns(self, df_metrics: pd.DataFrame) -> pd.DataFrame:
        """
        Analisa padrões e retorna dataframe com análise detalhada.
        """
        df = self._compute_lexical_signatures(df_metrics).copy()

        # Adicionar predições
        predictions, probabilities = self.predict(df_metrics)
        df["predicted_class"] = [self.class_labels[p] for p in predictions]
        df["confidence"] = probabilities.max(axis=1)
        df["prob_human"] = probabilities[:, 0]
        df["prob_ai"] = probabilities[:, 1]
        df["prob_hybrid"] = probabilities[:, 2]

        # Flag de hibridade: alta incerteza ou score alto de hybrid
        df["is_possibly_hybrid"] = (df["hybrid_signature_score"] > df["hybrid_signature_score"].quantile(0.75)) | \
                                   (df["confidence"] < 0.6)

        return df

    def export_analysis(self, df_analysis: pd.DataFrame, output_path: Path):
        """Exporta análise para CSV."""
        df_analysis.to_csv(output_path, index=False)
        log.info(f"Análise de padrões exportada para: {output_path}")


def main():
    """Teste do modelo."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))

    # Carregar dados de exemplo
    csv_path = Path("./output_analysis/metrics_all_corpora.csv")
    
    if not csv_path.exists():
        log.error(f"Arquivo de métricas não encontrado: {csv_path}")
        log.info("Execute first: python -m analysis.phase2_statistical_analysis")
        return

    df = pd.read_csv(csv_path)

    # Criar e treinar modelo
    model = LexicalPatternModel()
    model.train(df)

    # Análise
    df_analysis = model.analyze_patterns(df)
    model.export_analysis(df_analysis, Path("./output_analysis/lexical_pattern_analysis.csv"))

    # Resumo de assinaturas
    summary = model.get_signature_summary(df)
    log.info("\n" + "=" * 70)
    log.info("  SUMÁRIO DE ASSINATURAS LEXICAIS")
    log.info("=" * 70)
    for corpus, sig in summary.items():
        log.info(f"\nCorpus {corpus}:")
        log.info(f"  Documentos: {sig['n_docs']}")
        log.info(f"  MTLD: {sig['mtld_mean']:.2f} ± {sig['mtld_std']:.2f}")
        log.info(f"  Subjetividade: {sig['subjectivity_mean']:.3f} ± {sig['subjectivity_std']:.3f}")
        log.info(f"  Score AI: {sig['ai_signature_mean']:.3f}")
        log.info(f"  Score Human: {sig['human_signature_mean']:.3f}")
        log.info(f"  Score Hybrid: {sig['hybrid_signature_mean']:.3f}")


if __name__ == "__main__":
    main()
