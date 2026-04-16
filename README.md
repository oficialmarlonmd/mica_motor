# MICA — Motor de Análise Linguística

**Mapeamento de Indicadores de Contaminação em Acervos Digitais**  
Autores: Marlon Marques · Paulo Ricardo

## Estrutura do Projeto

```
mica_motor/
├── main.py                    # Ponto de entrada principal
├── requirements.txt
├── utils/
│   ├── config.py              # Configurações centrais
│   └── logger.py              # Logger colorido
├── pipeline/
│   ├── loader.py              # Carrega PDF e TXT
│   ├── preprocessor.py        # Limpeza e segmentação
│   ├── extractor.py           # PASSO 1 — Métricas globais
│   ├── statistics.py          # PASSO 2 — Kruskal-Wallis + Mann-Whitney
│   ├── sliding.py             # PASSO 3 — Janelas deslizantes
│   └── exporter.py            # CSV + HTML + gráficos
├── demo/
│   └── demo_data.py           # Textos de demonstração embutidos
└── output/                    # Gerado automaticamente
    ├── mica_dataset.csv
    ├── mica_sliding_windows.csv
    ├── mica_statistics.json
    ├── mica_boxplots.png
    ├── mica_heatmap.png
    ├── mica_relatorio.html
    └── sliding_windows/       # Gráficos por documento
```

## Instalação

```bash
pip install -r requirements.txt
python -m textblob.download_corpora
```

## Uso

```bash
# Modo demonstração (sem arquivos externos)
python main.py --demo

# Com seus corpora reais
python main.py \
    --corpus_a ./data/corpus_a \
    --corpus_b ./data/corpus_b \
    --corpus_c ./data/corpus_c \
    --output   ./output

# Parâmetros opcionais
python main.py --demo --window 250 --min_words 50
```

## Métricas Extraídas (Passo 1)

| Métrica | Descrição |
|---|---|
| MTLD | Diversidade lexical textual |
| flesch_kincaid_grade | Nível de dificuldade de leitura |
| flesch_reading_ease | Facilidade de leitura (0-100) |
| avg_sentence_len | Tamanho médio de sentença (palavras) |
| avg_paragraph_len | Tamanho médio de parágrafo (palavras) |
| connective_density | Conectivos por 100 palavras |
| sentiment_polarity | Polaridade (-1 a +1) |
| sentiment_subjectivity | Subjetividade (0 a 1) |
| type_token_ratio | TTR — diversidade vocabular |
| word_count | Total de palavras |
| sentence_count | Total de sentenças |

## Saídas

- `mica_dataset.csv` — dataset completo pronto para ML
- `mica_statistics.json` — resultados Kruskal-Wallis e Mann-Whitney
- `mica_relatorio.html` — relatório visual completo
- `mica_boxplots.png` — distribuição por corpus
- `mica_heatmap.png` — correlação entre métricas
- `sliding_windows/*.png` — gráfico por documento do Corpus C
