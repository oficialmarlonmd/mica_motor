#!/usr/bin/env python3
"""
Script de diagnóstico: Testa a pipeline completa de leitura e análise de PDFs
"""
import sys
from pathlib import Path

# Adicionar src ao path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from mica_motor.utils.logger import get_logger
from mica_motor.utils.config import Config
from mica_motor.pipeline.loader import CorpusLoader, Document
from mica_motor.pipeline.preprocessor import TextPreprocessor
from mica_motor.pipeline.extractor import MetricsExtractor

log = get_logger("TEST.pdf_pipeline")


def test_libraries():
    """✓ Teste 1: Verificar bibliotecas instaladas"""
    print("\n" + "="*70)
    print("TESTE 1: BIBLIOTECAS DISPONÍVEIS")
    print("="*70)
    
    libraries = {
        'fitz (PyMuPDF)': 'fitz',
        'pypdf': 'pypdf',
        'nltk': 'nltk',
        'textblob': 'textblob',
        'lexical_diversity': 'lexical_diversity',
    }
    
    for name, module_name in libraries.items():
        try:
            __import__(module_name)
            print(f"✓ {name}")
        except ImportError:
            print(f"✗ {name} — NÃO INSTALADO!")


def test_config():
    """✓ Teste 2: Verificar configuração"""
    print("\n" + "="*70)
    print("TESTE 2: CONFIGURAÇÃO")
    print("="*70)
    
    cfg = Config()
    valid = cfg.validate()
    
    print(f"Corpora:")
    for label, path in cfg.corpus_map().items():
        exists = "✓" if path.exists() else "✗"
        print(f"  {exists} Corpus {label}: {path}")
    
    print(f"\nParâmetros:")
    print(f"  MIN_WORDS: {cfg.min_words}")
    print(f"  Conectivos: {len(cfg.connectives)} termos definidos")
    
    return valid


def test_pdf_reading():
    """✓ Teste 3: Ler PDF direto com fallback"""
    print("\n" + "="*70)
    print("TESTE 3: LEITURA DE PDF")
    print("="*70)
    
    cfg = Config()
    corpus_a = cfg.corpus_a
    
    if not corpus_a.exists():
        print(f"✗ Corpus A não encontrado: {corpus_a}")
        return None
    
    # Encontrar primeiro PDF
    pdfs = list(corpus_a.glob("*.pdf"))
    if not pdfs:
        print(f"✗ Nenhum PDF encontrado em {corpus_a}")
        return None
    
    pdf_path = pdfs[0]
    print(f"Testando PDF: {pdf_path.name} ({pdf_path.stat().st_size / 1024:.1f} KB)")
    
    loader = CorpusLoader(cfg)
    try:
        text = loader._read_pdf(pdf_path)
        word_count = len(text.split())
        print(f"✓ PDF lido com sucesso: {word_count} palavras")
        return text
    except Exception as e:
        print(f"✗ Erro ao ler PDF: {e}")
        return None


def test_preprocessing(text):
    """✓ Teste 4: Pré-processamento"""
    print("\n" + "="*70)
    print("TESTE 4: PRÉ-PROCESSAMENTO")
    print("="*70)
    
    cfg = Config()
    preprocessor = TextPreprocessor(cfg)
    
    # Criar documento de teste
    doc = Document(
        doc_id="TEST_001",
        corpus="test",
        filename="test.pdf",
        raw_text=text
    )
    
    doc = preprocessor._process(doc)
    
    print(f"Texto limpo: {len(doc.clean_text.split())} palavras")
    print(f"Parágrafos: {len(doc.paragraphs)}")
    print(f"Sentenças: {len(doc.sentences)}")
    print(f"Tokens: {len(doc.tokens)}")
    
    if len(doc.tokens) > 0:
        print(f"Primeiros tokens: {doc.tokens[:10]}")
    
    return doc


def test_extraction(doc):
    """✓ Teste 5: Extração de métricas"""
    print("\n" + "="*70)
    print("TESTE 5: EXTRAÇÃO DE MÉTRICAS")
    print("="*70)
    
    cfg = Config()
    extractor = MetricsExtractor(cfg)
    
    metrics = extractor._extract_one(doc)
    
    print("Métricas calculadas:")
    for key, value in metrics.items():
        if key not in ['doc_id', 'corpus', 'filename']:
            print(f"  {key:25s}: {value}")


def main():
    print("\n" + "█"*70)
    print("█ TESTE DE PIPELINE: LEITURA E ANÁLISE DE PDFs")
    print("█"*70)
    
    # Teste 1
    test_libraries()
    
    # Teste 2
    valid_config = test_config()
    if not valid_config:
        print("\n⚠️  Configuração tem problemas")
    
    # Teste 3
    text = test_pdf_reading()
    if not text:
        print("\n✗ FALHA: Não foi possível ler PDF")
        return
    
    # Teste 4
    doc = test_preprocessing(text)
    if len(doc.tokens) < 50:
        print(f"\n✗ FALHA: Documento muito pequeno ({len(doc.tokens)} tokens)")
        return
    
    # Teste 5
    test_extraction(doc)
    
    print("\n" + "█"*70)
    print("█ TESTES CONCLUÍDOS COM SUCESSO ✓")
    print("█"*70 + "\n")


if __name__ == "__main__":
    main()
