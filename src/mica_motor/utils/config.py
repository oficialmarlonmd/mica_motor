"""
utils/config.py
Configurações centrais do motor MICA com validação.
"""
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List
from dotenv import load_dotenv
from utils.logger import get_logger

# Carregar .env
load_dotenv()
log = get_logger("MICA.config")


@dataclass
class Config:
    # Pastas dos corpora (com fallback para .env ou padrão)
    corpus_a:    Path  = Path(os.getenv("CORPUS_A_PATH", "./arxiv_quantum_computing_pdfs/arxiv_pdfs_2019-2023"))
    corpus_b:    Path  = Path(os.getenv("CORPUS_B_PATH", "./arxiv_quantum_computing_pdfs/arxiv_pdfs_2024-2026"))
    corpus_c:    Path  = Path(os.getenv("CORPUS_C_PATH", "./arxiv_quantum_computing_pdfs/corpus_c_50_docs"))
    output_dir:  Path  = Path(os.getenv("OUTPUT_DIR", "./output_analysis"))

    # Parâmetros de análise
    window_size: int   = int(os.getenv("WINDOW_SIZE", 250))      # palavras por janela deslizante
    window_step: int   = int(os.getenv("WINDOW_STEP", 125))      # passo (50% de sobreposição)
    min_words:   int   = int(os.getenv("MIN_WORDS", 50))         # mínimo de palavras por documento
    alpha:       float = float(os.getenv("ALPHA_SIGNIFICANCE", 0.05))  # significância estatística

    # Conectivos formais a monitorar (apenas inglês - artigos arXiv)
    connectives: List[str] = field(default_factory=lambda: [
        # Coordinating conjunctions (CC)
        "and", "or", "but", "nor", "yet", "so",
        # Subordinating conjunctions
        "because", "since", "although", "though", "if", "unless",
        "while", "when", "whenever", "until", "before", "after",
        # Discourse markers (adverbials)
        "therefore", "thus", "hence", "consequently", "subsequently",
        "furthermore", "moreover", "besides", "additionally",
        "however", "nevertheless", "nonetheless", "otherwise",
        "meanwhile", "similarly", "likewise", "conversely",
        "in conclusion", "in summary", "in other words", "that is",
    ])

    # Colunas numéricas para análise estatística
    metric_cols: List[str] = field(default_factory=lambda: [
        "mtld", "flesch_kincaid_grade", "flesch_reading_ease",
        "avg_sentence_len", "avg_paragraph_len", "connective_density",
        "sentiment_polarity", "sentiment_subjectivity",
        "type_token_ratio", "word_count", "sentence_count",
    ])

    def corpus_map(self):
        return {"A": self.corpus_a, "B": self.corpus_b, "C": self.corpus_c}
    
    def validate(self) -> bool:
        """Valida configuração e retorna True se tudo OK."""
        errors = []
        
        # Verificar GROQ_API_KEY
        if not os.getenv("GROQ_API_KEY"):
            errors.append("⚠️  GROQ_API_KEY não configurada em .env (copie de .env.example)")
        
        # Verificar caminhos críticos (warning, não erro)
        for corpus_name, corpus_path in [("A", self.corpus_a), ("B", self.corpus_b), ("C", self.corpus_c)]:
            if not corpus_path.exists():
                log.warning(f"⚠️  Corpus {corpus_name} não encontrado em {corpus_path}")
        
        # Criar output_dir se não existir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        if errors:
            for err in errors:
                log.error(err)
            return False
        
        log.info("✓ Configuração validada")
        return True

