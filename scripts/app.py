"""
app.py — MICA Classificador Web
Análise local de origem de texto (HUMANO / IA / HÍBRIDO)
Com integração Groq API (gratuita)

Uso:
    python scripts/app.py
    ou
    mica-web  (após pip install -e .)
"""

import os
import sys
import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict

# Carregar variáveis de ambiente do .env
from dotenv import load_dotenv
load_dotenv()

# Adicionar src ao path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from mica_motor.utils.logger import get_logger

# Importações sob demanda para evitar lentidão
try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False

log = get_logger("MICA.app")

# ═════════════════════════════════════════════════════════════════════
# CONFIGURAÇÃO FLASK
# ═════════════════════════════════════════════════════════════════════

# Diretórios relativos à raiz do projeto
project_root = Path(__file__).parent.parent
template_dir = project_root / "templates"
static_dir = project_root / "static"

app = Flask(__name__, 
           template_folder=str(template_dir),
           static_folder=str(static_dir))

app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500 MB
app.config['UPLOAD_FOLDER'] = (project_root / "uploads").absolute()
app.config['RESULTS_FOLDER'] = (project_root / "results").absolute()

# Criar pastas necessárias
app.config['UPLOAD_FOLDER'].mkdir(parents=True, exist_ok=True)
app.config['RESULTS_FOLDER'].mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx', 'doc'}

# ═════════════════════════════════════════════════════════════════════
# CLIENTE GROQ
# ═════════════════════════════════════════════════════════════════════

if HAS_GROQ:
    api_key = os.getenv('GROQ_API_KEY', '')
    if not api_key:
        log.warning("⚠️  GROQ_API_KEY não configurada. Classificação desativada.")
        HAS_GROQ = False
    else:
        client = Groq(api_key=api_key)

# ═════════════════════════════════════════════════════════════════════
# UTILITÁRIOS
# ═════════════════════════════════════════════════════════════════════

def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def read_file_content(filepath: Path) -> str:
    """Lê conteúdo de arquivo suportado com logging detalhado"""
    log.info(f"Lendo arquivo: {filepath.name} ({filepath.stat().st_size / 1024:.1f} KB)")
    
    try:
        if filepath.suffix.lower() == '.pdf':
            # Estratégia 1: PyMuPDF (mais confiável)
            try:
                import fitz
                log.info(f"  ✓ Usando PyMuPDF (fitz)")
                pdf_doc = fitz.open(str(filepath))
                text_list = []
                
                for page_num, page in enumerate(pdf_doc):
                    text = page.get_text()
                    if text.strip():
                        text_list.append(text)
                        log.debug(f"    Página {page_num + 1}: {len(text.split())} palavras")
                
                result = "\n\n".join(text_list)
                word_count = len(result.split())
                log.info(f"  ✓ PDF lido: {word_count} palavras")
                
                if word_count == 0:
                    log.warning(f"  ⚠️  PDF vazio ou com imagens sem texto")
                    return ""
                
                return result
            
            except ImportError:
                log.warning("  ✗ PyMuPDF não disponível, tentando pypdf...")
            except Exception as e:
                log.warning(f"  ✗ Erro com PyMuPDF: {e}, tentando pypdf...")
            
            # Estratégia 2: pypdf (fallback)
            try:
                from pypdf import PdfReader
                log.info(f"  ✓ Usando pypdf")
                reader = PdfReader(str(filepath))
                text_list = []
                
                for page_num, page in enumerate(reader.pages):
                    text = page.extract_text() or ""
                    if text.strip():
                        text_list.append(text)
                        log.debug(f"    Página {page_num + 1}: {len(text.split())} palavras")
                
                result = "\n\n".join(text_list)
                word_count = len(result.split())
                log.info(f"  ✓ PDF lido: {word_count} palavras")
                
                if word_count == 0:
                    log.warning(f"  ⚠️  PDF vazio ou com imagens sem texto")
                    return ""
                
                return result
            
            except ImportError:
                log.error("  ✗ Nenhuma biblioteca PDF instalada (pip install pymupdf pypdf)")
                return ""
            except Exception as e:
                log.error(f"  ✗ Erro ao ler PDF: {e}")
                return ""
        
        elif filepath.suffix.lower() in ['.docx', '.doc']:
            log.info(f"  ✓ Lendo DOCX...")
            try:
                from docx import Document
                docx = Document(str(filepath))
                result = "\n".join(p.text for p in docx.paragraphs if p.text.strip())
                word_count = len(result.split())
                log.info(f"  ✓ DOCX lido: {word_count} palavras")
                return result
            except Exception as e:
                log.error(f"  ✗ Erro ao ler DOCX: {e}")
                return ""
        
        elif filepath.suffix.lower() == '.txt':
            log.info(f"  ✓ Lendo TXT...")
            result = filepath.read_text(encoding='utf-8', errors='ignore')
            word_count = len(result.split())
            log.info(f"  ✓ TXT lido: {word_count} palavras")
            return result
    
    except Exception as e:
        log.error(f"✗ Erro genérico ao ler {filepath.name}: {e}")
        return ""


