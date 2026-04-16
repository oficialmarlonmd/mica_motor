# 🛣️ MICA Motor — Roadmap de Melhorias

## Status Atual

✅ **Implementado**:
- Pipeline de 6 módulos (load → preprocess → extract → statistics → sliding → export)
- Web app Flask com 4 tabs (upload, text, batch, history)
- Classificação via Groq LLM
- Análise de 11 métricas linguísticas
- Testes estatísticos (Kruskal-Wallis, Mann-Whitney U)
- Análise de janelas deslizantes
- Documentação básica

---

## 🚀 Melhorias Simples (Próximas 1-2 semanas)

### Tier 1: Quick Wins (1-2 horas cada)

#### **1. Cache de Análises**
- [ ] Adicionar `functools.lru_cache` ao `MetricsExtractor._extract_one()`
- [ ] Cache em arquivo (`./cache/analysis_cache.json`) para análises repetidas
- **Impacto**: 5-10× mais rápido em análises duplicadas
- **Arquivo**: `pipeline/extractor.py` + `utils/cache.py` (novo)

#### **2. Logging Contextual**
- [ ] Adicionar `request_id` a cada requisição Flask
- [ ] Correlacionar logs por request
- **Impacto**: Debug facilitado
- **Arquivo**: `app.py` + `utils/logger.py`

```python
# No app.py: gerar UUID por request
@app.before_request
def before_request():
    g.request_id = str(uuid.uuid4())
    log.info(f"[{g.request_id}] {request.method} {request.path}")
```

#### **3. Health Check Automático no Startup**
- [x] ~~Já implementado~~ Validar tudo funciona
- [ ] Testar em modo production
- **Arquivo**: `utils/config.py` (pronto)

#### **4. Input Validation Robusta**
- [ ] Validar tamanho em camadas (Flask, Preprocessor, Loader)
- [ ] Sanitizar nomes de arquivo (secure_filename)
- [ ] Validar caracteres no texto
- **Arquivo**: `app.py` + `pipeline/loader.py`

```python
from werkzeug.utils import secure_filename

filename = secure_filename(request.files['file'].filename)
```

---

### Tier 2: Medium Effort (2-4 horas cada)

#### **5. Tests Unitários Básicos**
- [ ] Criar `tests/` directory com pytest
- [ ] Testar `MetricsExtractor._calc_mtld()`
- [ ] Testar `TextPreprocessor.clean_text()`
- [ ] Testar endpoints Flask (`/api/health`, `/api/analyze-text`)
- **Arquivos**: 
  - `tests/test_extractor.py`
  - `tests/test_preprocessor.py`
  - `tests/test_api.py`

```bash
# Rodar testes
make test  # usa pytest
```

#### **6. Endpoint `/api/export/<session_id>`**
- [ ] Implementar download CSV dos resultados
- [ ] Armazenar análises em `./results/` com UUID
- [ ] Retornar CSV com histórico
- **Arquivo**: `app.py`

```python
@app.route('/api/export/<session_id>')
def export_results(session_id):
    # Load JSON from results/
    # Return CSV
    pass
```

#### **7. Métricas de Performance**
- [ ] Adicionar `@timer` decorator em funções críticas
- [ ] Logar tempo de extração por métrica
- [ ] Dashboard simples (opcional)
- **Arquivo**: `utils/metrics.py` (novo)

```python
import time
def timer(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        log.info(f"{func.__name__} took {elapsed:.2f}s")
        return result
    return wrapper
```

#### **8. Configuração por Ambiente**
- [ ] Split `.env` em `.env.dev`, `.env.prod`, `.env.test`
- [ ] Usar `FLASK_ENV` para automático
- [ ] Adicionar `config.py` com classes `Config`, `DevelopmentConfig`, `ProductionConfig`
- **Arquivo**: `config.py` (melhorado)

---

### Tier 3: Medium+ (4-8 horas)

#### **9. Docker & Docker Compose**
- [ ] Criar `Dockerfile` (Python 3.11 slim)
- [ ] Criar `docker-compose.yml` (app + optional redis para cache)
- [ ] Testar em container
- **Arquivos**:
  - `Dockerfile`
  - `docker-compose.yml`
  - `.dockerignore`

#### **10. Rate Limiting**
- [ ] Usar `Flask-Limiter` (simples)
- [ ] 100 req/min por IP
- [ ] 500 concurrent uploads max
- **Arquivo**: `app.py` + `requirements.txt`

```python
from flask_limiter import Limiter
limiter = Limiter(app, key_func=get_remote_address)

@app.route('/api/analyze-text', methods=['POST'])
@limiter.limit("100 per minute")
def analyze_text():
    pass
```

#### **11. Frontend: Indicador de Carregamento**
- [ ] Melhorar `static/script.js` com spinner
- [ ] Mostrar progresso de upload (% completo)
- [ ] Retry automático em caso de erro
- **Arquivo**: `static/script.js`

