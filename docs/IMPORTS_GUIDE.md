# Guia de Importações - MICA Motor

## ✅ Importações Corretas (Novo Sistema)

```python
# ========================
# Módulo: pipeline
# ========================
from mica_motor.pipeline.loader import DocumentLoader, CorpusLoader, Document
from mica_motor.pipeline.preprocessor import TextPreprocessor
from mica_motor.pipeline.extractor import MetricsExtractor
from mica_motor.pipeline.statistics import StatisticsCalculator
from mica_motor.pipeline.sliding import SlidingWindowAnalyzer
from mica_motor.pipeline.exporter import ResultsExporter

# ========================
# Módulo: analysis
# ========================
from mica_motor.analysis.phase2_statistical_analysis import Phase2Analysis
from mica_motor.analysis.lexical_pattern_model import LexicalPatternModel

# ========================
# Módulo: utils
# ========================
from mica_motor.utils.config import Config
from mica_motor.utils.logger import get_logger

# ========================
# Exemplo Completo
# ========================
from mica_motor.pipeline.loader import DocumentLoader
from mica_motor.pipeline.preprocessor import TextPreprocessor
from mica_motor.pipeline.extractor import MetricsExtractor
from mica_motor.utils.logger import get_logger

log = get_logger("MyApp")

def main():
    loader = DocumentLoader()
    preprocessor = TextPreprocessor()
    extractor = MetricsExtractor()
    
    # Sua lógica aqui
    pass

if __name__ == "__main__":
    main()
```

## ❌ Importações Antigas (NÃO Funcionam Mais)

```python
# ❌ ERRADO - Estes imports não funcionam mais!
from pipeline.loader import DocumentLoader
from analysis.phase2_statistical_analysis import Phase2Analysis
from utils.logger import get_logger

# ❌ ERRADO - Path manipulation desnecessária
sys.path.insert(0, str(Path(__file__).parent))
from pipeline.loader import DocumentLoader
```

## 📍 Para Scripts em `scripts/`

```python
# Em: scripts/app.py ou scripts/run_full_analysis.py

import sys
from pathlib import Path

# Adicionar src ao path (já feito se instalar com pip install -e .)
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

# Agora pode importar normalmente
from mica_motor.pipeline.loader import DocumentLoader
from mica_motor.utils.logger import get_logger
```

## 📍 Para Testes em `tests/`

```python
# Em: tests/test_pipeline.py
# (Importação simples - pytest encontra o pacote instalado)

from mica_motor.pipeline.loader import DocumentLoader
from mica_motor.utils.config import Config

def test_loader():
    loader = DocumentLoader()
    # assertions...
```

## 🔧 Path Relativo vs Absoluto

### ✅ Correto: Importação Absoluta
```python
from mica_motor.pipeline.loader import DocumentLoader
```

### ❓ Condicional: Relativa Dentro do Pacote
```python
# Apenas dentro de src/mica_motor/
# Exemplo em: src/mica_motor/pipeline/preprocessor.py

from . import loader  # Relativa
from mica_motor import utils  # Absoluta (melhor)
```

### ❌ Incorreto: Manipulação de sys.path
```python
# Não faça isso em código de produção
import sys
sys.path.insert(0, "/algum/caminho/aleatório")
```

## 📦 Instalação e Verificação

```bash
# Instalar em modo desenvolvimento
pip install -e .

# Verificar que funciona
python -c "from mica_motor.pipeline.loader import *; print('✓ OK')"

# Ver aonde foi instalado
pip show mica-motor
# Editable install location: /path/to/src
```

## 🎯 Padrão para Novo Código

Quando criar novo arquivo em `src/mica_motor/`:

```python
"""
novo_modulo.py - Descrição breve

Descrição detalhada do que o módulo faz.
"""

from mica_motor.utils.logger import get_logger

log = get_logger(__name__)

class MinhaClasse:
    """Descrição da classe."""
    
    def __init__(self):
        log.info("Inicializando MinhaClasse")
    
    def metodo(self):
        """Descrição do método."""
        pass
```

## 🆘 Troubleshooting de Imports

### Erro: "ModuleNotFoundError: No module named 'mica_motor'"

```bash
# Solução 1: Certifique-se que está em venv
which python

# Solução 2: Reinstale o pacote
pip install -e .

# Solução 3: Reinicie o Python/IDE
# (às vezes cache antigo permanece)
```

### Erro: "ImportError: cannot import name 'X'"

```bash
# Verificar se a classe existe
grep -r "class X" src/mica_motor/

# Verificar __init__.py se está exportando
cat src/mica_motor/module/__init__.py

# Usar import statement correto
from mica_motor.module.submodule import X
```

### Erro em Scripts: "ImportError"

```python
# Adicione ao topo do script:
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

# Depois pode importar normalmente
from mica_motor.pipeline.loader import DocumentLoader
```

---

## 📚 Referências Rápidas

| Situação | Comando |
|----------|---------|
| Instalar | `pip install -e .` |
| Instalar dev | `pip install -e ".[dev]"` |
| Testar imports | `python -c "from mica_motor import *"` |
| Verificar pacote | `pip show mica-motor` |
| Ver localização | `python -c "import mica_motor; print(mica_motor.__file__)"` |

---

**Última atualização**: Abril 2026  
**Versão**: 0.2.0
