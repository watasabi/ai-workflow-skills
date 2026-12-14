---
name: eda-timeseries
description: Roteiro de análise exploratória (EDA) para séries temporais multivariadas e identificação de sistemas (sensores, SCADA, saneamento, processos, MIMO), do jeito que já funcionou no TCC do reservatório — qualidade e falhas de sensor, baselines ingênuos, decomposição causal (STL, wavelet à trous), estacionariedade (ADF/KPSS), ACF/PACF, domínio da frequência (Welch, espectrograma, coerência), dependência entre séries (Granger par a par e condicional em VAR, correlação cruzada pré-branqueada), cointegração (Engle-Granger, Johansen), DTW e clustering, ARX com polos, gray-box físico (balanço de massa), simulação livre, variância por banda e tetos de informação (oráculos), terminando numa tabela "achado → decisão de modelagem". Use sempre que o usuário pedir EDA, análise exploratória ou "entender os dados" de séries temporais, investigar sensores/falhas, escolher janela, lags, decomposição ou arquitetura a partir dos dados, ou mencionar ADF, ACF/PACF, Granger, coerência, espectro, cointegração, DTW, STL, wavelet, ARX ou balanço de massa. Não use para dados tabulares sem tempo, nem para validar modelos já treinados (veja ts-model-validation).
---

# EDA de séries temporais (e identificação de sistemas)

A EDA não é uma galeria de gráficos: cada análise responde a uma pergunta
e **termina numa decisão de modelagem**. Feche sempre com a tabela "achado
→ decisão" (exemplo em `references/reservatorio.md`).

Origem: TCC do GOTA (`~/code/mimo_sys_v2`), com os docs `1_analise-dados-reservatorio.md`,
`5_eda-series-temporais.md`, `9_decomposicao-e-reconstrucao.md` e
`10_teto-de-informacao.md`, e o notebook `notebooks/eda/03_eda_series_temporais.ipynb`.
As funções reutilizáveis estão em `scripts/eda_ts.py`.

## Roteiro (nesta ordem)

| # | Análise | Pergunta | Decisão que sustenta |
|---|---|---|---|
| 0 | **Qualidade**: flags do SCADA, regras físicas, buracos, saturação, valor preso | Quais linhas são falha e não processo? | Regras de limpeza, máscara nas métricas, treino com falhas simuladas |
| 1 | **Baselines ingênuos**: persistência e sazonal (t−24) | Quanto um modelo de 0 parâmetros já explica? | A métrica e o horizonte do trabalho |
| 2 | Distribuições, correlação, pairplot, média e desvio móveis | Relação instantânea? Variáveis binárias? Deriva? | Normalização; tratar bombas como liga/desliga |
| 3 | **Decomposição causal**: STL, à trous de Haar, variância por banda | Onde está a energia, e o resíduo tem falhas? | Bandas do modelo; peso das bandas na perda |
| 4 | Estacionariedade: ADF e KPSS (os dois) | Precisa diferenciar? | Diferenciar ou não |
| 5 | ACF e PACF | Memória e ordem AR? Ciclo? | Janela de entrada, ordem do ARX |
| 6 | **Frequência**: PSD de Welch, espectrograma, coerência entrada→saída | Quais períodos dominam? São estáveis? A relação é linear por banda? | Arestas como funções de transferência por banda |
| 7 | **Dependência**: Granger par a par → Granger condicional (VAR, AIC, Wald) → correlação cruzada pré-branqueada (lag do pico) | O passado de A ajuda a prever B **descontada a memória de B**? Com que atraso? | Grafo esparso; atraso por aresta (filtro e não peso escalar) |
| 8 | Cointegração: Engle-Granger por par e Johansen (rank) | Quais variáveis formam o mesmo subsistema de longo prazo? | Grupos de nós; modelar a diferença |
| 9 | DTW e clustering hierárquico | Quais séries têm a mesma forma? | Agrupamento de nós |
| 10 | **Identificação**: resposta ao impulso empírica, ARX(2,2) por par, polos | Dinâmica rápida ou lenta? Estável? | Horizonte, memória, estrutura direta ou recursiva |
| 11 | **Gray-box físico**: balanço de massa (trapézio), relações algébricas | A física aparece nos dados? Que parâmetros (área etc.)? | Cascata física, validação externa |
| 12 | **Simulação livre** dos modelos simples | O integrador diverge? Precisa de fuga? | Termo estabilizador, métrica de simulação |
| 13 | **Tetos de informação (oráculos)** | Quanto daria com a entrada verdadeira? | Onde vale insistir e onde é limite dos dados |

## Regras que custaram caro (não repetir)