def calculate_metrics(text: str) -> Dict:
    """Calcula métricas linguísticas básicas com logging detalhado"""
    if not text:
        log.warning("Texto vazio recebido em calculate_metrics")
        return {}
    
    word_count = len(text.split())
    log.info(f"Iniciando extração de métricas: {word_count} palavras")
    
    # Imports sob demanda
    from mica_motor.pipeline.preprocessor import TextPreprocessor
    from mica_motor.pipeline.extractor import MetricsExtractor
    from mica_motor.pipeline.loader import Document
    from mica_motor.utils.config import Config
    
    try:
        cfg = Config()
        preprocessor = TextPreprocessor(cfg)
        extractor = MetricsExtractor(cfg)
        
        # Criar documento
        doc = Document(
            doc_id=str(uuid.uuid4())[:8],
            corpus="analysis",
            filename="doc",
            raw_text=text
        )
        log.debug(f"  ✓ Documento criado")
        
        # Pré-processar
        docs = preprocessor.process_all([doc])
        if not docs:
            log.error("  ✗ Preprocessador retornou lista vazia")
            return {}
        
        doc = docs[0]
        log.debug(f"  ✓ Pré-processamento concluído: {len(doc.tokens)} tokens")
        
        # Extrair métricas
        import pandas as pd
        df = extractor.extract_all([doc])
        if df is None or df.empty:
            log.error("  ✗ Extractor retornou DataFrame vazio")
            return {}
        
        metrics = df.iloc[0].to_dict()
        log.info(f"  ✓ Métricas extraídas com sucesso")
        log.debug(f"    word_count={metrics.get('word_count')}, "
                  f"mtld={metrics.get('mtld')}, "
                  f"connective_density={metrics.get('connective_density')}")
        
        # Converter para tipos base Python
        return {k: (float(v) if isinstance(v, (int, float)) else str(v)) 
                for k, v in metrics.items()}
    except Exception as e:
        log.error(f"  ✗ Erro ao calcular métricas: {e}", exc_info=True)
        return {}


