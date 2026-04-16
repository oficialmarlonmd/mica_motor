"""
MICA Motor - Sistema de Análise de Origem de Texto
Classificação de texto: HUMANO / IA / HÍBRIDO

Módulos principais:
- analysis: Análise estatística e modelos de padrões
- pipeline: Processamento de PDFs e dados
- utils: Utilitários de configuração e logging
"""

__version__ = "0.2.0"
__author__ = "MICA Research Team"

try:
    from .analysis import LexicalPatternModel, Phase2Analysis
except ImportError:
    pass

__all__ = [
    "LexicalPatternModel",
    "Phase2Analysis",
]
