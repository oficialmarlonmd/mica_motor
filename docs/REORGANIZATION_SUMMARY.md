# 🎯 Reorganização do Projeto - Resumo das Mudanças

## ✅ Mudanças Realizadas

Este documento resume todas as mudanças feitas para organizar o projeto seguindo as boas práticas do Python.

### 1️⃣ Estrutura de Diretórios

#### Antes:
```
mica_motor/
├── __init__.py              ❌ Raiz não deve ser pacote
├── app.py                   ❌ Script na raiz
├── run_full_analysis.py     ❌ Script na raiz
├── test_pdf_pipeline.py     ❌ Teste na raiz
├── setup.py                 ❌ Script customizado
├── analysis/                ✓ Módulo
├── pipeline/                ✓ Módulo
└── utils/                   ✓ Módulo
```

#### Depois:
```
mica_motor/
├── src/mica_motor/          ✨ Novo! Namespace package
│   ├── __init__.py
│   ├── analysis/            ✓ Módulo movido
│   ├── pipeline/            ✓ Módulo movido
│   └── utils/               ✓ Módulo movido
│
├── scripts/                 ✨ Novo! Scripts executáveis
│   ├── app.py              ✓ Movido
│   ├── run_full_analysis.py ✓ Movido
│   ├── view_analysis_results.py ✓ Movido
│   └── initial_setup.py    ✓ Renamed (setup.py original)
│
├── tests/                   ✨ Novo! Suite de testes
│   └── test_pdf_pipeline.py ✓ Movido
│
└── ... (resto dos arquivos)
```

### 2️⃣ Arquivos de Configuração

| Arquivo | Status | Descrição |
|---------|--------|-----------|
| `setup.py` | ✨ Reescrito | Configuração moderna para pip |
| `pyproject.toml` | ✨ Novo | Config PEP 517/518 (recomendado) |
| `__main__.py` | ✨ Novo | Entry point para `python -m mica_motor` |
| `.gitignore` | ✨ Atualizado | Ignorar novos diretórios + artefatos Windows |
| `Makefile` | ✨ Atualizado | Tasks para novo sistema |
| `requirements*.txt` | ✓ Existente | Sem mudanças |

### 3️⃣ Documentação

| Arquivo | Status | Descrição |
|---------|--------|-----------|
| `README.md` | ✨ Reescrito | Instruções para nova estrutura |
| `docs/PROJECT_STRUCTURE.md` | ✨ Novo | Documentação completa da estrutura |
| `docs/QUICKSTART.md` | ✨ Atualizado | Guia rápido atualizado |

### 4️⃣ Imports Atualizados

#### Arquivos Modificados:

**scripts/app.py:**
```python
# Antigo
from pipeline.preprocessor import TextPreprocessor
from utils.logger import get_logger

# Novo
from mica_motor.pipeline.preprocessor import TextPreprocessor
from mica_motor.utils.logger import get_logger
```

**scripts/run_full_analysis.py:**
```python
# Antigo
from analysis.phase2_statistical_analysis import Phase2Analysis
from utils.logger import get_logger

# Novo
from mica_motor.analysis.phase2_statistical_analysis import Phase2Analysis
from mica_motor.utils.logger import get_logger
```

**tests/test_pdf_pipeline.py:**
```python
# Antigo
from pipeline.loader import CorpusLoader
from utils.config import Config

# Novo
from mica_motor.pipeline.loader import CorpusLoader
from mica_motor.utils.config import Config
```

---

## 🚀 Como Usar a Nova Estrutura

### Instalação em Modo Desenvolvimento

```bash
# 1. Ambiente virtual
python3 -m venv venv
source venv/bin/activate

# 2. Instalar pacote em modo desenvolvimento com extras
pip install -e ".[dev]"

# 3. Importar normalmente
python -c "from mica_motor.pipeline.loader import DocumentLoader; print('✓ OK')"
```

### Executar Scripts