def classify_with_groq(text: str, metrics: Dict) -> Dict:
    """Classifica texto usando Groq API"""
    if not HAS_GROQ:
        return {
            "class": "UNKNOWN",
            "confidence": 0.0,
            "scores": {"human": 0.0, "ai": 0.0, "hybrid": 0.0},
            "explanation": "API Groq não configurada"
        }
    
    if not text or len(text) < 50:
        return {
            "class": "UNKNOWN",
            "confidence": 0.0,
            "scores": {"human": 0.0, "ai": 0.0, "hybrid": 0.0},
            "explanation": "Texto muito curto para análise"
        }
    
    # Formatar métricas para análise forense
    word_count = metrics.get('word_count', 0)
    sent_count = metrics.get('sentence_count', 0)
    mtld = metrics.get('mtld', 0)
    ttr = metrics.get('type_token_ratio', 0)
    flesch_k = metrics.get('flesch_kincaid_grade', 0)
    flesch_ease = metrics.get('flesch_reading_ease', 0)
    connective_density = metrics.get('connective_density', 0)
    avg_sent_len = word_count / sent_count if sent_count > 0 else 0
    
    metrics_text = f"""
╔═══════════════════════════════════════════════════════════════════════════╗
║ ANÁLISE FORENSE — MÉTRICAS LINGUÍSTICAS ESPECIALIZADAS                  ║
╚═══════════════════════════════════════════════════════════════════════════╝

📊 COMPLEJIDADE ESTRUTURAL:
├─ Palavras: {word_count} | Sentenças: {sent_count}
├─ Comprimento médio de sentença: {avg_sent_len:.2f} palavras
│  └─ Padrão AI: 12-16 (muito consistente) | Padrão Humano: 10-20 (variável)
├─ Flesch-Kincaid Grade: {flesch_k:.2f}
│  └─ Padrão AI: 11-14 (mais linear) | Padrão Humano: 8-18 (mais variado)
└─ Flesch Reading Ease: {flesch_ease:.2f}
   └─ Padrão AI: 50-70 (moderado) | Padrão Humano: 30-90 (muito variável)

🧬 DIVERSIDADE LEXICAL:
├─ MTLD (Lexical Diversity): {mtld:.4f}
│  └─ Padrão AI: 0.45-0.65 (mais previsível) | Padrão Humano: 0.70+ (criativo)
└─ TTR (Type-Token Ratio): {ttr:.4f}
   └─ Padrão AI: 0.30-0.50 (repetitivo) | Padrão Humano: 0.50-0.80+ (variado)

🔗 CONECTIVIDADE:
└─ Densidade de Conectivos: {connective_density:.2f}%
   └─ Padrão AI: 3-5% (conectores automáticos) | Padrão Humano: 2-4% (naturais)

🎯 INDICADORES DE IA:
✓ Sentenças extremamente uniformes (desvio padrão <15%)
✓ Ausência de contrações, gírias, ou marcadores pessoais
✓ Transições excessivamente suaves entre parágrafos
✓ Falta de momentos de hesitação ou auto-correção
✓ Estrutura argumentativa rigidamente lógica
✓ Vocabulário academicamente elevado porém genérico
✓ Ausência de idiomatismos ou expressões regionais

🎯 INDICADORES DE HUMANO:
✓ Variação natural de complexidade entre sentenças
✓ Presença de contrações, gírias ou marcadores regionais
✓ Rastreabilidade de pensamento (ideias não-lineares)
✓ Momentos de hesitação ou reformulação
✓ Passionalidade ou opinião pessoal explícita
✓ Vocabulário mais concreto com termos específicos
✓ Inconsistências menores e redundâncias naturais
"""
    
    prompt = f"""TAREFA: Você é um ESPECIALISTA FORENSE em detecção de origem de textos com certificação em:
• Análise Linguística Computacional
• Detecção de IA Generativa
• Estilometria Forense
• Padrões de Processamento de Linguagem Natural

Sua missão: Classificar o texto HUMANO/AI/HYBRID com base em MICROPADRÕES LINGUÍSTICOS.

{metrics_text}

╔═══════════════════════════════════════════════════════════════════════════╗
║ TEXTO A ANALISAR (primeiros 3000 caracteres)                             ║
╚═══════════════════════════════════════════════════════════════════════════╝
{text[:3000]}

╔═══════════════════════════════════════════════════════════════════════════╗
║ PROTOCOLO DE CLASSIFICAÇÃO                                               ║
╚═══════════════════════════════════════════════════════════════════════════╝

INSTRUÇÕES:
1. Analise CADA métrica apresentada acima
2. Identifique MICROPADRÕES (variações não-lineares, hesitações, idiomatismos)
3. Procure ANOMALIAS (uniformidade excessiva = IA, variação caótica = Humano)
4. Calcule SCORES baseado em evidências:
   - HUMAN: Se apresentar variação natural, idiomatismos, traços pessoais
   - AI: Se apresentar padrões lineares, uniformidade excessiva, falta de idiomatismos
   - HYBRID: Se apresentar mistura de características

5. CONFIANÇA: Baseada em força das evidências (0.5-0.99)

RESPONDA EM JSON VÁLIDO (EXATAMENTE ESTE FORMATO):
{{
  "class": "HUMAN|AI|HYBRID",
  "confidence": 0.XX,
  "scores": {{
    "human": 0.XX,
    "ai": 0.XX,
    "hybrid": 0.XX
  }},
  "key_indicators": ["indicador1", "indicador2", "indicador3", "indicador4"],
  "linguistic_patterns": "Descrição técnica de padrões encontrados",
  "metric_analysis": "Análise específica das métricas quantitativas",
  "forensic_conclusion": "Conclusão forense especializada (2-3 sentenças)"
}}

⚠️ CRÍTICO: Responda APENAS com JSON válido, sem texto adicional."""
    
    prompt_continued = f"""TAREFA: Você é um ESPECIALISTA FORENSE em detecção de origem de textos com certificação em:
• Análise Linguística Computacional
• Detecção de IA Generativa
• Estilometria Forense
• Padrões de Processamento de Linguagem Natural

Sua missão: Classificar o texto HUMANO/AI/HYBRID com base em MICROPADRÕES LINGUÍSTICOS.

{metrics_text}

╔═══════════════════════════════════════════════════════════════════════════╗
║ TEXTO A ANALISAR (primeiros 3000 caracteres)                             ║
╚═══════════════════════════════════════════════════════════════════════════╝
{text[:3000]}

╔═══════════════════════════════════════════════════════════════════════════╗
║ PROTOCOLO DE CLASSIFICAÇÃO                                               ║
╚═══════════════════════════════════════════════════════════════════════════╝

INSTRUÇÕES:
1. Analise CADA métrica apresentada acima
2. Identifique MICROPADRÕES (variações não-lineares, hesitações, idiomatismos)
3. Procure ANOMALIAS (uniformidade excessiva = IA, variação caótica = Humano)
4. Calcule SCORES baseado em evidências:
   - HUMAN: Se apresentar variação natural, idiomatismos, traços pessoais
   - AI: Se apresentar padrões lineares, uniformidade excessiva, falta de idiomatismos
   - HYBRID: Se apresentar mistura de características

5. CONFIANÇA: Baseada em força das evidências (0.5-0.99)

RESPONDA EM JSON VÁLIDO (EXATAMENTE ESTE FORMATO):
{{
  "class": "HUMAN|AI|HYBRID",
  "confidence": 0.XX,
  "scores": {{
    "human": 0.XX,
    "ai": 0.XX,
    "hybrid": 0.XX
  }},
  "key_indicators": ["indicador1", "indicador2", "indicador3", "indicador4"],
  "linguistic_patterns": "Descrição técnica de padrões encontrados",
  "metric_analysis": "Análise específica das métricas quantitativas",
  "forensic_conclusion": "Conclusão forense especializada (2-3 sentenças)"
}}

⚠️ CRÍTICO: Responda APENAS com JSON válido, sem texto adicional."""
    
    try:
        message = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt_continued}]
        )
        
        response = message.choices[0].message.content
        
        # Extrair JSON
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                result = json.loads(response[json_start:json_end])
                # Garantir que tem todos os campos esperados
                if 'key_indicators' not in result:
                    result['key_indicators'] = []
                if 'linguistic_patterns' not in result:
                    result['linguistic_patterns'] = ""
                if 'metric_analysis' not in result:
                    result['metric_analysis'] = ""
                if 'forensic_conclusion' not in result:
                    result['forensic_conclusion'] = ""
                return result
        except Exception as parse_error:
            log.warning(f"Erro ao fazer parse JSON da resposta Groq: {parse_error}")
            log.debug(f"Resposta bruta: {response[:500]}")
        
        # Se chegou aqui, não conseguiu fazer parse
        log.warning("Não foi possível extrair JSON válido da resposta Groq")
        
        return {
            "class": "UNKNOWN",
            "confidence": 0.5,
            "scores": {"human": 0.3, "ai": 0.3, "hybrid": 0.4},
            "explanation": "Erro ao processar resposta",
            "key_indicators": [],
            "linguistic_patterns": "Erro na análise",
            "metric_analysis": "",
            "forensic_conclusion": "Falha ao processar dados"
        }
        
    except Exception as e:
        log.error(f"Erro Groq: {e}")
        return {
            "class": "ERROR",
            "confidence": 0.0,
            "scores": {"human": 0.0, "ai": 0.0, "hybrid": 0.0},
            "explanation": f"Erro: {str(e)[:50]}",
            "key_indicators": [],
            "linguistic_patterns": str(e),
            "metric_analysis": "",
            "forensic_conclusion": "Sistema indisponível"
        }

