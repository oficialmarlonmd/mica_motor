# 📡 MICA Motor API Reference

## Base URL

```
http://localhost:5000/api
```

---

## 🏥 Health & Status Endpoints

### **GET** `/api/health`

Health check com diagnóstico detalhado.

**Response** `200 OK`:
```json
{
  "status": "healthy",
  "checks": {
    "timestamp": "2025-04-16T10:30:45.123456",
    "flask": "✓",
    "groq_api": "✓",
    "output_dir": "✓",
    "corpus_a": "✓",
    "corpus_b": "✓",
    "corpus_c": "✗"
  },
  "warnings": [
    "Corpus C não encontrado"
  ]
}
```

**Estatus do `.status`**:
- `healthy` = Todos os checks OK
- `degraded` = Algum check falhando

---

### **GET** `/api/status`

Status básico da API.

**Response** `200 OK`:
```json
{
  "status": "online",
  "has_groq_api": true,
  "upload_folder": "/home/user/mica_motor/uploads",
  "results_folder": "/home/user/mica_motor/results",
  "max_file_size_mb": 500
}
```

---

## 📝 Analysis Endpoints

### **POST** `/api/analyze-text`

Analisa texto simples (sem upload de arquivo).

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "text": "Lorem ipsum dolor sit amet, consectetur adipiscing elit..."
}
```

**Response** `200 OK`:
```json
{
  "doc_id": "web_1714819445.789",
  "status": "success",
  "metrics": {
    "word_count": 324,
    "sentence_count": 12,
    "mtld": 0.7234,
    "flesch_kincaid_grade": 11.5,
    "flesch_reading_ease": 52.3,
    "avg_sentence_len": 27.0,
    "avg_paragraph_len": 162.0,
    "connective_density": 3.7,
    "sentiment_polarity": 0.15,
    "sentiment_subjectivity": 0.42,
    "type_token_ratio": 0.68
  },
  "classification": {
    "class": "HUMAN",
    "confidence": 0.85,
    "scores": {
      "human": 0.85,
      "ai": 0.12,
      "hybrid": 0.03
    },
    "explanation": "Texto com padrões de escrita humana detectados...",
    "key_indicators": [
      "Alta variação lexical (MTLD 0.72)",
      "Sentimento subjetivo presente",
      "Inconsistências estruturais naturais"
    ],
    "linguistic_patterns": "Padrões típicos de escrita académica humana...",
    "metric_analysis": "Análise específica das métricas...",
    "forensic_conclusion": "Conclusão forense especializada..."
  }
}
```

**Response** `400 Bad Request`:
```json
{
  "error": "Texto muito curto para análise (mínimo 50 caracteres)"
}
```

**Response** `500 Internal Server Error`:
```json
{
  "error": "Descrição do erro",
  "status": "error"
}
```

---

### **POST** `/api/upload`

Analisa arquivo enviado (PDF, DOCX, TXT).

**Request Headers**:
```
Content-Type: multipart/form-data
```

**Request Body** (multipart):
```
file: [binary file content]
```

**Response** `200 OK`:
```json
{
  "filename": "paper.pdf",
  "size_mb": 2.5,
  "pages": 12,
  "doc_id": "upload_1714819445_paper",
  "status": "success",
  "metrics": {
    "word_count": 5234,
    "sentence_count": 234,
    "mtld": 0.69,
    ...
  },
  "classification": {
    "class": "AI",
    "confidence": 0.78,
    ...
  }
}
```

**Response** `400 Bad Request`:
```json
{
  "error": "Tipo de arquivo não suportado. Aceitos: PDF, TXT, DOCX"
}
```

**Response** `413 Payload Too Large`:
```json
{
  "error": "Arquivo muito grande (máximo 500 MB)"
}
```

---

### **POST** `/api/batch-analyze`

Analisa múltiplos textos em lote.

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "texts": [
    "Primeiro texto para análise...",
    "Segundo texto para análise...",
    "Terceiro texto para análise..."
  ]
}
```

**Response** `200 OK`:
```json
{
  "total": 3,
  "results": [
    {
      "index": 0,
      "status": "success",
      "metrics": {
        "word_count": 150,
        "mtld": 0.71,
        ...
      },
      "classification": {
        "class": "HUMAN",
        "confidence": 0.82,
        ...
      }
    },
    {
      "index": 1,
      "status": "success",
      "metrics": {...},
      "classification": {...}
    },
    {
      "index": 2,
      "error": "Texto muito curto"
    }
  ]
}
```

**Response** `400 Bad Request`:
```json
{
  "error": "Lista de textos não fornecida"
}
```

---

### **GET** `/api/export/<session_id>`

Exporta resultados em CSV (NOT YET IMPLEMENTED).

**Response** `501 Not Implemented`:
```json
{
  "error": "Não implementado ainda"
}
```

---

## 📊 Métricas Linguísticas Explicadas

### **word_count** | Contagem de Palavras
- Número total de tokens no documento
- **Tipo**: Integer
- **Padrão IA**: Variável (depende do prompt)
- **Padrão Humano**: Também variável

---

