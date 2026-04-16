/**
 * MICA Classificador — JavaScript Frontend
 * Gerencia upload, análise e exibição de resultados
 */

// ═════════════════════════════════════════════════════════════════════
// CONSTANTS & STATE
// ═════════════════════════════════════════════════════════════════════

const API_BASE = window.location.origin;
const STORAGE_KEY = 'mica_history';

let state = {
    files: [],
    results: [],
    history: JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]'),
    resultCache: {} // Cache para armazenar resultados detalhados
};

const COLORS = {
    human: '#00ff88',
    ai: '#ff6b35',
    hybrid: '#9d4edd'
};

// ═════════════════════════════════════════════════════════════════════
// METRIC DEFINITIONS (para tooltips informativos)
// ═════════════════════════════════════════════════════════════════════

const METRIC_DEFINITIONS = {
    word_count: {
        label: 'Palavras',
        description: 'Total de palavras no documento. Textos humanos e IA têm distribuições variáveis.',
        pattern_human: 'Altamente variável',
        pattern_ai: 'Também variável (depende do prompt)'
    },
    sentence_count: {
        label: 'Sentenças',
        description: 'Número total de sentenças. Usado para calcular métricas derivadas.',
        pattern_human: 'Variável',
        pattern_ai: 'Variável'
    },
    mtld: {
        label: 'MTLD',
        description: 'Diversidade lexical (0-1). MTLD alto = vocabulário variado e criativo. MTLD baixo = vocabulário repetitivo.',
        pattern_human: '0.70+ (criativo, inconsistente)',
        pattern_ai: '0.45-0.65 (previsível, genérico)'
    },
    type_token_ratio: {
        label: 'TTR',
        description: 'Taxa tipo-token: proporção de palavras únicas / total. 0-1 escala.',
        pattern_human: '0.50-0.80+ (muito variado)',
        pattern_ai: '0.30-0.50 (repetitivo)'
    },
    flesch_kincaid_grade: {
        label: 'F-K Grade',
        description: 'Nível de leitura necessário (0-18+). Quanto menor, mais acessível. Quanto maior, mais difícil.',
        pattern_human: '8-18 (variado)',
        pattern_ai: '11-14 (linear e consistente)'
    },
    connective_density: {
        label: 'Conectivos %',
        description: 'Densidade de conectivos formais por 100 palavras (portanto, além disso, no entanto, etc).',
        pattern_human: '2-4% (naturais, ocasionais)',
        pattern_ai: '3-5% (automáticos, frequentes)'
    },
    sentiment_polarity: {
        label: 'Polaridade',
        description: 'Sentimento geral: -1 (negativo) a +1 (positivo). Papers costumam ser neutros (~0).',
        pattern_human: 'Variado',
        pattern_ai: 'Muito neutro'
    },
    sentiment_subjectivity: {
        label: 'Subjetividade',
        description: '0 (objetivo/factual) a 1 (subjetivo/opinativo). IA tende a ser impessoal.',
        pattern_human: '0.4-0.6 (mais pessoal)',
        pattern_ai: '~0.3 (muito impessoal)'
    },
    flesch_reading_ease: {
        label: 'Legibilidade',
        description: '0-100. Quanto maior, mais fácil de ler. 60-70 = padrão. Acima 90 = muito fácil.',
        pattern_human: '30-90 (varia muito)',
        pattern_ai: '50-70 (consistentemente moderado)'
    }
};

// ═════════════════════════════════════════════════════════════════════
// DOM ELEMENTS
// ═════════════════════════════════════════════════════════════════════

const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const fileList = document.getElementById('fileList');
const analyzeBtn = document.getElementById('analyzeBtn');
const fileBadge = document.getElementById('fileBadge');
const resultsSection = document.getElementById('resultsSection');
const resultsList = document.getElementById('resultsList');

const directText = document.getElementById('directText');
const charCount = document.getElementById('charCount');
const analyzeDirectBtn = document.getElementById('analyzeDirectBtn');
const directResult = document.getElementById('directResult');