# ═════════════════════════════════════════════════════════════════════
# ROTAS
# ═════════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')


@app.route('/api/status')
def api_status():
    """Status da API"""
    return jsonify({
        "status": "online",
        "has_groq_api": HAS_GROQ,
        "version": "1.0"
    }), 200


@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Upload e análise de arquivos"""
    if 'files' not in request.files:
        return jsonify({"error": "Nenhum arquivo"}), 400
    
    files = request.files.getlist('files')
    results = []
    
    for file in files:
        if not file or not allowed_file(file.filename):
            continue
        
        filename = secure_filename(file.filename)
        unique_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}_{filename}"
        filepath = app.config['UPLOAD_FOLDER'] / unique_name
        file.save(filepath)
        
        try:
            # Ler arquivo
            text = read_file_content(filepath)
            if not text:
                results.append({
                    "filename": file.filename,
                    "status": "error",
                    "error": "Falha ao ler arquivo"
                })
                continue
            
            # Calcular métricas
            metrics = calculate_metrics(text)
            
            # Classificar
            classification = classify_with_groq(text, metrics)
            
            results.append({
                "filename": file.filename,
                "status": "success",
                "metrics": metrics,
                "classification": classification
            })
        except Exception as e:
            log.error(f"Erro ao processar {filename}: {e}")
            results.append({
                "filename": file.filename,
                "status": "error",
                "error": str(e)
            })
    
    return jsonify({
        "timestamp": datetime.now().isoformat(),
        "total": len(files),
        "results": results
    }), 200


@app.route('/api/analyze-text', methods=['POST'])
def analyze_text():
    """Análise de texto direto"""
    data = request.get_json()
    text = (data.get('text') or '').strip()
    
    if len(text) < 50:
        return jsonify({"error": "Mínimo 50 caracteres"}), 400
    
    try:
        metrics = calculate_metrics(text)
        classification = classify_with_groq(text, metrics)
        
        return jsonify({
            "status": "success",
            "metrics": metrics,
            "classification": classification
        }), 200
    except Exception as e:
        log.error(f"Erro: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/batch-analyze', methods=['POST'])
def batch_analyze():
    """Análise em lote"""
    data = request.get_json()
    texts = data.get('texts', [])
    
    results = []
    for i, text in enumerate(texts):
        if len(text.strip()) < 50:
            results.append({"index": i, "error": "Muito curto"})
            continue
        
        try:
            metrics = calculate_metrics(text)
            classification = classify_with_groq(text, metrics)
            results.append({
                "index": i,
                "status": "success",
                "metrics": metrics,
                "classification": classification
            })
        except Exception as e:
            results.append({"index": i, "error": str(e)})
    
    return jsonify({"total": len(texts), "results": results}), 200


# ═════════════════════════════════════════════════════════════════════
# ERROR HANDLERS
# ═════════════════════════════════════════════════════════════════════

@app.errorhandler(413)
def too_large(e):
    return jsonify({"error": "Arquivo muito grande"}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Rota não encontrada"}), 404

@app.errorhandler(500)
def server_error(e):
    log.error(f"Erro: {e}")
    return jsonify({"error": "Erro interno"}), 500


# ═════════════════════════════════════════════════════════════════════
# MAIN
# ═════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    log.info("\n" + "=" * 80)
    log.info("║" + " " * 78 + "║")
    log.info("║" + "MICA CLASSIFICADOR — Web App Flask".center(78) + "║")
    log.info("║" + " " * 78 + "║")
    log.info("=" * 80)
    
    log.info(f"📁 Upload: {app.config['UPLOAD_FOLDER']}")
    log.info(f"🔌 Groq API: {'✓ ATIVO' if HAS_GROQ else '✗ INATIVO'}")
    log.info(f"🌐 Server: http://localhost:5000")
    log.info("=" * 80 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
"""
app.py
Aplicação Flask para MICA Classificador — Análise de Origem de Textos
Análise local: métricas linguísticas + classificação via Claude API
"""

import os
import sys
import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple

# Adicionar projeto ao path
sys.path.insert(0, str(Path(__file__).parent))

from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import pandas as pd

# Importar do pipeline existente
from mica_motor.pipeline.loader import CorpusLoader, Document
from mica_motor.pipeline.preprocessor import TextPreprocessor
from mica_motor.pipeline.extractor import MetricsExtractor
from mica_motor.utils.config import Config
from mica_motor.utils.logger import get_logger

# Importar cliente Groq
try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False

log = get_logger("MICA.app")

# ═════════════════════════════════════════════════════════════════════
# CONFIGURAÇÃO FLASK
# ═════════════════════════════════════════════════════════════════════

app = Flask(__name__, 
           template_folder='templates',
           static_folder='static')

app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500 MB
app.config['UPLOAD_FOLDER'] = Path('./uploads').absolute()
app.config['RESULTS_FOLDER'] = Path('./results').absolute()

# Criar pastas necessárias
app.config['UPLOAD_FOLDER'].mkdir(parents=True, exist_ok=True)
app.config['RESULTS_FOLDER'].mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx', 'doc'}

# ═════════════════════════════════════════════════════════════════════
# INICIALIZAÇÃO
# ═════════════════════════════════════════════════════════════════════

cfg = Config()
# Não carregar todos os documentos automaticamente - carregar sob demanda
# loader = CorpusLoader(cfg)  
preprocessor = TextPreprocessor(cfg)
extractor = MetricsExtractor(cfg)

if HAS_GROQ:
    api_key = os.getenv('GROQ_API_KEY', '')
    if not api_key:
        log.warning("⚠️  GROQ_API_KEY não configurada. Classificação desativada.")
        HAS_GROQ = False
    else:
        client = Groq(api_key=api_key)


# ═════════════════════════════════════════════════════════════════════
# UTILITÁRIOS
# ═════════════════════════════════════════════════════════════════════

def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def classify_text_with_groq(text: str, metrics: Dict) -> Dict:
    """
    Envia texto + métricas para Groq fazer classificação.
    Retorna: {"class": "HUMAN|AI|HYBRID", "confidence": 0.95, "scores": {...}, "explanation": "..."}
    """
    if not HAS_GROQ:
        return {
            "class": "UNKNOWN",
            "confidence": 0.0,
            "scores": {"human": 0.0, "ai": 0.0, "hybrid": 0.0},
            "explanation": "API Groq não configurada"
        }

    # Formatação de métricas para o prompt
    metrics_text = f"""
