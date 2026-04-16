"""
pipeline/preprocessor.py
Pré-processa textos: limpa, tokeniza, segmenta sentenças e parágrafos.
"""
from __future__ import annotations
import re
from typing import List
from pipeline.loader import Document
from utils.config import Config
from utils.logger import get_logger

log = get_logger("MICA.preprocessor")


class TextPreprocessor:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self._nlp = None

    def process_all(self, docs: List[Document]) -> List[Document]:
        """Processa lote de documentos com validação"""
        valid = []
        for doc in docs:
            doc = self._process(doc)
            if len(doc.tokens) >= self.cfg.min_words:
                valid.append(doc)
            else:
                log.warning(f"  ✗ Ignorado (muito curto): {doc.doc_id} — {len(doc.tokens)} tokens "
                           f"(mín: {self.cfg.min_words})")
        log.info(f"  ✓ Pré-processamento: {len(valid)}/{len(docs)} documentos válidos")
        return valid

    def _process(self, doc: Document) -> Document:
        """Processa um documento individual"""
        # 1. Limpeza básica
        text = self._clean(doc.raw_text)
        doc.clean_text = text
        log.debug(f"    Limpeza: {len(text.split())} palavras")

        # 2. Parágrafos
        doc.paragraphs = [p.strip() for p in re.split(r"\n{2,}", text) if len(p.strip()) > 20]
        log.debug(f"    Parágrafos: {len(doc.paragraphs)}")

        # 3. Sentenças
        doc.sentences = self._split_sentences(text)
        log.debug(f"    Sentenças: {len(doc.sentences)}")

        # 4. Tokens (mantém contração e números - necessários para métricas)
        # ANTES: if t.isalpha() era muito restritivo (rejeitava "don't", "it's", etc.)
        # NOVO: Apenas remove tokens muito curtos (<2 chars) ou apenas punctuation
        doc.tokens = [t.lower() for t in re.findall(r"\b[\w\']+\b", text) 
                     if len(t) > 1 and not t.isspace()]
        log.debug(f"    Tokens: {len(doc.tokens)}")

        return doc

    def _clean(self, text: str) -> str:
        # Remove referências LaTeX básicas
        text = re.sub(r"\\[a-zA-Z]+\{[^}]*\}", " ", text)
        # Remove URLs
        text = re.sub(r"https?://\S+", " ", text)
        # Remove múltiplos espaços/newlines
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _split_sentences(self, text: str) -> List[str]:
        # Divisor simples por pontuação terminal
        raw = re.split(r"(?<=[.!?])\s+(?=[A-ZÁÀÂÃÉÊÍÓÔÕÚÇ])", text)
        return [s.strip() for s in raw if len(s.split()) >= 3]