### **sentence_count** | Contagem de Sentenças
- Número de sentenças detectadas
- **Tipo**: Integer

---

### **mtld** | Moving-Average Type-Token Distance
- Lexical diversity (0 = baixa, 1 = alta)
- **Intervalo**: 0.0 - 1.0
- **Padrão IA**: 0.45-0.65 (previsível)
- **Padrão Humano**: 0.70+ (criativo)
- **Lib**: `lexical-diversity`

---

### **flesch_kincaid_grade** | Flesch-Kincaid Grade Level
- Nível de leitura necessário (0-18+)
- **Padrão IA**: 11-14 (linear)
- **Padrão Humano**: 8-18 (variado)
- **Fórmula**: `0.39×(words/sentences) + 11.8×(syllables/words) - 15.59`

---

### **flesch_reading_ease** | Flesch Reading Ease
- Score de legibilidade (0-100)
- **Faixa**: 
  - 90-100 = Muito fácil
  - 60-70 = Padrão (Humano)
  - 30-50 = Difícil (IA costuma estar aqui)
- **Padrão IA**: 50-70
- **Padrão Humano**: 30-90 (variável)

---

### **avg_sentence_len** | Comprimento Médio de Sentença
- Média de palavras por sentença
- **Tipo**: Float
- **Padrão IA**: 12-16 (muito consistente)
- **Padrão Humano**: 10-20 (natural variação)

---

### **avg_paragraph_len** | Comprimento Médio de Parágrafo
- Média de palavras por parágrafo
- **Tipo**: Float

---

### **connective_density** | Densidade de Conectivos Formais
- Porcentagem de conectivos per 100 palavras
- **Tipo**: Float (%)
- **Rastreados**: 
  - **PT**: portanto, além disso, em suma, contudo, no entanto, ...
  - **EN**: therefore, furthermore, in conclusion, however, ...
- **Padrão IA**: 3-5% (conectores automáticos)
- **Padrão Humano**: 2-4% (naturais)

---

### **sentiment_polarity** | Polaridade de Sentimento
- Sentimento geral (-1 = negativo, +1 = positivo)
- **Intervalo**: -1.0 a +1.0
- **Lib**: TextBlob
- **Padrão**: Neutral para papers (proche de 0)

---

### **sentiment_subjectivity** | Subjetividade de Sentimento
- Quanto é opinião vs fato (0 = objetivo, 1 = subjetivo)
- **Intervalo**: 0.0 a 1.0
- **Lib**: TextBlob
- **Padrão IA**: ~0.3 (factual, impessoal)
- **Padrão Humano**: ~0.4-0.6 (mais pessoal)

---

### **type_token_ratio (TTR)** | Type-Token Ratio
- Proporção de palavras únicas / total de palavras
- **Intervalo**: 0.0 a 1.0
- **Padrão IA**: 0.30-0.50 (repetitivo)
- **Padrão Humano**: 0.50-0.80+ (variado)
- **Fórmula**: `unique_words / total_words`

---

## 🔐 Error Handling

### Status Codes
| Code | Meaning | 
|------|---------|
| 200 | Success |
| 400 | Bad Request (validação falhou) |
| 404 | Endpoint not found |
| 413 | Payload Too Large |
| 500 | Internal Server Error |

### Error Response Format
```json
{
  "error": "Descrição do erro",
  "status": "error"
}
```

---

## 💡 Usage Examples

### cURL

**Analyze text**:
```bash
curl -X POST http://localhost:5000/api/analyze-text \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This is a sample text for analysis. It contains multiple sentences. Each sentence has different lengths and vocabulary."
  }'
```

**Upload PDF**:
```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@paper.pdf"
```

**Batch analyze**:
```bash
curl -X POST http://localhost:5000/api/batch-analyze \
  -H "Content-Type: application/json" \
  -d '{
    "texts": ["Text 1", "Text 2", "Text 3"]
  }'
```

### Python (requests)

```python
import requests

# Single text
response = requests.post(
    "http://localhost:5000/api/analyze-text",
    json={"text": "Your text here..."}
)
print(response.json())

# Batch
response = requests.post(
    "http://localhost:5000/api/batch-analyze",
    json={"texts": ["Text 1", "Text 2"]}
)
results = response.json()
for result in results["results"]:
    print(result["classification"]["class"])

# File upload
with open("paper.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:5000/api/upload",
        files={"file": f}
    )
print(response.json())
```

### JavaScript (fetch)

```javascript
// Single text
const response = await fetch('http://localhost:5000/api/analyze-text', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ text: 'Your text here...' })
});
const data = await response.json();
console.log(data.classification.class);
```

---

## 📈 Response Time Estimates

| Operation | Time |
|-----------|------|
| Health check | < 50ms |
| Analyze 100-word text | 1-2s |
| Analyze 1000-word text | 2-4s |
| Upload small PDF (1MB) | 2-5s |
| Upload large PDF (10MB) | 10-30s |
| Batch of 10 texts | 15-40s |

---

## 🔄 Rate Limits

**Current**: No rate limiting implemented

**Future**:
- 100 requests per minute (per IP)
- 500 concurrent uploads max