MÉTRICAS LINGUÍSTICAS:
- Contagem de palavras: {metrics.get('word_count', 0)}
- Contagem de sentenças: {metrics.get('sentence_count', 0)}
- MTLD (Diversidade Lexical): {metrics.get('mtld', 0):.3f}
- TTR (Type-Token Ratio): {metrics.get('type_token_ratio', 0):.3f}
- Flesch-Kincaid Grade: {metrics.get('flesch_kincaid_grade', 0):.2f}
- Flesch Reading Ease: {metrics.get('flesch_reading_ease', 0):.2f}
- Comprimento médio de sentença: {metrics.get('avg_sentence_len', 0):.2f}
- Comprimento médio de parágrafo: {metrics.get('avg_paragraph_len', 0):.2f}
- Densidade de conectivos: {metrics.get('connective_density', 0):.3f}%
- Polaridade de sentimento: {metrics.get('sentiment_polarity', 0):.3f}
- Subjetividade: {metrics.get('sentiment_subjectivity', 0):.3f}
"""

    prompt = f"""Você é um especialista forense em detecção de texto gerado por IA vs humano.

{metrics_text}

TEXTO A ANALISAR:
\"\"\"
{text[:3000]}
\"\"\"

Classifique este texto como:
1. HUMAN - Escrito por humano
2. AI - Gerado por IA
3. HYBRID - Mistura de humano e IA

