---
name: ts-model-validation
description: Valida e compara modelos de séries temporais e de identificação de sistemas (previsão, NARX, ARMAX, redes neurais, GNNs, árvores) com os testes estatísticos que uma banca de controle/identificação espera — tabela de hiperparâmetros escolhidos, autocorrelação dos resíduos (ACF e Ljung-Box), correlação cruzada entrada-resíduo (testes de Billings), média zero e normalidade (t, Shapiro-Wilk, Q-Q) e comparação de vários modelos (Friedman + Nemenyi com diagrama de diferença crítica, ou RM-ANOVA + Tukey). Use sempre que o usuário pedir para validar, diagnosticar ou comparar estatisticamente modelos de previsão ou identificação; quando mencionar resíduos, ruído branco, Ljung-Box, ACF/PACF, correlação cruzada, Billings, Friedman, Nemenyi, pós-hoc, diferença crítica, Diebold-Mariano, Shapiro-Wilk ou "testes estatísticos" sobre modelos; ou quando estiver preparando resultados de um artigo/TCC com comparação de modelos de séries temporais. Não use para métricas de classificação ou para EDA sem modelo.
---

# Validação estatística de modelos de séries temporais

Um R² alto não basta. A banca pergunta duas coisas que as métricas não
respondem: **o modelo extraiu toda a informação dos dados?** (resíduos) e
**a diferença entre os modelos é real ou é sorte?** (comparação).

Origem: recomendações do Prof. Leandro dos Santos Coelho (24/11/2026) ao TCC
do GOTA (`~/code/mimo_sys_v2`). A aplicação completa está em
`notebooks/training/scripts/report_residuals_stats.py` desse repositório.

## Checklist (as cinco recomendações)

| # | O quê | Pergunta | Onde reportar |
|---|---|---|---|
| 1 | Tabela de **hiperparâmetros escolhidos** de cada modelo | Com que configuração cada modelo foi treinado? | Ao lado da tabela do espaço de busca |
| 2 | **Autocorrelação dos resíduos**: ACF com ±1,96/√N e Ljung-Box | O erro tem memória? | Resultados/discussão |
| 3 | **Correlação cruzada entrada-resíduo** (Billings) | O erro ainda depende das entradas? | Resultados/discussão |
| 4 | **Média zero e normalidade**: teste t, Shapiro-Wilk, Q-Q | Há viés? Há outliers? | Apêndice (menos crítico) |
| 5 | **Comparação de ≥3 modelos**: Friedman + Nemenyi (não paramétrico) ou RM-ANOVA + Tukey/Holm (se os erros forem normais) | A diferença é significativa? | Resultados/discussão, com o diagrama de diferença crítica |

Use `scripts/ts_validation.py` (numpy, scipy e matplotlib; aceita NaN).

## 1. Hiperparâmetros escolhidos

- A busca (Optuna etc.) escolhe uma configuração por fold e cenário. Reporte,
  para cada modelo, o **valor mais frequente** (com quantos estudos o
  escolheram, entre parênteses) nos categóricos e inteiros, e a **mediana**
  nos contínuos. `describe_choices(values)` já faz isso.
- Uma linha por modelo, no mesmo formato da tabela do espaço de busca.
  Omita os parâmetros que não têm efeito no modelo final (por exemplo, o
  tamanho da atenção quando a atenção foi trocada pela média).

## 2–3. Diagnóstico dos resíduos (testes de Billings)

**Qual resíduo.** O teste clássico é o **erro de previsão de um passo**,
ε(t) = y(t) − ŷ(t | t−1). Num modelo direto multi-passo, use o passo 1 do
horizonte, com uma origem por hora. O resíduo da simulação livre (janelas
de K passos emendadas) é autocorrelacionado por construção: reporte, se
quiser, só como complemento.

**Montagem da série.**
- Junte os folds de teste com um **bloco de NaN de tamanho ≥ maior atraso**
  entre eles, para nenhum atraso cruzar dois folds.
- Ponha NaN nas horas com falha de sensor. As correlações ignoram pares com
  NaN (`xcorr`).
- Use um treino (uma semente fixa) ou documente que usou a média das
  sementes, porque a média suaviza o resíduo.

**Testes** (Billings e Voon, 1986; Billings e Zhu, 1995; Ljung e Box, 1978):

| Função | Detecta | Ideal |
|---|---|---|
| φ_εε(τ), τ ≥ 1 | dinâmica que sobrou no resíduo | dentro de ±1,96/√N |
| Ljung-Box Q(h), h = 24 | autocorrelação conjunta nos atrasos 1..h | Q < χ²₀,₉₅(h) (36,4 para h = 24) |
| φ_uε(τ), todos os τ | termo linear da entrada que faltou | dentro da faixa |
| φ_u²'ε(τ) | termo par da entrada que faltou | dentro da faixa |
| φ_ε(εu)(τ), τ ≥ 0 | termos cruzados de ruído e entrada | dentro da faixa |
| φ_u²'ε²(τ) | não linearidade no ruído | dentro da faixa |
| φ_εiεj(τ) (MIMO) | resíduos acoplados entre saídas | dentro da faixa |

`residual_report(e, u)` calcula tudo isso e `acf_grid` / `ccf_grid`
desenham as figuras.

**Interpretação que funcionou na banca.**
- Ljung-Box rejeita em **todos** os modelos? É comum com N ~ 10³. Compare o
  **padrão** entre os modelos, e não só o p-valor.