```bash
# Opção 1: Via módulo Python
python -m scripts.app
python -m scripts.run_full_analysis

# Opção 2: Via console scripts (após instalação)
mica-web
mica-analyze

# Opção 3: Via Makefile
make web
make analyze
```

### Executar Testes

```bash
# Todos
pytest tests/

# Com cobertura
pytest tests/ --cov=src/mica_motor

# Via Makefile
make test
make test-cov
```

---

## 📦 Configuração pip / pyproject.toml

### Setup.py Moderno

```python
setup(
    name="mica-motor",
    version="0.2.0",
    package_dir={"": "src"},  # ← Código em src/
    packages=find_packages(where="src"),
    install_requires=[...],
    extras_require={
        "dev": [...]  # ← pytest, black, etc
    },
    entry_points={
        "console_scripts": [
            "mica-web=scripts.app:main",
            "mica-analyze=scripts.run_full_analysis:main",
        ],
    },
)
```

### pyproject.toml (Alternativa)

```toml
[project]
name = "mica-motor"
version = "0.2.0"

[tool.setuptools]
package-dir = { "" = "src" }

[tool.black]
line-length = 100

[tool.pytest.ini_options]
testpaths = ["tests"]
```

---

## 🔄 Migrando Código Existente

Se você tem mais código que precisa ser migrado:

### Padrão Antigo (NÃO funciona mais)

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from pipeline.loader import DocumentLoader
```

### Padrão Novo

```python
from mica_motor.pipeline.loader import DocumentLoader
```

Ou em scripts que precisam de path relativo:

```python
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))
from mica_motor.pipeline.loader import DocumentLoader
```

---

## ✨ Benefícios da Nova Estrutura

✅ **Padrão Python Standard**: Segue PEP 517/518
✅ **Instalável**: `pip install -e .`
✅ **Testável**: Testes importam do pacote instalado
✅ **Distribuível**: Pode ser publicado no PyPI
✅ **IDE Friendly**: Melhor autocomplete/intellisense
✅ **Cleanups Fáceis**: Ambientes virtuais isolados
✅ **Entry Points**: Console scripts automáticos
✅ **Dependencies**: Gerenciamento claro de versões

---

## 📋 Checklist de Uso

- [ ] Clonar o repositório
- [ ] Criar `venv`: `python3 -m venv venv`
- [ ] Ativar venv: `source venv/bin/activate` (ou `venv\Scripts\activate` no Windows)
- [ ] Instalar: `pip install -e ".[dev]"`
- [ ] Verificar: `python -c "from mica_motor.pipeline.loader import *; print('✓')"
- [ ] Executar: `python -m scripts.app`
- [ ] Testar: `make test`
- [ ] Desenvolver!

---

## 🆘 Problemas Frequentes

### "ModuleNotFoundError: No module named 'mica_motor'"

**Solução:**
```bash
# Certifique-se que instalou com -e
pip install -e .

# Verifique que venv está ativo
which python  # (ou 'where python' no Windows)
# Deve estar em: /path/to/venv/bin/python
```

### Imports antigos não funcionam

**Solução:**
Atualize de:
```python
from pipeline.loader import X
```

Para:
```python
from mica_motor.pipeline.loader import X
```

### Setup.py antigo em scripts/initial_setup.py

**Informação:**
Este é o antigo `setup.py` customizado. O novo `setup.py` é para instalação via pip.
Se quiser rodar setup customizado:
```bash
python scripts/initial_setup.py
```

---

## 📚 Referências

- [PEP 420 - Namespace Packages](https://www.python.org/dev/peps/pep-0420/)
- [PEP 517 - Build System](https://www.python.org/dev/peps/pep-0517/)
- [PEP 518 - pyproject.toml](https://www.python.org/dev/peps/pep-0518/)
- [Python Packaging Guide](https://packaging.python.org/)
- [Setuptools Docs](https://setuptools.readthedocs.io/)

---

**Data**: Abril 2026  
**Versão**: 0.2.0  
**Status**: ✅ Concluído