Responda em JSON válido com EXATAMENTE esta estrutura:
{{
  "class": "HUMAN|AI|HYBRID",
  "confidence": 0.0-1.0,
  "scores": {{"human": 0.0-1.0, "ai": 0.0-1.0, "hybrid": 0.0-1.0}},
  "explanation": "Explicação forense detalhada",
  "key_indicators": ["indicador1", "indicador2", "indicador3"]
}}

Justifique baseado nas métricas e características do texto."""

    try:
        message = client.chat.completions.create(
            model="mixtral-8x7b-32768",  # Modelo gratuito do Groq
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = message.choices[0].message.content
        
        # Extrair JSON da resposta
        try:
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            json_str = response_text[json_start:json_end]
            result = json.loads(json_str)
            return result
        except json.JSONDecodeError:
            log.warning(f"Erro ao parsear resposta Groq: {response_text}")
            return {
                "class": "UNKNOWN",
                "confidence": 0.5,
                "scores": {"human": 0.5, "ai": 0.5, "hybrid": 0.0},
                "explanation": "Erro ao processar resposta da IA"
            }
            
    except Exception as e:
        log.error(f"Erro ao chamar Groq API: {e}")
        return {
            "class": "ERROR",
            "confidence": 0.0,
            "scores": {"human": 0.0, "ai": 0.0, "hybrid": 0.0},
            "explanation": f"Erro na API: {str(e)}"
        }


def process_document(filepath: Path) -> Dict:
    """
    Processa um documento: extrai text, calcula métricas, classifica.
    """
    result = {
        "filename": filepath.name,
        "status": "processing",
        "metrics": None,
        "classification": None,
        "error": None
    }

    try:
        # Ler arquivo diretamente
        if filepath.suffix.lower() == '.pdf':
            import fitz  # PyMuPDF
            pdf_doc = fitz.open(str(filepath))
            text = "\n\n".join(page.get_text() for page in pdf_doc)
        elif filepath.suffix.lower() in ['.docx', '.doc']:
            from docx import Document as DocxDocument
            docx_doc = DocxDocument(str(filepath))
            text = "\n".join(para.text for para in docx_doc.paragraphs)
        elif filepath.suffix.lower() == '.txt':
            text = filepath.read_text(encoding='utf-8', errors='ignore')
        else:
            result["error"] = f"Formato não suportado: {filepath.suffix}"
            result["status"] = "error"
            return result

        # Criar documento
        doc = Document(
            doc_id=str(uuid.uuid4())[:8],
            corpus="upload",
            filename=filepath.name,
            raw_text=text
        )

        # Pré-processar
        docs_processed = preprocessor.process_all([doc])
        if not docs_processed:
            result["error"] = "Falha ao pré-processar documento"
            result["status"] = "error"
            return result

        doc = docs_processed[0]

        # Extrair métricas
        df_metrics = extractor.extract_all([doc])
        metrics_dict = df_metrics.iloc[0].to_dict()

        result["metrics"] = {k: (float(v) if isinstance(v, (int, float)) else v) 
                            for k, v in metrics_dict.items()}

        # Classificar com Groq
        result["classification"] = classify_text_with_groq(doc.clean_text, metrics_dict)
        result["status"] = "success"

    except Exception as e:
        result["error"] = str(e)
        result["status"] = "error"
        log.error(f"Erro ao processar {filepath.name}: {e}")

    return result


# ═════════════════════════════════════════════════════════════════════
# ROTAS
# ═════════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    """Página principal."""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Upload e processamento de múltiplos arquivos."""
    if 'files' not in request.files:
        return jsonify({"error": "Nenhum arquivo fornecido"}), 400

    files = request.files.getlist('files')
    
    if not files or all(f.filename == '' for f in files):
        return jsonify({"error": "Nenhum arquivo selecionado"}), 400

    # Criar sessão única para este upload
    session_id = str(uuid.uuid4())[:8]
    session_results = []

    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_name = f"{timestamp}_{uuid.uuid4().hex[:6]}_{filename}"
            
            filepath = app.config['UPLOAD_FOLDER'] / unique_name
            file.save(filepath)

            # Processar documento
            doc_result = process_document(filepath)
            doc_result["upload_name"] = unique_name
            session_results.append(doc_result)

    return jsonify({
        "session_id": session_id,
        "timestamp": datetime.now().isoformat(),
        "total_files": len(files),
        "processed": len(session_results),
        "results": session_results
    }), 200