const batchTexts = document.getElementById('batchTexts');
const analyzeBatchBtn = document.getElementById('analyzeBatchBtn');
const batchResults = document.getElementById('batchResults');

const historicalResults = document.getElementById('historicalResults');
const clearHistoryBtn = document.getElementById('clearHistoryBtn');

const progressModal = document.getElementById('progressModal');
const progressText = document.getElementById('progressText');
const progressFill = document.getElementById('progressFill');
const progressDetail = document.getElementById('progressDetail');

const detailModal = document.getElementById('detailModal');
const detailContent = document.getElementById('detailContent');
const modalClose = document.querySelector('.modal-close');

const tabBtns = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

// ═════════════════════════════════════════════════════════════════════
// INITIALIZATION
// ═════════════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    checkApiStatus();
    loadHistory();
});

function initializeEventListeners() {
    // Upload
    uploadArea.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', handleFileSelect);
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    uploadArea.addEventListener('drop', handleFileDrop);
    analyzeBtn.addEventListener('click', analyzeFiles);

    // Direct Text
    directText.addEventListener('input', updateCharCount);
    analyzeDirectBtn.addEventListener('click', analyzeDirectText);

    // Batch
    analyzeBatchBtn.addEventListener('click', analyzeBatch);

    // Tabs
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    // History
    clearHistoryBtn.addEventListener('click', clearHistory);

    // Modal
    if (modalClose) {
        modalClose.addEventListener('click', () => closeModal(detailModal));
    }
    detailModal.addEventListener('click', (e) => {
        if (e.target === detailModal) closeModal(detailModal);
    });
}

// ═════════════════════════════════════════════════════════════════════
// API FUNCTIONS
// ═════════════════════════════════════════════════════════════════════

async function checkApiStatus() {
    try {
        const response = await fetch(`${API_BASE}/api/status`);
        const data = await response.json();
        
        const statusEl = document.getElementById('api-status');
        if (data.has_groq_api) {
            statusEl.textContent = '✓ API: Conectado';
            statusEl.style.color = '#00ff88';
        } else {
            statusEl.textContent = '⚠ API: Sem Conexão';
            statusEl.style.color = '#ffb703';
        }
    } catch (error) {
        console.error('Erro ao verificar status da API:', error);
        document.getElementById('api-status').textContent = '✗ API: Erro';
    }
}

async function uploadAndAnalyze(formData) {
    showProgress('Enviando arquivos...', 'Por favor aguarde...');

    try {
        const response = await fetch(`${API_BASE}/api/upload`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('Erro no upload');
        }

        const uploadResult = await response.json();
        
        // Atualizar progresso
        progressText.textContent = 'Analisando documentos...';
        progressDetail.textContent = `${uploadResult.processed}/${uploadResult.total_files}`;
        progressFill.style.width = '75%';

        state.results = uploadResult.results;
        displayResults(uploadResult.results);
        saveToHistory(uploadResult.results);

        progressFill.style.width = '100%';
        setTimeout(() => closeModal(progressModal), 500);

    } catch (error) {
        console.error('Erro:', error);
        showError('Erro ao processar arquivos: ' + error.message);
    }
}

async function analyzeTextDirect(text) {
    showProgress('Analisando texto...', 'Enviando para classificação...');

    try {
        const response = await fetch(`${API_BASE}/api/analyze-text`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });

        if (!response.ok) {
            throw new Error('Erro na análise');
        }

        const result = await response.json();
        displayDirectResult(result);
        saveToHistory([{ filename: 'Texto direto', ...result }]);

        closeModal(progressModal);

    } catch (error) {
        console.error('Erro:', error);
        showError('Erro na análise: ' + error.message);
    }
}

