# MICA Classificador — Web App

Aplicação web completa para análise e classificação de origem de texto (HUMANO / IA / HÍBRIDO) com machine learning avançado.

## 🎯 Características

- ✅ **Upload múltiplo** de PDFs, DOCX, TXT (até 500 MB)
- ✅ **Análise linguística**: MTLD, TTR, Flesch-Kincaid, conectivos
- ✅ **Classificação automática**: HUMANO / IA / HÍBRIDO com confiança
- ✅ **Explicação forense** detalhada pelo Claude AI
- ✅ **Interface profissional**: tema escuro forense, animações
- ✅ **Análise em lote** de múltiplos documentos
- ✅ **Histórico** de análises (salvo no navegador)
- ✅ **Exportação** em CSV
- ✅ **Integração** com seu pipeline existente

## 📋 Requisitos

- Python 3.9+
- pip ou conda
- Chave de API Anthropic (Claude)

## 🚀 Instalação Rápida

### 1. Clonar/Atualizar Repositório

```bash
cd /caminho/para/mica_motor
```

### 2. Criar Ambiente Virtual

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar API Key (GROQ - Gratuita)

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar .env e adicionar sua chave
# GROQ_API_KEY=gsk_xxxxx
```

Obtenha sua chave gratuita em: https://console.groq.com/keys

### 5. Iniciar Servidor

```bash
python app.py
```

O servidor iniciará em `http://localhost:5000`

## 🌐 Uso

### Via Navegador

1. Abra http://localhost:5000
2. Escolha uma opção:
   - **📤 Upload Documentos**: selecione múltiplos PDFs/DOCX/TXT
   - **✏️ Texto Direto**: cole texto para análise imediata
   - **📊 Análise em Lote**: múltiplos textos (um por parágrafo)
   - **📈 Histórico**: veja análises anteriores

### Estrutura de Resposta

```json
{
  "filename": "documento.pdf",
  "status": "success",
  "metrics": {
    "word_count": 1250,
    "mtld": 0.85,
    "type_token_ratio": 0.42,
    "flesch_kincaid_grade": 12.3,
    "flesch_reading_ease": 45.2,
    "avg_sentence_len": 18.5,
    "connective_density": 2.4,
    "sentiment_polarity": 0.15
  },
  "classification": {
    "class": "HUMAN",
    "confidence": 0.94,
    "scores": {
      "human": 0.94,
      "ai": 0.04,
      "hybrid": 0.02
    },
    "explanation": "Texto apresenta características de escrita humana...",
    "key_indicators": ["variação lexical alta", "padrões naturais", "...]
  }
}
```

## 📡 API Endpoints

### Upload e Análise

```bash
# Upload de múltiplos arquivos
POST /api/upload
Content-Type: multipart/form-data
files: [file1.pdf, file2.docx, ...]

# Análise de texto direto
POST /api/analyze-text
Content-Type: application/json
{
  "text": "Seu texto aqui..."
}

# Análise em lote
POST /api/batch-analyze
Content-Type: application/json
{
  "texts": ["texto1", "texto2", ...]
}

# Status da API
GET /api/status
```

## 🎨 Temas e Customização

### CSS Variables (em `static/style.css`)

```css
--color-human: #00ff88    /* Verde */
--color-ai: #ff6b35       /* Laranja */
--color-hybrid: #9d4edd   /* Roxo */
```

## 🗂️ Estrutura de Pastas

```
mica_motor/
├── app.py                    # Aplicação Flask principal
├── requirements.txt          # Dependências
├── .env.example             # Configuração de exemplo
├── templates/
│   └── index.html           # Interface principal
├── static/
│   ├── style.css            # Estilos
│   └── script.js            # JavaScript frontend
├── uploads/                 # Arquivos enviados (temporário)
├── results/                 # Resultados de análise
├── pipeline/                # Seu pipeline existente
├── analysis/                # Análise estatística
└── utils/                   # Utilitários
    ├── config.py
    └── logger.py
```

## 🔧 Solução de Problemas

### Erro: "ANTHROPIC_API_KEY não configurada"

```bash
# Verifique se .env existe e tem a chave correta
cat .env

# Ou configure via variável de ambiente
export ANTHROPIC_API_KEY=sk-ant-xxxxx
python app.py
```

### Erro: "Módulo não encontrado"

```bash
# Reinstale dependências
pip install --upgrade -r requirements.txt
```

### Erro: "Porta 5000 já em uso"

```bash
# Use outra porta
python app.py --port 5001
```

## 📊 Métricas Linguísticas Explicadas

| Métrica | O que mede | Intervalo | Interpretação |
|---------|-----------|-----------|---|
| **MTLD** | Diversidade lexical | 0-100 | Maior = mais variação |
| **TTR** | Proporção palavra-tipo | 0-1 | Maior = mais original |
| **Flesch-Kincaid** | Nível de leitura | 0-18 | Maior = mais complexo |
| **Conectivos** | Densidade formal | 0-100 | Maior = mais formal |
| **Polaridade** | Sentimento | -1 a 1 | Neg (-1) a Pos (+1) |

## 🤖 Classificação Claude

O Claude AI analisa:
- Características linguísticas (métricas)
- Padrões de escrita
- Coerência e estrutura
- Indicadores de geração automática

Retorna confiança (0-1) e explicação forense.

## 📝 Logs

```bash
# Ver todos os logs
tail -f ~/.MICA/logs.txt

# Ou no console onde executou o app.py
```

## 🔐 Segurança

- ⚠️ **Não commit** da chave API real (use .env)
- ⚠️ Arquivos são salvos em `uploads/` (limpar regularmente)
- ⚠️ HTTPS recomendado para produção
- ⚠️ Autenticação/rate-limiting: implemente conforme necessário

## 🚀 Deploy

### Produção com Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
ENV ANTHROPIC_API_KEY=sk-ant-xxxxx
CMD ["python", "app.py"]
```

## 📞 Suporte

Para problemas:
1. Verifique se a API key é válida
2. Veja se as dependências estão instaladas
3. Consulte status via `/api/status`
4. Veja logs do console

## 📄 Licença

MICA Classificador - Análise Forense de Linguagem

---

**Última atualização**: 2026-04-09