@app.route('/api/analyze-text', methods=['POST'])
def analyze_text():
    """Análise de texto direto (sem upload)."""
    data = request.get_json()
    text = data.get('text', '').strip()

    if not text:
        return jsonify({"error": "Texto não fornecido"}), 400

    if len(text) < 50:
        return jsonify({"error": "Texto muito curto (mínimo 50 caracteres)"}), 400

    try:
        # Simular documento
        doc = Document(
            doc_id=str(uuid.uuid4())[:8],
            filename="texto_direto",
            corpus="direct",
            raw_text=text
        )

        # Pré-processar
        docs_processed = preprocessor.process_all([doc])
        if not docs_processed:
            return jsonify({"error": "Erro ao pré-processar texto"})
        
        doc = docs_processed[0]

        # Extrair métricas
        df_metrics = extractor.extract_all([doc])
        metrics_dict = df_metrics.iloc[0].to_dict()

        # Classificar
        classification = classify_text_with_groq(text, metrics_dict)

        return jsonify({
            "status": "success",
            "metrics": {k: (float(v) if isinstance(v, (int, float)) else v) 
                       for k, v in metrics_dict.items()},
            "classification": classification
        }), 200

    except Exception as e:
        log.error(f"Erro na análise de texto: {e}")
        return jsonify({"error": str(e), "status": "error"}), 500


@app.route('/api/status')
def api_status():
    """Status da API e configurações."""
    return jsonify({
        "status": "online",
        "has_groq_api": HAS_GROQ,
        "upload_folder": str(app.config['UPLOAD_FOLDER']),
        "results_folder": str(app.config['RESULTS_FOLDER']),
        "max_file_size_mb": app.config['MAX_CONTENT_LENGTH'] / (1024 * 1024)
    }), 200