- **Limpe antes de tirar conclusões físicas.** No reservatório, 25
  amostras ruins (1,1%) derrubavam o R² do balanço de massa de 0,84 para
  0,47. Detectores genéricos (MAD, IsolationForest, LOF) marcaram dezenas
  ou centenas de linhas normais. **Regras físicas** (nível < 1 m, salto >
  0,3 m/h, pressão < 5 mca, vazão < 0 ou na saturação do sensor ~199,6
  l/s), mais uma banda de guarda de ±3 h, funcionaram.
- **Falha não marcada existe.** Procure no resíduo da STL e confirme com o
  balanço de massa. Valor preso: veja quanto de repetição é legítimo antes
  de criar a regra (a pressão repetia 13,8% das horas por ≥ 3 h, por causa
  dos patamares de operação, e só 0,09% por ≥ 12 h).
- **O R² de 1 passo é quase vazio** com amostragem horária e dinâmica
  lenta: a persistência dá 0,75–0,83. Reporte **simulação livre ou
  horizonte de várias horas**, e sempre ao lado da persistência e do
  sazonal ingênuo.
- **Só decomposição causal.** EWT/detrend e Savgol centrado **vazam o
  futuro** (o passado muda ao mexer no futuro). Teste de perturbação: mude
  o futuro a partir de t0 e verifique que a componente em t ≤ t0 não muda.
  O à trous de Haar é causal; o EWT só é causal calculado por origem.
- **Dar peso igual às bandas na perda piora muito**: as bandas de 2–8 h
  são quase ruído.
- **Correlação instantânea baixa não é ausência de relação**: o nível
  responde à **integral** do desbalanço de vazões (corr ≈ 0 com as vazões,
  coerência de 0,98 com a vazão de entrada).
- **Granger par a par infla as arestas.** Confirme com o Granger
  **condicional** (VAR de todas as séries) e com a correlação cruzada
  **pré-branqueada** (ajuste um AR na entrada e aplique o mesmo filtro nas
  duas séries). Use o lag do pico para dar o atraso de cada aresta.
- **Ciclo comum gera Granger falso nos dois sentidos.** No autoteste, com
  a saída igual à entrada atrasada 3 h, o Granger par a par também deu
  "saída → entrada" significativo (o ciclo diário é compartilhado). A
  correlação cruzada pré-branqueada acertou o atraso (3 h).
- **Confira a convenção de tempo com um par conhecido.** No reservatório,
  a correlação pré-branqueada entrada→nível teve pico em −1 h: média
  horária contra valor instantâneo, e não física. Antes de interpretar o
  sinal de um atraso, teste um par cuja direção você conhece.
- **Registre os parâmetros.** A coerência (0,97 em 8 h contra 0,98 em
  12,2 h na EDA original) muda com `nperseg` e com a limpeza; os polos do
  ARX mudam com a especificação (intercepto, u(k), dados limpos ou crus).
  Escreva a configuração ao lado do número.
- **ADF sozinho não basta**: rode o KPSS junto (hipóteses opostas).
  Cointegração de rank completo num sistema fechado é esperada e diz
  pouco; olhe os p-valores relativos dos pares.
- **Integrador puro diverge em simulação livre.** Um termo de fuga (−λ·y)
  estabiliza e aponta um **fluxo não instrumentado**: isso é achado, e não
  defeito.
- **Coerência alta em período muito curto** (2,5 h) com uma variável que
  quase não opera é ruído coincidente, e não relação física.
- **Atenção quase uniforme não é informativa.** Para descobrir lags,
  prefira a saliência por gradiente e confirme com a ACF e a correlação
  cruzada.

## Como entregar

1. Um notebook linear em `notebooks/eda/NN_*.ipynb` (template ds-template-v2),
   com markdown curto, as figuras em `reports/figures/<tema>/` e as conclusões
   em `docs/N_*.md`.
2. Cada seção: figura ou tabela → **uma leitura de 2–4 frases** → a
   decisão de modelagem.
3. Fechar com a tabela **achado → decisão** e com "o que isso muda no
   desenho do trabalho".
4. No artigo: a tabela achado → decisão e 1–2 figuras em painel no corpo
   (por exemplo, coerência + polos, STL + variância por banda); o resto vai
   para um apêndice de EDA. Equações de testes também no apêndice (veja
   ts-model-validation).

## Funções (`scripts/eda_ts.py`)

`quality_flags`, `naive_baselines`, `stationarity`, `welch_peaks`,
`coherence_table`, `granger_pairwise`, `granger_var`, `prewhitened_ccf`,
`cointegration`, `dtw_matrix`, `arx_poles`, `atrous_haar`, `band_variance`,
`mass_balance_fit`, `free_run`. O autoteste (`python eda_ts.py`) gera dados
sintéticos com dinâmica conhecida e confere cada função.