- φ_εε(1) **positivo** indica um modelo "atrasado", que não corrige com a
  última medição. **Negativo** indica um modelo que reage demais à última
  medição.
- Pico em φ_εε(24) indica um ciclo diário não modelado.
- Pico de φ_uε em τ ≈ 0 numa entrada indica um ganho estático e
  instantâneo daquela entrada, sem dinâmica: falta FIR ou função de
  transferência.
- Correlação entre os resíduos de saídas diferentes em τ = 0, para todos os
  modelos, aponta uma perturbação comum não medida (demanda etc.), e não um
  defeito de um modelo.

**Armadilhas.**
- Os testes não lineares supõem **entradas de média zero com momentos
  ímpares nulos**. Com entradas sempre positivas (frequência de bomba,
  vazão), u² acompanha u, e φ_u²'ε só repete φ_uε. Diga isso no texto, em
  vez de vender um "efeito não linear".
- Reporte também a **maior |correlação|** (`ue_max`), e não só a % fora da
  faixa: um efeito concentrado em τ = 0 ocupa 1 par em 25 por entrada e
  some na porcentagem (no autoteste, `ue_max` 0,50 contra a faixa de 0,06, com só 6 % fora).
- A faixa ±1,96/√N supõe que uma das séries é branca. Com entradas de
  ciclo forte, ela é otimista (estreita demais): compare os modelos entre
  si e não conte os pontos fora da faixa como prova.
- Corrigir o resíduo de um passo pode **custar robustez**. Ler os valores
  recentes crus (FIR ou ARX sem regularização) propaga falhas de sensor. No
  GOTA, só deu certo com L2 nos termos novos, e mesmo assim sem ganho de
  R² em 12 h. Reporte a troca, e não só o resíduo.

## 4. Média e normalidade

- Teste t de uma amostra (H₀: média 0) por saída e Shapiro-Wilk. Com
  N > 5000, o Shapiro perde validade e rejeita quase tudo: o **Q-Q** e a
  **curtose em excesso** informam mais.
- Reporte a média na unidade da saída. Viés "significativo" mas minúsculo
  frente ao RMSE vale uma frase, e não um parágrafo.
- Lugar: o **apêndice**. No texto principal, basta uma frase.

## 5. Comparar vários modelos

**Escolha do teste:**
- Erros sem normalidade verificada → **Friedman + Nemenyi** (padrão;
  Demšar, 2006).
- Normalidade verificada (Shapiro nos blocos) → **RM-ANOVA + Tukey HSD**
  (ou Bonferroni/Holm pareados).

**Blocos.** Blocos são os folds (× cenários, × conjuntos de dados). Use a
métrica agregada de cada bloco (por exemplo, o R² médio das saídas, na
média das sementes). Ordene os modelos por bloco (1 = melhor) e calcule a
posição média.

**Fórmulas** (implementadas em `friedman_nemenyi`):
- χ²_F = 12N/(k(k+1)) · [Σ R̄ⱼ² − k(k+1)²/4], com k − 1 graus de
  liberdade; a correção de Iman-Davenport é menos conservadora.
- CD = q_α · √(k(k+1)/(6N)), em que
  q_α = `studentized_range.ppf(0.95, k, inf)/√2`.

**Leitura.**
- Com poucos blocos (N = 10) e muitos modelos (k = 12), CD ≈ 5,3 posições:
  o **Nemenyi é conservador** e quase só separa os extremos. Diga isso, e
  combine com um pós-hoc **pareado por origem** (*bootstrap* em blocos e
  Diebold-Mariano contra o modelo proposto), que tem muito mais
  amostras.
- Diagrama de diferença crítica (`cd_diagram`): régua 1..k, a metade
  melhor rotulada à esquerda, barras grossas ligando os grupos dentro da
  CD e vírgula decimal em texto em português.
- Redação: "a distância entre A e B fica abaixo da diferença crítica", e
  não "A e B são iguais".

## Como reportar no artigo

- **Metodologia:** um parágrafo que diz qual teste responde a qual
  pergunta, com as citações, **sem abrir as equações**. As equações
  (Diebold-Mariano, Friedman/CD, φ_ab(τ), Ljung-Box) vão para o
  **apêndice** (pedido do autor no TCC: o corpo já estava longo).
- **Resultados:** (i) o Friedman com o diagrama de CD; (ii) a tabela de
  resíduos + a figura da ACF + a figura da correlação cruzada, com ênfase no
  modelo proposto e nos 2–3 concorrentes mais fortes; (iii) uma frase de
  limitação sobre o que o resíduo mostra.
- **Tabelas legíveis:** nada de φ_εε(1) no cabeçalho. Use nomes ("Ljung–Box
  Q", "Autocorr. 1 h", "Corr. com as entradas (%)") e ponha o **valor
  ideal de cada coluna na legenda**. Modelos de tabela em
  `references/reporting.md`.
- **Apêndice:** as equações dos testes, a tabela de média, teste t e
  curtose, e o Q-Q.

## Referências (BibTeX em `references/reporting.md`)

Billings e Voon (1986); Billings e Zhu (1995); Billings (2013, livro NARMAX);
Ljung e Box (1978); Ljung (1999); Friedman (1937); Nemenyi (1963); Demšar
(2006); Shapiro e Wilk (1965); Diebold e Mariano (1995); Newey e West
(1987); Künsch (1989).