#### **12. Documentação: Jupyter Notebook**
- [ ] Criar `examples.ipynb` com exemplos práticos
- [ ] Explicar cada métrica com exemplos
- [ ] Mostrar workflow completo
- **Arquivo**: `examples.ipynb` (novo)

---

## 🎯 Melhorias Estruturais (Médio Prazo, 2-4 semanas)

### **Phase A: Persistência de Dados**

#### **13. SQLite Database** (alternativa: PostgreSQL)
- [ ] Migrate from filesystem to DB
- Schemas:
  - `documents` (id, filename, corpus, created_at)
  - `metrics` (doc_id, metric_name, value)
  - `analyses` (id, doc_id, classification, timestamp)
- [ ] Criar migrations com Alembic
- **Tecnologia**: SQLAlchemy ORM
- **Arquivos**: 
  - `models.py` (novo)
  - `database.py` (novo)
  - `migrations/` (novo)

#### **14. Async Processing**
- [ ] Para uploads grandes, usar Celery + Redis
- [ ] Background jobs para análise pesada
- [ ] WebSockets para progress updates
- **Tecnologia**: Celery, Redis, websocket

---

### **Phase B: Machine Learning Model**

#### **15. Salvar Modelo Treinado**
- [ ] Em `Phase2Analysis`, treinar e serializar modelo
- [ ] Usar `joblib` ou `pickle`
- [ ] No app.py, usar modelo pré-treinado (não só Groq)
- **Arquivo**: `analysis/lexical_pattern_model.py` + `models/` (novo)

#### **16. Interpretabilidade do Modelo**
- [ ] Feature importance (SHAP, LIME)
- [ ] Explicar decisões
- [ ] Dashboard de modelo

---

### **Phase C: Monitoramento & DevOps**

#### **17. Logging Centralizado**
- [ ] Integrar com ELK Stack (Elasticsearch, Logstash, Kibana)
- [ ] Alternativa: Datadog, New Relic
- [ ] Structured logging (JSON)

#### **18. CI/CD Pipeline**
- [ ] GitHub Actions (`.github/workflows/`)
- [ ] Rodas testes em cada push
- [ ] Build + deploy automático
- **Arquivo**: `.github/workflows/ci.yml` (novo)

#### **19. Monitoring & Alertas**
- [ ] Prometheus metrics
- [ ] Grafana dashboards
- [ ] Alertas em Slack/Discord

---

## 📊 Priorização

| Item | Esforço | Impacto | Prioridade |
|------|---------|--------|-----------|
| Cache | ⭐ | ⭐⭐⭐ | 🔴 P1 |
| Tests | ⭐⭐ | ⭐⭐⭐ | 🔴 P1 |
| Input Validation | ⭐ | ⭐⭐ | 🔴 P1 |
| Rate Limiting | ⭐⭐ | ⭐⭐ | 🟡 P2 |
| Docker | ⭐⭐ | ⭐⭐⭐ | 🟡 P2 |
| Export Endpoint | ⭐⭐ | ⭐⭐ | 🟡 P2 |
| Database | ⭐⭐⭐ | ⭐⭐⭐ | 🟡 P2 |
| Async | ⭐⭐⭐ | ⭐⭐ | 🟢 P3 |
| ML Model | ⭐⭐⭐⭐ | ⭐⭐⭐ | 🟢 P3 |
| CI/CD | ⭐⭐ | ⭐⭐ | 🟢 P3 |

---

## 📝 Sprint Planning

### **Sprint 1** (1 semana)
1. [x] Fix requirements.txt (versões pinadas)
2. [x] .env.example melhorado
3. [x] Config validation
4. [x] Health check endpoint
5. [x] Makefile
6. [x] ARCHITECTURE.md
7. [x] API.md
8. [ ] Basic pytest setup

### **Sprint 2** (1 semana)
9. [ ] Cache system
10. [ ] Input validation robusta
11. [ ] Logging contextual
12. [ ] Export endpoint
13. [ ] 10+ unit tests

### **Sprint 3** (1 semana)
14. [ ] Docker setup
15. [ ] Rate limiting
16. [ ] Performance metrics
17. [ ] Environment configs

### **Sprint 4+** (Backlog)
18. [ ] Database migration
19. [ ] Async processing
20. [ ] CI/CD pipeline
21. [ ] ML model integration

---

## 🔗 Quick Start Links

- **Setup**: `make setup`
- **Run**: `make run` ou `make run-batch`
- **Test**: `make test`
- **Health**: `curl http://localhost:5000/api/health`
- **Docs**: 
  - [ARCHITECTURE.md](ARCHITECTURE.md) — Visão técnica completa
  - [API.md](API.md) — Endpoints REST
  - [README.md](README.md) — Usuário final

---

## 💬 Feedback & Discussion

- Abrir issues no GitHub
- Discussões em pull requests
- Updates neste arquivo conforme progresso
