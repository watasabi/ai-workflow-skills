# Exemplo completo: reservatório São José (TCC do GOTA)

Dados: 2.216 amostras horárias (27/07 a 27/10/2014). Entradas: frequência
das bombas 1–3 (Hz) e vazão de entrada (l/s); saídas: vazão de distribuição
(l/s), nível (m) e pressão (mca). Fontes: `~/code/mimo_sys_v2/docs/1_*`,
`5_*`, `9_*` e `10_*` e `notebooks/eda/03_eda_series_temporais.ipynb`.

## Achados, por análise

| Análise | Achado | Número |
|---|---|---|
| Qualidade | 25 amostras ruins (1,1%): flag "Bad" do SCADA, nível < 1 m, salto > 1 m/h, vazão < 0, pressão < 5 mca; mais 1 falha não marcada (linhas 1445–1488), vista no resíduo da STL | o balanço de massa vai de R² 0,47 (cru) a 0,84 (limpo) |
| Baselines | A persistência já explica muito em 1 passo | R² 0,83 / 0,82 / 0,75 |
| Correlação | Vazão de distribuição e pressão andam juntas; nível ~0 com as entradas no instante | 0,86; 0,02–0,10 |
| Pairplot | Bombas 1 e 2 alternadas e quase binárias; bomba 3 quase parada (~3% ativa) | — |
| STL / média móvel | Sem deriva em 90 dias; ciclo diário estável; falhas no resíduo | — |
| ADF | As 7 séries estacionárias | p < 0,02 |
| ACF/PACF | Decaimento lento com período de 24 h; PACF de nível e pressão corta em 1–2 | — |
| Welch / espectrograma | Pico em 23–26 h em todas, harmônico em 12 h; persistente | — |
| Coerência | Vazão de entrada → nível ≈ 0,98 (12 h); bombas → pressão e vazão 0,72–0,77 | — |
| Granger (par a par → condicional em VAR, ordem 24 por AIC) | Vazão de entrada → nível no lag 1 (p ~ 1e-124); bombas chegam ao nível só pela vazão | grafo esparso |
| CCF pré-branqueada | Atrasos por aresta: 0 h nas bombas, 1–2 h no balanço, ~15 h do nível para a pressão | aresta = filtro |
| Cointegração | Núcleo físico (vazões, nível, pressão) cointegrado; Johansen com rank completo | p < 1e-10 |
| DTW | Dois grupos: bombas 1–2 e as 3 saídas | — |
| ARX(2,2) | Todos estáveis; polo dominante entre 0,94 e 0,997 (dinâmica lenta); nível o mais fácil | RMSE do nível ~10× menor |
| Balanço de massa (trapézio) | Δnível = a·½(q[k]+q[k−1]); área ≈ 1.190 m² | R² 0,84 com 1 parâmetro |
| Simulação livre | Integrador puro diverge (R² −19); com fuga λ = 0,023 (τ ≈ 44 h) fica estável | fluxo não instrumentado |
| Variância por banda | Ciclo diário domina; nível com 45% acima de 32 h (deriva do integrador) | — |
| Oráculos | Pressão perto do teto (0,76 contra ~0,78 com as entradas verdadeiras); nível no `full` 0,84 contra 0,91 com a vazão verdadeira; vazão de entrada pouco previsível (≤ 0,45 em 12 h) | — |

## Tabela achado → decisão (foi para o artigo)

| Achado da EDA | Decisão no modelo |
|---|---|
| O nível só se correlaciona com a integral do desbalanço de vazão | cascata física de balanço de massa para o nível |
| Coerência alta por faixa de frequência | arestas lineares por banda, lidas como funções de transferência |
| Energia em poucas faixas (24 h, 12 h, vários dias) | decomposição *wavelet* causal com até 4 níveis |
| Ciclo diário dominante; memória de vários dias | janela de 48 a 168 h, escolhida pela busca |
| Polos entre 0,94 e 0,997 | previsão direta de cada passo, com o nível corrigido pela física |
| Bombas quase binárias e alternadas | só centralizar, sem dividir pelo desvio |
| Núcleo físico cointegrado e agrupado por DTW | um nó por variável, com lasso por aresta |
| Falhas de sensor no resíduo da STL | regras de limpeza, exclusão nas métricas, treino com falhas simuladas |
| Atrasos diferentes por aresta | aresta como filtro no tempo, e não peso escalar |
| R² de 1 passo quase vazio | métrica principal em simulação livre de 6 e 12 h |

## O que não funcionou (para não repetir)

- Decompor a **saída** (à trous, EWT corrigido, diferença sazonal de 24 h)
  não melhorou o modelo. A diferença sazonal é frágil a mudanças de horário
  da operação.
- Peso igual para as bandas na perda: −0,03 a −0,16 de R².
- EWT/detrend e Savgol centrado vazavam o futuro.
- Detectores genéricos de anomalia (MAD, IsolationForest, LOF):
  marcaram dezenas ou centenas de linhas normais.
- Atenção como detector de lags: ficou quase uniforme; a saliência por
  gradiente deu os platôs (0 h, 15–18 h, 37–43 h).