@app.route('/api/health')
def api_health():
    """Health check com diagnóstico detalhado."""
    from mica_motor.utils.config import Config
    from datetime import datetime
    
    cfg = Config()
    checks = {
        "timestamp": datetime.now().isoformat(),
        "flask": "✓",
        "groq_api": "✓" if HAS_GROQ else "✗",
        "output_dir": "✓" if cfg.output_dir.exists() else "⚠ (criado)",
        "corpus_a": "✓" if cfg.corpus_a.exists() else "✗",
        "corpus_b": "✓" if cfg.corpus_b.exists() else "✗",
        "corpus_c": "✓" if cfg.corpus_c.exists() else "✗",
    }
    
    healthy = all(v == "✓" for v in checks.values() if isinstance(v, str) and v.startswith("✓"))
    
    return jsonify({
        "status": "healthy" if healthy else "degraded",
        "checks": checks,
        "warnings": [
            "GROQ_API_KEY não configurada" if not HAS_GROQ else None,
            "Corpus A não encontrado" if not cfg.corpus_a.exists() else None,
            "Corpus B não encontrado" if not cfg.corpus_b.exists() else None,
            "Corpus C não encontrado" if not cfg.corpus_c.exists() else None,
        ]
    }), 200


@app.route('/api/export/<session_id>')
def export_results(session_id):
    """Exportar resultados em CSV."""
    # TODO: Implementar exportação
    return jsonify({"error": "Não implementado ainda"}), 501


# ═════════════════════════════════════════════════════════════════════
# PIPELINE CUSTOMIZADO
# ═════════════════════════════════════════════════════════════════════

@app.route('/api/batch-analyze', methods=['POST'])
def batch_analyze():
    """
    Análise em lote de múltiplos textos fornecidos como JSON.
    POST: {"texts": ["texto1", "texto2", ...]}
    """
    data = request.get_json()
    texts = data.get('texts', [])

    if not texts:
        return jsonify({"error": "Lista de textos não fornecida"}), 400

    results = []
    for i, text in enumerate(texts):
        if len(text.strip()) < 50:
            results.append({"index": i, "error": "Texto muito curto"})
            continue

        try:
            doc = Document(
                doc_id=f"batch_{i}",
                filename=f"texto_{i}",
                corpus="batch",
                raw_text=text
            )
            docs_processed = preprocessor.process_all([doc])
            if not docs_processed:
                results.append({"index": i, "error": "Erro ao pré-processar"})
                continue
            
            doc = docs_processed[0]
            df_metrics = extractor.extract_all([doc])
            metrics_dict = df_metrics.iloc[0].to_dict()
            classification = classify_text_with_groq(text, metrics_dict)

            results.append({
                "index": i,
                "status": "success",
                "metrics": {k: (float(v) if isinstance(v, (int, float)) else v) 
                           for k, v in metrics_dict.items()},
                "classification": classification
            })
        except Exception as e:
            results.append({"index": i, "error": str(e)})

    return jsonify({"total": len(texts), "results": results}), 200


# ═════════════════════════════════════════════════════════════════════
# ERROR HANDLERS
# ═════════════════════════════════════════════════════════════════════

@app.errorhandler(413)
def too_large(e):
    return jsonify({"error": "Arquivo muito grande (máximo 500 MB)"}), 413


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Rota não encontrada"}), 404


@app.errorhandler(500)
def server_error(e):
    log.error(f"Erro servidor: {e}")
    return jsonify({"error": "Erro interno do servidor"}), 500


# ═════════════════════════════════════════════════════════════════════
# MAIN
# ═════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    from mica_motor.utils.config import Config
    
    log.info("\n" + "=" * 80)
    log.info("║" + " " * 78 + "║")
    log.info("║" + "MICA CLASSIFICADOR — Web App Flask".center(78) + "║")
    log.info("║" + " " * 78 + "║")
    log.info("=" * 80)
    
    # Validar configuração
    cfg = Config()
    if not cfg.validate():
        log.error("❌ Falha na validação de configuração. Abortando...")
        exit(1)
    
    log.info(f"📁 Upload folder: {app.config['UPLOAD_FOLDER']}")
    log.info(f"📊 Results folder: {app.config['RESULTS_FOLDER']}")
    log.info(f"🔌 Groq API: {'✓ ATIVO' if HAS_GROQ else '✗ INATIVO'}")
    log.info(f"🌐 Server: http://localhost:5000")
    log.info(f"📋 Health check: http://localhost:5000/api/health")
    log.info("=" * 80 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=True)
