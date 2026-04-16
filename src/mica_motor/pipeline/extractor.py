"""
pipeline/extractor.py
PASSO 1 — Extração de Métricas Globais.

Métricas calculadas por documento:
  - MTLD (lexical-diversity)
  - Flesch-Kincaid Grade Level e Reading Ease
  - Tamanho médio de sentença e parágrafo
  - Densidade de conectivos formais (via NLTK)
  - Sentimento: polaridade e subjetividade (TextBlob)
  - TTR (Type-Token Ratio)
  - word_count, sentence_count
"""
from __future__ import annotations
import re
from typing import List, Dict
import pandas as pd
from tqdm import tqdm

from pipeline.loader import Document
from utils.config import Config
from utils.logger import get_logger

log = get_logger("MICA.extractor")


class MetricsExtractor:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self._init_libs()

    def _init_libs(self):
        """Inicializa todas as bibliotecas externas com tratamento robusto"""
        # lexical-diversity para MTLD
        try:
            from lexical_diversity import lex_div as ld
            self._ld = ld
            log.info("✓ lexical-diversity disponível")
        except ImportError:
            log.warning("✗ lexical-diversity não encontrado (pip install lexical-diversity)")
            self._ld = None

        # TextBlob para análise de sentimento
        try:
            from textblob import TextBlob
            self._TextBlob = TextBlob
            log.info("✓ TextBlob disponível")
        except ImportError:
            log.warning("✗ TextBlob não encontrado (pip install textblob)")
            self._TextBlob = None

        # NLTK para POS tagging de conectivos
        self._nltk = None
        try:
            import nltk
            log.info("✓ NLTK encontrado, verificando recursos...")
            
            # Verificar/baixar recursos
            resources_needed = ['punkt', 'averaged_perceptron_tagger']
            for resource in resources_needed:
                try:
                    nltk.data.find(f'tokenizers/{resource}')
                except LookupError:
                    try:
                        log.info(f"  Baixando nltk '{resource}'...")
                        nltk.download(resource, quiet=True)
                        log.info(f"  ✓ '{resource}' baixado com sucesso")
                    except Exception as e:
                        log.warning(f"  ✗ Erro ao baixar '{resource}': {e}")
            
            self._nltk = nltk
            log.info("✓ NLTK pronto para POS tagging")
        except ImportError:
            log.warning("✗ NLTK não encontrado (pip install nltk)")
            self._nltk = None

    # ── API pública ───────────────────────────────────────────────
    def extract_all(self, docs: List[Document]) -> pd.DataFrame:
        rows = []
        for doc in tqdm(docs, desc="Extraindo métricas", unit="doc"):
            row = self._extract_one(doc)
            rows.append(row)
        df = pd.DataFrame(rows)
        log.info(f"  Dataset: {df.shape[0]} docs × {df.shape[1]} colunas")
        return df

    def _extract_one(self, doc: Document) -> Dict:
        """Extrai todas as métricas de um documento"""
        row = {
            "doc_id":   doc.doc_id,
            "corpus":   doc.corpus,
            "filename": doc.filename,
            "word_count":     len(doc.tokens),
            "sentence_count": len(doc.sentences),
        }

        log.debug(f"Extraindo métricas para {doc.filename}: "
                 f"{row['word_count']} palavras, {row['sentence_count']} sentenças")

        # MTLD - Lexical diversity
        row["mtld"] = self._calc_mtld(doc.tokens)
        log.debug(f"  MTLD: {row['mtld']}")

        # Flesch-Kincaid
        fk_grade, fk_ease = self._calc_flesch(doc.sentences, doc.tokens)
        row["flesch_kincaid_grade"] = fk_grade
        row["flesch_reading_ease"]  = fk_ease
        log.debug(f"  Flesch-Kincaid: Grade {fk_grade}, Ease {fk_ease}")

        # Tamanho médio de sentença e parágrafo
        row["avg_sentence_len"]  = self._avg_sent_len(doc.sentences)
        row["avg_paragraph_len"] = self._avg_para_len(doc.paragraphs)
        log.debug(f"  Avg sent len: {row['avg_sentence_len']}, avg para len: {row['avg_paragraph_len']}")

        # Conectivos formais (NLTK POS tagging + busca por palavra)
        row["connective_density"] = self._connective_density(doc.clean_text, doc.tokens, row["word_count"])
        log.debug(f"  Connective density: {row['connective_density']}%")

        # Sentimento
        pol, subj = self._sentiment(doc.clean_text)
        row["sentiment_polarity"]     = pol
        row["sentiment_subjectivity"] = subj
        log.debug(f"  Sentiment: polarity {pol}, subjectivity {subj}")

        # TTR (Type-Token Ratio)
        row["type_token_ratio"] = self._ttr(doc.tokens)
        log.debug(f"  TTR: {row['type_token_ratio']}")

        return row

    # ── Métricas individuais ──────────────────────────────────────

    def _calc_mtld(self, tokens: List[str]) -> float:
        """MTLD via lexical-diversity."""
        if not tokens or len(tokens) < 10:
            return 0.0
        if self._ld:
            try:
                return round(self._ld.mtld(tokens), 4)
            except Exception:
                pass
        # Fallback manual simplificado
        return round(self._mtld_manual(tokens), 4)

    def _mtld_manual(self, tokens: List[str]) -> float:
        """Implementação MTLD simplificada como fallback."""
        def _one_pass(tks):
            if not tks:
                return 0
            ttr_thresh, factors, types, tokens_seen = 0.72, 0, set(), 0
            for t in tks:
                types.add(t); tokens_seen += 1
                ttr = len(types) / tokens_seen
                if ttr <= ttr_thresh:
                    factors += 1; types = set(); tokens_seen = 0
            if tokens_seen > 0:
                ttr = len(types) / tokens_seen
                factors += (1 - ttr) / (1 - ttr_thresh) if ttr_thresh != 1 else 0
            return len(tks) / factors if factors > 0 else len(tks)

        return (_one_pass(tokens) + _one_pass(list(reversed(tokens)))) / 2

    def _calc_flesch(self, sentences: List[str], tokens: List[str]):
        """Flesch-Kincaid Grade e Reading Ease."""
        if not sentences or not tokens:
            return 0.0, 0.0
        n_sent  = len(sentences)
        n_words = len(tokens)
        n_syl   = sum(self._count_syllables(w) for w in tokens)

        if n_words == 0 or n_sent == 0:
            return 0.0, 0.0

        asl = n_words / n_sent         # average sentence length
        asw = n_syl   / n_words        # average syllables per word

        fk_grade = round(0.39 * asl + 11.8 * asw - 15.59, 2)
        fk_ease  = round(206.835 - 1.015 * asl - 84.6 * asw, 2)
        return fk_grade, fk_ease

    def _count_syllables(self, word: str) -> int:
        """Conta sílabas melhorado para português."""
        word = word.lower().strip()
        if len(word) <= 3:
            return 1
        
        vowels = "aeiouyáéíóúàâêôãõü"
        syllable_count = 0
        previous_was_vowel = False
        
        for char in word:
            is_vowel = char in vowels
            if is_vowel and not previous_was_vowel:
                syllable_count += 1
            previous_was_vowel = is_vowel
        
        # Palavras em português terminadas em "-e" geralmente têm 1 sílaba menos
        if word.endswith(('e', 'es')) and syllable_count > 1:
            return max(1, syllable_count - 1)
        
        return max(1, syllable_count)

    def _avg_sent_len(self, sentences: List[str]) -> float:
        if not sentences:
            return 0.0
        lens = [len(s.split()) for s in sentences if s.strip()]
        return round(sum(lens) / len(lens), 2) if lens else 0.0

    def _avg_para_len(self, paragraphs: List[str]) -> float:
        if not paragraphs:
            return 0.0
        lens = [len(p.split()) for p in paragraphs if p.strip()]
        return round(sum(lens) / len(lens), 2) if lens else 0.0

    def _connective_density(self, text: str, tokens: List[str], word_count: int) -> float:
        """
        Calcula densidade de conectivos por 100 palavras.
        Usa NLTK POS tagging (CC, IN tags) com fallback para busca por palavra.
        """
        if word_count == 0:
            log.warning("    ✗ word_count = 0 em _connective_density")
            return 0.0
        
        count = 0
        strategy_used = None
        
        # Estratégia 1: NLTK POS tagging (mais preciso)
        if self._nltk:
            try:
                tokens_lower = [t.lower() for t in tokens]
                pos_tags = self._nltk.pos_tag(tokens_lower)
                
                connective_tags = {'CC', 'IN'}
                
                for token, pos in pos_tags:
                    if pos in connective_tags:
                        count += 1
                    elif token in self.cfg.connectives:
                        count += 1
                
                strategy_used = "NLTK POS"
                result = round(count / word_count * 100, 4)
                log.debug(f"    ✓ Conectivos ({strategy_used}): {count} encontrados → {result}%")
                return result
            
            except Exception as e:
                log.debug(f"    ⚠️  Erro em POS tagging: {e}. Usando fallback...")
        
        # Estratégia 2: Busca por palavra (fallback robusto)
        text_lower = text.lower()
        tokens_lower = [t.lower() for t in tokens]
        
        count = 0
        for connective in self.cfg.connectives:
            if ' ' in connective:
                # Palavras compostas: busca com regex
                pattern = r'\b' + re.escape(connective) + r'\b'
                found = len(re.findall(pattern, text_lower))
                count += found
                if found > 0:
                    log.debug(f"      {connective}: {found}")
            else:
                # Palavras simples: busca em tokens
                found = tokens_lower.count(connective)
                count += found
                if found > 0:
                    log.debug(f"      {connective}: {found}")
        
        strategy_used = "Fallback (word search)"
        result = round(count / word_count * 100, 4)
        log.debug(f"    ✓ Conectivos ({strategy_used}): {count} encontrados → {result}%")
        
        if count == 0 and len(tokens_lower) > 20:
            log.warning(f"    ⚠️  Nenhum conectivo encontrado em {len(tokens_lower)} tokens")
        
        return result

    def _sentiment(self, text: str):
        """Polaridade e subjetividade via TextBlob."""
        if not self._TextBlob or not text.strip():
            return 0.0, 0.0
        try:
            blob = self._TextBlob(text[:5000])  # limita para performance
            return round(blob.sentiment.polarity, 4), round(blob.sentiment.subjectivity, 4)
        except Exception:
            return 0.0, 0.0

    def _ttr(self, tokens: List[str]) -> float:
        """Type-Token Ratio."""
        if not tokens:
            return 0.0
        return round(len(set(tokens)) / len(tokens), 4)
