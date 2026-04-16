# 🚀 MICA Classificador — Guia de Início Rápido

## Em 5 Minutos

### Passo 1️⃣: Setup Automático

**Windows:**
```bash
python setup.py
```

**Linux/Mac:**
```bash
python3 setup.py
```

O script vai:
- ✓ Criar ambiente virtual
- ✓ Instalar dependências
- ✓ Pedir sua API key do Claude
- ✓ Validar tudo

### Passo 2️⃣: Obter API Key

1. Acesse: https://console.groq.com/keys
2. Crie uma nova chave API (GRATUITA!)
3. Copie a chave (começa com `gsk_`)

Durante o setup, você será solicitado a colar esta chave.

### Passo 3️⃣: Iniciar Servidor

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
bash run.sh
```

Você verá:
```
╔════════════════════════════════════════════════════════════╗
║  MICA Classificador - Iniciando Servidor                  ║
╚════════════════════════════════════════════════════════════╝

[OK] Iniciando MICA Classificador...
[URL] Abra seu navegador em: http://localhost:5000
```

### Passo 4️⃣: Usar a Aplicação

1. Abra seu navegador: **http://localhost:5000**
2. Veja a interface profissional com tema forense escuro 🎨
3. Escolha uma opção:
   - 📤 **Upload Documentos**: PDFs, DOCX, TXT
   - ✏️ **Texto Direto**: Cole texto
   - 📊 **Análise em Lote**: Múltiplos textos
   - 📈 **Histórico**: Análises anteriores

---

## 📊 O Que Você Verá

```
DOCUMENTO: "meu_artigo.pdf"
├─ STATUS: ✓ Analisado
├─ CLASSIFICAÇÃO: HUMANO
├─ CONFIANÇA: 94%
├─ SCORES:
│  ├─ Humano: 94%  ████████████████████
│  ├─ IA:    4%    ██
│  └─ Híbrido: 2%  █
├─ MÉTRICAS:
│  ├─ Palavras: 1250
│  ├─ MTLD: 0.85 (diversidade alta)
│  ├─ TTR: 0.42 (muito original)
│  └─ Flesch-Kincaid: 12.3 (complexo)
└─ ANÁLISE:
   "Texto apresenta características claras de escrita
    humana: variação lexical natural, estrutura
    fluida, padrões de pontuação inconsistentes
    (típico de humano). Sem marcas de IA."
```

---

## ⚙️ Setup Customizado (Avançado)

Se o script automático não funcionar:

### Manual 1: Ambiente Virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Manual 2: Instalar Dependências

```bash
pip install -r requirements.txt
```

### Manual 3: Configurar API Key

Copie `.env.example` para `.env`:
```bash
cp .env.example .env
```

Edite `.env` e adicione:
```
ANTHROPIC_API_KEY=sk-ant-xxxxx
```

### Manual 4: Iniciar Servidor

```bash
python app.py
```

---

## 🔧 Troubleshooting

### ❌ "Porta 5000 já em uso"

```bash
# Use outra porta
FLASK_PORT=5001 python app.py
```

### ❌ "ANTHROPIC_API_KEY não configurada"

```bash
# Verifique o arquivo .env
cat .env

# Ou configure via variável:
export ANTHROPIC_API_KEY=sk-ant-xxxxx
python app.py
```

### ❌ "Erro ao carregar módulos"

```bash
# Reinstale dependências
pip install --upgrade -r requirements.txt
```

### ❌ "ModuleNotFoundError: No module named 'pipeline'"

```bash
# Certifique-se de estar no diretório correto
cd /caminho/para/mica_motor
python -m venv venv
# Ativar venv
# Then pip install -r requirements.txt
```

---

## 📁 Estrutura de Arquivos

```
mica_motor/
├── app.py                    ← APLICAÇÃO PRINCIPAL
├── setup.py                  ← SETUP AUTOMÁTICO
├── run.bat                   ← INICIAR (Windows)
├── run.sh                    ← INICIAR (Linux/Mac)
├── requirements.txt          ← DEPENDÊNCIAS
├── .env.example              ← TEMPLATE DE CONFIGURAÇÃO
├── templates/
│   └── index.html            ← INTERFACE WEB
├── static/
│   ├── style.css             ← ESTILOS
│   └── script.js             ← LÓGICA DO FRONTEND
├── uploads/                  ← ARQUIVOS ENVIADOS
├── results/                  ← RESULTADOS DE ANÁLISE
├── pipeline/                 ← SEU PIPELINE EXISTENTE
├── analysis/                 ← ANÁLISE ESTATÍSTICA
└── utils/                    ← UTILITÁRIOS
```

---

## 🎯 Próximos Passos

1. ✅ Setup concluído
2. 📤 Envie seus 150 documentos para análise
3. 📊 Exporte resultados em CSV
4. 🔍 Analise padrões de origem dos textos
5. 🚀 Integre com seu pipeline de pesquisa

---

## 💡 Dicas

- **Análise Rápida**: Use "Texto Direto" para testar rapidamente
- **Múltiplos Arquivos**: Selecione vários PDFs de uma vez
- **Histórico**: Vá em "📈 Histórico" para revisar análises antigas
- **Exportar**: Clique "💾 Exportar" para baixar resultado em CSV

---

## Precisa de Ajuda?

1. Verifique `/api/status` para validar conexão
2. Consulte `WEBAPP_README.md` para documentação completa
3. Veja os logs no console do servidor

**Servidor iniciado com sucesso! 🎉**

Aproveite a análise! 🚀
