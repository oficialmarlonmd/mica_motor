"""
pipeline/loader.py
Carrega documentos PDF e TXT dos corpora A, B e C.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List
from utils.config import Config
from utils.logger import get_logger

log = get_logger("MICA.loader")


@dataclass
class Document:
    """Unidade básica de dado do motor MICA."""
    doc_id:     str
    corpus:     str            # "A", "B" ou "C"
    filename:   str
    raw_text:   str
    clean_text: str            = ""
    tokens:     List[str]      = field(default_factory=list)
    sentences:  List[str]      = field(default_factory=list)
    paragraphs: List[str]      = field(default_factory=list)
    metadata:   dict           = field(default_factory=dict)


class CorpusLoader:
    """Carrega .pdf e .txt de três corpora."""

    SUPPORTED = {".pdf", ".txt"}

    def __init__(self, cfg: Config):
        self.cfg = cfg

    def load_all(self) -> List[Document]:
        docs = []
        for label, folder in self.cfg.corpus_map().items():
            docs.extend(self._load_corpus(label, Path(folder)))
        return docs

    def _load_corpus(self, label: str, folder: Path) -> List[Document]:
        if not folder.exists():
            log.warning(f"Pasta do Corpus {label} não encontrada: {folder}")
            return []
        docs, idx = [], 1
        for f in sorted(folder.iterdir()):
            if f.suffix.lower() not in self.SUPPORTED:
                continue
            try:
                text = self._read_pdf(f) if f.suffix.lower() == ".pdf" else f.read_text(encoding="utf-8", errors="ignore")
                if len(text.split()) < 10:
                    continue
                docs.append(Document(
                    doc_id=f"{label}_{idx:03d}",
                    corpus=label,
                    filename=f.name,
                    raw_text=text,
                ))
                idx += 1
            except Exception as e:
                log.warning(f"Erro ao ler {f.name}: {e}")
        log.info(f"  Corpus {label}: {len(docs)} documentos carregados de {folder}")
        return docs

    def _read_pdf(self, path: Path) -> str:
        """Lê PDF com suporte a múltiplas bibliotecas e logging detalhado."""
        log.info(f"Tentando ler PDF: {path.name} ({path.stat().st_size / 1024:.1f} KB)")
        
        # Estratégia 1: PyMuPDF (fitz) - mais confiável
        try:
            import fitz  # PyMuPDF
            log.info(f"  ✓ Usando PyMuPDF (fitz)")
            doc = fitz.open(str(path))
            text_list = []
            
            for page_num, page in enumerate(doc):
                text = page.get_text()
                if text.strip():
                    text_list.append(text)
                    log.debug(f"    Página {page_num + 1}: {len(text.split())} palavras")
            
            full_text = "\n\n".join(text_list)
            word_count = len(full_text.split())
            log.info(f"  ✓ PDF lido com sucesso: {word_count} palavras em {len(text_list)} páginas")
            
            if word_count == 0:
                raise RuntimeError("PDF não contém texto extraível (pode ser imagem)")
            
            return full_text
        
        except ImportError:
            log.warning("  ✗ PyMuPDF não disponível, tentando pypdf...")
        except Exception as e:
            log.warning(f"  ✗ Erro com PyMuPDF: {e}, tentando pypdf...")
        
        # Estratégia 2: pypdf - fallback
        try:
            from pypdf import PdfReader
            log.info(f"  ✓ Usando pypdf")
            reader = PdfReader(str(path))
            text_list = []
            
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if text.strip():
                    text_list.append(text)
                    log.debug(f"    Página {page_num + 1}: {len(text.split())} palavras")
            
            full_text = "\n\n".join(text_list)
            word_count = len(full_text.split())
            log.info(f"  ✓ PDF lido com sucesso: {word_count} palavras em {len(text_list)} páginas")
            
            if word_count == 0:
                raise RuntimeError("PDF não contém texto extraível (pode ser imagem)")
            
            return full_text
        
        except ImportError:
            log.error("  ✗ Nenhuma biblioteca PDF disponível (instale: pip install pymupdf pypdf)")
            raise RuntimeError("Bibliotecas de PDF não instaladas")
        except Exception as e:
            log.error(f"  ✗ Erro ao ler PDF: {e}")
            raise RuntimeError(f"Falha ao extrair texto do PDF: {str(e)}")