async function analyzeBatchTexts(texts) {
    showProgress('Processando lote...', 'Analisando textos...');

    try {
        const response = await fetch(`${API_BASE}/api/batch-analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ texts })
        });

        if (!response.ok) {
            throw new Error('Erro na análise em lote');
        }

        const result = await response.json();
        displayBatchResults(result);
        saveToHistory(result.results);

        closeModal(progressModal);

    } catch (error) {
        console.error('Erro:', error);
        showError('Erro na análise em lote: ' + error.message);
    }
}

// ═════════════════════════════════════════════════════════════════════
// UPLOAD HANDLERS
// ═════════════════════════════════════════════════════════════════════

function handleFileSelect(e) {
    const files = Array.from(e.target.files);
    addFiles(files);
}

function handleFileDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    const files = Array.from(e.dataTransfer.files);
    addFiles(files);
}

function addFiles(newFiles) {
    const validFiles = newFiles.filter(f => isValidFile(f));
    state.files = [...state.files, ...validFiles];
    renderFileList();
    updateFileBadge();
}

function isValidFile(file) {
    const validExts = ['pdf', 'txt', 'docx', 'doc'];
    const ext = file.name.split('.').pop().toLowerCase();
    return validExts.includes(ext) && file.size > 0;
}

function renderFileList() {
    fileList.innerHTML = state.files.map((file, idx) => `
        <div class="file-item">
            <div class="file-icon">${getFileIcon(file.name)}</div>
            <div>
                <div class="file-name">${file.name}</div>
                <div class="file-size">${formatFileSize(file.size)}</div>
            </div>
            <button class="file-remove" onclick="removeFile(${idx})">✕</button>
        </div>
    `).join('');
}

function removeFile(idx) {
    state.files.splice(idx, 1);
    renderFileList();
    updateFileBadge();
}

function updateFileBadge() {
    fileBadge.textContent = state.files.length;
    analyzeBtn.disabled = state.files.length === 0;
}

function getFileIcon(filename) {
    const ext = filename.split('.').pop().toLowerCase();
    const icons = { pdf: '📄', docx: '📝', doc: '📝', txt: '📋' };
    return icons[ext] || '📁';
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function analyzeFiles() {
    if (state.files.length === 0) return;

    const formData = new FormData();
    state.files.forEach(file => formData.append('files', file));

    uploadAndAnalyze(formData);
}

// ═════════════════════════════════════════════════════════════════════
// DIRECT TEXT ANALYSIS
// ═════════════════════════════════════════════════════════════════════

function updateCharCount() {
    const text = directText.value;
    charCount.textContent = text.length;
    analyzeDirectBtn.disabled = text.length < 50;
}

function analyzeDirectText() {
    const text = directText.value.trim();
    if (text.length < 50) {
        showError('Texto muito curto (mínimo 50 caracteres)');
        return;
    }
    analyzeTextDirect(text);
}

function displayDirectResult(result) {
    const classification = result.classification || {};
    const metrics = result.metrics || {};
    
    // Armazenar no cache
    const cacheId = `direct_${Date.now()}`;
    state.resultCache[cacheId] = result;

    const html = `
        <div class="result-header">
            <div>
                <div class="result-title">Análise de Texto Direto</div>
            </div>
            <span class="classification-badge ${classification.class?.toLowerCase()}">
                ${classification.class || 'DESCONHECIDO'}
            </span>
        </div>

        <div class="metrics-grid">
            ${renderMetrics(metrics)}
        </div>

        <div class="scores-section">
            <div style="font-size: 0.9rem; font-weight: 600; margin-bottom: 1rem;">Scores de Classificação</div>
            ${renderScores(classification.scores || {})}
        </div>

        <div class="explanation-box">
            <div class="explanation-title">Análise Forense</div>
            <p>${classification.forensic_conclusion || classification.explanation || 'Sem explicação disponível'}</p>
            ${classification.key_indicators ? `
                <div class="key-indicators">
                    ${classification.key_indicators.map(ind => 
                        `<span class="indicator-tag">${ind}</span>`
                    ).join('')}
                </div>
            ` : ''}
        </div>

        <button onclick="viewDetailsByCacheId('${cacheId}')" class="btn btn-secondary" style="margin-top: 1.5rem; width: 100%;">
            📊 Ver Detalhes Completos
        </button>
    `;

    directResult.innerHTML = html;
    directResult.style.display = 'block';
}

// ═════════════════════════════════════════════════════════════════════
// BATCH ANALYSIS
// ═════════════════════════════════════════════════════════════════════

function analyzeBatch() {
    const text = batchTexts.value.trim();
    if (!text) {
        showError('Nenhum texto fornecido');
        return;
    }

    const texts = text.split('\n\n')
        .map(t => t.trim())
        .filter(t => t.length >= 50);

    if (texts.length === 0) {
        showError('Nenhum texto válido (mínimo 50 caracteres cada)');
        return;
    }

    analyzeBatchTexts(texts);
}

function displayBatchResults(data) {
    const html = `
        <div style="margin-bottom: 1rem;">
            <p style="font-size: 0.9rem; color: #a0a8b0;">
                Processados: ${data.total} textos | Bem-sucedidos: ${data.results.filter(r => !r.error).length}
            </p>
        </div>
        ${data.results.map((result, idx) => {
            if (result.error) {
                return `
                    <div class="batch-item" style="border-left-color: #e74c3c;">
                        <span class="batch-index">#${result.index + 1}</span>
                        <span style="color: #e74c3c;">✗ Erro: ${result.error}</span>
                    </div>
                `;
            }
            
            // Armazenar no cache
            const cacheId = `batch_${Date.now()}_${idx}`;
            state.resultCache[cacheId] = result;
            
            const cls = result.classification?.class?.toLowerCase() || 'unknown';
            const conf = (result.classification?.confidence * 100).toFixed(1);
            return `
                <div class="batch-item" style="border-left-color: ${COLORS[cls] || '#666'};">
                    <span class="batch-index">#${result.index + 1}</span>
                    <span class="batch-class" style="color: ${COLORS[cls] || '#fff'};">
                        ${result.classification?.class || '?'}
                    </span>
                    <span class="batch-confidence">${conf}%</span>
                    <button onclick="viewDetailsByCacheId('${cacheId}')" class="btn-small btn-secondary">
                        Ver
                    </button>
                </div>
            `;
        }).join('')}
    `;

    batchResults.innerHTML = html;
    batchResults.style.display = 'block';
}

// ═════════════════════════════════════════════════════════════════════
// RESULTS DISPLAY
// ═════════════════════════════════════════════════════════════════════

function displayResults(results) {
    resultsSection.style.display = 'block';
    
    // Armazenar resultados no cache
    results.forEach((result, idx) => {
        const cacheId = `result_${Date.now()}_${idx}`;
        state.resultCache[cacheId] = result;
        result._cacheId = cacheId;
    });

    resultsList.innerHTML = results.map((result, idx) => {
        const classification = result.classification || {};
        const metrics = result.metrics || {};
        const cls = classification.class?.toLowerCase() || 'unknown';
        const confidence = (classification.confidence * 100).toFixed(1);
        const cacheId = result._cacheId;

        return `
            <div class="result-item ${cls}">
                <div class="result-summary">
                    <div class="result-summary-left">
                        <h3>📄 ${result.filename}</h3>
                        <div class="result-quick-stats">
                            <span>📝 ${metrics.word_count || 0} palavras</span>
                            <span>📊 MTLD: ${(metrics.mtld || 0).toFixed(3)}</span>
                            <span>🌳 TTR: ${(metrics.type_token_ratio || 0).toFixed(3)}</span>
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <div class="classification-badge ${cls}">
                            ${classification.class || '?'}
                        </div>
                        <div class="result-confidence">${confidence}%</div>
                    </div>
                </div>

                <div class="scores-section" style="margin-top: 1rem;">
                    ${renderScores(classification.scores || {})}
                </div>

                <div style="display: flex; gap: 0.5rem; margin-top: 1rem;">
                    <button onclick="viewDetailsByCacheId('${cacheId}')" class="btn btn-primary btn-small">
                        📊 Ver Detalhes
                    </button>
                    <button onclick="downloadResult('${result.filename}')" class="btn btn-secondary btn-small">
                        💾 Exportar
                    </button>
                </div>
            </div>
        `;
    }).join('');

    // Scroll para resultados
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function renderMetrics(metrics) {
    if (!metrics || Object.keys(metrics).length === 0) return '';

    const key_metrics = [
        { key: 'word_count', format: v => Math.round(v) },
        { key: 'sentence_count', format: v => Math.round(v) },
        { key: 'mtld', format: v => v.toFixed(3) },
        { key: 'type_token_ratio', format: v => v.toFixed(3) },
        { key: 'flesch_kincaid_grade', format: v => v.toFixed(1) },
        { key: 'connective_density', format: v => v.toFixed(1) }
    ];

    return key_metrics.map(m => {
        const value = metrics[m.key];
        if (value === null || value === undefined) return '';
        
        const def = METRIC_DEFINITIONS[m.key];
        const tooltipLines = [
            def.description,
            '',
            `📊 Padrão Humano: ${def.pattern_human}`,
            `🤖 Padrão IA: ${def.pattern_ai}`
        ];
        const tooltipText = tooltipLines.join('\n');
        
        return `
            <div class="metric-box">
                <div class="metric-header">
                    <div class="metric-label">${def ? def.label : m.key}</div>
                    <div class="metric-info-icon" data-tooltip="${escapeHtml(tooltipText)}" title="${escapeHtml(tooltipText)}">?</div>
                </div>
                <div class="metric-value">${m.format(value)}</div>
            </div>
        `;
    }).join('');
}

// Helper para escapar HTML
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

function renderScores(scores) {
    if (!scores || Object.keys(scores).length === 0) return '';

    return Object.entries(scores).map(([label, value]) => {
        const percentage = Math.round(value * 100);
        const color = COLORS[label] || '#666';
        return `
            <div class="score-item">
                <div class="score-label" style="color: ${color};">${label.toUpperCase()}</div>
                <div class="score-bar-container">
                    <div class="score-bar ${label}" style="width: ${percentage}%;"></div>
                </div>
                <div class="score-percentage" style="color: ${color};">${percentage}%</div>
            </div>
        `;
    }).join('');
}

function viewDetailsByCacheId(cacheId) {
    const result = state.resultCache[cacheId];
    if (!result) {
        console.error('Resultado não encontrado no cache:', cacheId);
        alert('Erro ao recuperar análise detalhada');
        return;
    }
    viewDetails(result);
}

function viewDetails(result) {
    try {
        const classification = result.classification || {};
        const metrics = result.metrics || {};

        const html = `
            <h2>📊 Análise Forense Completa</h2>
            <p style="color: #a0a8b0; margin-bottom: 1.5rem;">📄 ${result.filename}</p>

            <!-- CLASSIFICAÇÃO PRINCIPAL -->
            <div style="background: linear-gradient(135deg, rgba(0,255,136,0.1), rgba(157,78,221,0.1)); padding: 1.5rem; border-radius: 8px; border-left: 4px solid #00ff88; margin-bottom: 1.5rem;">
                <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                    <div>
                        <div style="font-size: 0.85rem; color: #888;">CLASSIFICAÇÃO</div>
                        <div style="font-size: 1.8rem; font-weight: bold; color: ${COLORS[classification.class?.toLowerCase()] || '#fff'};">${classification.class || '?'}</div>
                    </div>
                    <div>
                        <div style="font-size: 0.85rem; color: #888;">CONFIANÇA</div>
                        <div style="font-size: 1.8rem; font-weight: bold; color: #00ff88;">${(classification.confidence * 100).toFixed(1)}%</div>
                    </div>
                    <div>
                        <div style="font-size: 0.85rem; color: #888;">MODELO</div>
                        <div style="font-size: 1.2rem; font-weight: bold; color: #9d4edd;">Forense IA</div>
                    </div>
                </div>
            </div>

            <!-- SCORES DE CLASSIFICAÇÃO -->
            <h3 style="color: #00ff88; margin-top: 2rem; margin-bottom: 1rem;">🎯 Scores de Classificação</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1.5rem;">
                ${Object.entries(classification.scores || {}).map(([k, v]) => `
                    <div style="background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 6px; border-left: 3px solid ${COLORS[k] || '#666'};">
                        <div style="font-size: 0.85rem; color: #888; text-transform: uppercase;">${k}</div>
                        <div style="font-size: 1.5rem; font-weight: bold; color: ${COLORS[k] || '#fff'};">${(v * 100).toFixed(1)}%</div>
                    </div>
                `).join('')}
            </div>

            <!-- INDICADORES-CHAVE -->
            ${classification.key_indicators && classification.key_indicators.length > 0 ? `
                <h3 style="color: #ff6b35; margin-top: 2rem; margin-bottom: 1rem;">🔍 Indicadores Forenses</h3>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.8rem; margin-bottom: 1.5rem;">
                    ${classification.key_indicators.map(ind => `
                        <div style="background: rgba(255,107,53,0.15); padding: 0.8rem; border-radius: 4px; border-left: 2px solid #ff6b35; font-size: 0.9rem;">
                            ✓ ${ind}
                        </div>
                    `).join('')}
                </div>
            ` : ''}

            <!-- ANÁLISE DE PADRÕES LINGUÍSTICOS -->
            ${classification.linguistic_patterns ? `
                <h3 style="color: #00ff88; margin-top: 2rem; margin-bottom: 1rem;">📝 Padrões Linguísticos Identificados</h3>
                <div style="background: rgba(0,255,136,0.1); padding: 1rem; border-radius: 6px; border-left: 3px solid #00ff88; margin-bottom: 1.5rem; line-height: 1.6; font-size: 0.9rem;">
                    ${classification.linguistic_patterns}
                </div>
            ` : ''}

            <!-- ANÁLISE DE MÉTRICAS -->
            ${classification.metric_analysis ? `
                <h3 style="color: #9d4edd; margin-top: 2rem; margin-bottom: 1rem;">📊 Análise das Métricas</h3>
                <div style="background: rgba(157,78,221,0.1); padding: 1rem; border-radius: 6px; border-left: 3px solid #9d4edd; margin-bottom: 1.5rem; line-height: 1.6; font-size: 0.9rem;">
                    ${classification.metric_analysis}
                </div>
            ` : ''}

            <!-- CONCLUSÃO FORENSE -->
            ${classification.forensic_conclusion ? `
                <h3 style="color: #00ff88; margin-top: 2rem; margin-bottom: 1rem;">⚖️ Conclusão Forense</h3>
                <div style="background: linear-gradient(135deg, rgba(0,255,136,0.2), rgba(157,78,221,0.1)); padding: 1.2rem; border-radius: 6px; border-left: 4px solid #00ff88; margin-bottom: 1.5rem; font-weight: 500; line-height: 1.7;">
                    ${classification.forensic_conclusion}
                </div>
            ` : ''}

            <!-- MÉTRICAS BRUTAS -->
            <h3 style="color: #a0a8b0; margin-top: 2rem; margin-bottom: 1rem;">📈 Dados Técnicos Completos</h3>
            <div style="background: var(--color-surface-light); padding: 1rem; border-radius: 6px; font-family: var(--font-mono); font-size: 0.8rem; overflow-x: auto;">
                <table style="width: 100%; border-collapse: collapse;">
                    ${Object.entries(metrics).map(([k, v]) => {
                        let formatted = v;
                        if (typeof v === 'number') {
                            formatted = v.toFixed(3);
                        }
                        return `<tr style="border-bottom: 1px solid #333;"><td style="padding: 0.5rem; text-align: left; color: #888;">${k}</td><td style="padding: 0.5rem; text-align: right; color: #00ff88;">${formatted}</td></tr>`;
                    }).join('')}
                </table>
            </div>
        `;

        detailContent.innerHTML = html;
        openModal(detailModal);
    } catch (error) {
        console.error('Erro ao exibir detalhes:', error);
        alert('Erro ao exibir análise detalhada: ' + error.message);
    }
}

// ═════════════════════════════════════════════════════════════════════
// HISTORY
// ═════════════════════════════════════════════════════════════════════

function saveToHistory(results) {
    if (!Array.isArray(results)) results = [results];

    const timestamp = new Date().toISOString();
    results.forEach(result => {
        state.history.unshift({
            timestamp,
            filename: result.filename,
            classification: result.classification?.class,
            confidence: result.classification?.confidence
        });
    });

    // Manter apenas últimas 50
    state.history = state.history.slice(0, 50);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state.history));
    loadHistory();
}

function loadHistory() {
    if (state.history.length === 0) {
        historicalResults.innerHTML = '<p style="text-align: center; color: #666;">Nenhuma análise realizada ainda</p>';
        return;
    }

    historicalResults.innerHTML = state.history.map((item, idx) => {
        const cls = item.classification?.toLowerCase() || 'unknown';
        const date = new Date(item.timestamp).toLocaleString('pt-BR');
        const confidence = (item.confidence * 100).toFixed(1);

        return `
            <div class="historical-item">
                <div class="historical-info">
                    <h4>${item.filename}</h4>
                    <div class="historical-meta">
                        ${date} • ${item.classification || '?'} (${confidence}%)
                    </div>
                </div>
                <div class="historical-actions">
                    <button onclick="state.history.splice(${idx}, 1); saveToHistory([]); loadHistory();" class="btn btn-small">🗑️</button>
                </div>
            </div>
        `;
    }).join('');
}

function clearHistory() {
    if (confirm('Tem certeza que deseja limpar todo o histórico?')) {
        state.history = [];
        localStorage.removeItem(STORAGE_KEY);
        loadHistory();
    }
}

// ═════════════════════════════════════════════════════════════════════
// UTILITIES
// ═════════════════════════════════════════════════════════════════════

function switchTab(tabName) {
    // Atualizar botões
    tabBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });

    // Atualizar conteúdo
    tabContents.forEach(content => {
        content.classList.toggle('active', content.id === `tab-${tabName}`);
    });
}

function showProgress(title = 'Processando...', detail = '') {
    progressText.textContent = title;
    progressDetail.textContent = detail;
    progressFill.style.width = '30%';
    openModal(progressModal);
}

function showError(message) {
    closeModal(progressModal);
    alert('Erro: ' + message);
}

function openModal(modal) {
    modal.style.display = 'flex';
}

function closeModal(modal) {
    modal.style.display = 'none';
}

function downloadResult(filename) {
    const result = state.results.find(r => r.filename === filename);
    if (!result) {
        alert('Resultado não encontrado');
        return;
    }

    const csv = generateResultCSV(result);
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.setAttribute('href', URL.createObjectURL(blob));
    link.setAttribute('download', `${filename}_analysis.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function generateResultCSV(result) {
    const lines = [
        ['MICA Classificador - Resultado de Análise'],
        [''],
        ['Arquivo', result.filename],
        ['Data', new Date().toLocaleString('pt-BR')],
        [''],
        ['CLASSIFICAÇÃO'],
        ['Classe', result.classification?.class || '?'],
        ['Confiança', `${(result.classification?.confidence * 100).toFixed(1)}%`],
        [''],
        ['SCORES'],
        ...Object.entries(result.classification?.scores || {}).map(([k, v]) => 
            [k.toUpperCase(), `${(v * 100).toFixed(1)}%`]
        ),
        [''],
        ['MÉTRICAS LINGUÍSTICAS'],
        ...Object.entries(result.metrics || {}).map(([k, v]) => 
            [k, typeof v === 'number' ? v.toFixed(3) : v]
        )
    ];

    return lines.map(line => line.map(cell => `"${cell}"`).join(',')).join('\n');
}
