# Como reportar no artigo (modelos prontos)

Testado no TCC do GOTA (abntex2, `~/code/TCC_MIMO_SYS_overleaf/main.tex`).
Tabelas no padrão do ATCC: fonte 9–10, grade completa, sem negrito.

## Metodologia: um parágrafo, sem equações

```latex
Uma diferença de médias entre folds não diz, sozinha, se um modelo é
melhor que outro, porque as previsões de origens próximas são
correlacionadas. Por isso, cada modelo é comparado ao <PROPOSTO> nas
mesmas origens de teste por dois testes pós-hoc: um \textit{bootstrap}
pareado em blocos móveis de 24 origens \cite{kunsch1989} e o teste de
Diebold--Mariano \cite{diebold1995}. Todos os modelos são comparados ao
mesmo tempo pelo teste de Friedman \cite{friedman1937}, que ordena os
modelos pela métrica em cada bloco, seguido do pós-hoc de Nemenyi
\cite{nemenyi1963} \cite{demsar2006}. Os resíduos de um passo são
verificados como em identificação de sistemas \cite{ljung1999,
billings2013}: a autocorrelação, pelo teste de Ljung--Box
\cite{ljungbox1978}; a correlação com as entradas, pelos testes de
\citeonline{billingsvoon1986} e \citeonline{billingszhu1995}; a média
zero, pelo teste $t$; e a normalidade, pelo teste de Shapiro--Wilk
\cite{shapiro1965}. As equações dos testes estão no
Apêndice~\ref{ap:testes}.
```

## Apêndice: equações

```latex
\begin{equation}
  \chi^2_F = \frac{12 N_b}{M(M+1)} \left[\sum_{j=1}^{M} \bar R_j^{\,2} - \frac{M(M+1)^2}{4}\right],
  \qquad
  \mathrm{CD} = q_\alpha \sqrt{\frac{M(M+1)}{6 N_b}}
\end{equation}
\begin{equation}
  \phi_{ab}(\tau) = \frac{\sum_{t} \big(a(t-\tau) - \bar a\big)\big(b(t) - \bar b\big)}
  {\sqrt{\sum_{t} \big(a(t) - \bar a\big)^2 \sum_{t} \big(b(t) - \bar b\big)^2}}
\end{equation}
\begin{equation}
  Q = N(N+2) \sum_{\tau=1}^{h} \frac{\phi_{\varepsilon\varepsilon}^2(\tau)}{N - \tau}
\end{equation}
```

Defina cada símbolo logo depois: $N_b$ blocos, $M$ modelos, $\bar R_j$
posição média, $q_\alpha$ amplitude studentizada/√2 com α = 0,05;
faixa ±1,96/√N; $Q \sim \chi^2_h$ (36,4 para h = 24).

## Tabela de resíduos (cabeçalho legível + ideal na legenda)

```latex
\begin{table}[H]
  \caption{Diagnóstico dos resíduos de um passo no teste}
  \centering
  {\fontsize{9}{11}\selectfont
  \begin{tabular}{|c|c|c|c|c|c|c|c|}
    \hline
    \multirow{2}{*}{Modelo} & \multirow{2}{*}{Saída} & \multicolumn{3}{c|}{Cenário A} & \multicolumn{3}{c|}{Cenário B} \\ \cline{3-8}
     & & \pmc{Ljung--Box\\$Q$} & \pmc{Autocorr.\\1~h} & \pmc{Corr. com as\\entradas (\%)} & \pmc{Ljung--Box\\$Q$} & \pmc{Autocorr.\\1~h} & \pmc{Corr. com as\\entradas (\%)} \\ \hline
    ...
  \end{tabular}}
  \legend{Ljung--Box: memória do resíduo nas últimas 24~h (ideal: abaixo de 36,4). Autocorr. 1~h: correlação do resíduo com o da hora anterior (ideal: perto de 0). Corr. com as entradas: porcentagem dos pares (entrada, atraso de 0 a 24~h) fora da faixa de $\pm 1{,}96/\sqrt N$ (ideal: até 5\%). Fonte: Autor.}
\end{table}
```

`\pmc` (célula de duas linhas):
`\newcommand{\pmc}[1]{\begin{tabular}[c]{@{}c@{}}\rule{0pt}{2.6ex}#1\rule[-1.1ex]{0pt}{0pt}\end{tabular}}`

## Tabela de hiperparâmetros escolhidos

Duas colunas, `p{0.25\textwidth}` e `p{0.67\textwidth}`. Uma linha por
modelo: `$W = 168$ (5); latente 8 (7); taxa $1{,}9 \cdot 10^{-3}$; ...`.
Legenda: "Valor mais frequente nos N estudos, com o número de estudos em
que foi escolhido entre parênteses; para os parâmetros contínuos, a
mediana."

## Frases que funcionaram

- Friedman: "O teste de Friedman sobre o $R^2$ de teste dos dez blocos
  rejeita a equivalência dos doze modelos ($\chi^2_F = 52{,}7$;
  $p = 2 \cdot 10^{-7}$). O <PROPOSTO> tem a melhor posição média (2,8)...
  a distância entre os três fica bem abaixo da diferença crítica (CD = 5,27)
  ... Com dez blocos, o Nemenyi é conservador..."
- Resíduos: "O teste de Ljung--Box rejeita o ruído branco em todos os
  modelos e saídas, inclusive no ARMAX: nenhum modelo extrai toda a
  informação dos dados. Os padrões, porém, diferem..."
- Limitação: "Os resíduos de um passo de todos os modelos ainda têm
  autocorrelação, e os do <PROPOSTO>, correlação com <ENTRADA>: ... são os
  pontos a melhorar."

## BibTeX (conferido)

```bibtex
@article{billingsvoon1986,
  author  = {Billings, Stephen A. and Voon, W. S. F.},
  title   = {Correlation based model validity tests for non-linear models},
  journal = {International Journal of Control},
  volume  = {44}, number = {1}, pages = {235--244}, year = {1986}
}
@article{billingszhu1995,
  author  = {Billings, Stephen A. and Zhu, Q. M.},
  title   = {Model validation tests for multivariable nonlinear models including neural networks},
  journal = {International Journal of Control},
  volume  = {62}, number = {4}, pages = {749--766}, year = {1995}
}
@book{billings2013,
  author    = {Billings, Stephen A.},
  title     = {Nonlinear System Identification: {NARMAX} Methods in the Time, Frequency, and Spatio-Temporal Domains},
  publisher = {Wiley}, address = {Chichester}, year = {2013}
}
@article{ljungbox1978,
  author  = {Ljung, Greta M. and Box, George E. P.},
  title   = {On a measure of lack of fit in time series models},
  journal = {Biometrika}, volume = {65}, number = {2}, pages = {297--303}, year = {1978}
}
@article{friedman1937,
  author  = {Friedman, Milton},
  title   = {The use of ranks to avoid the assumption of normality implicit in the analysis of variance},
  journal = {Journal of the American Statistical Association},
  volume  = {32}, number = {200}, pages = {675--701}, year = {1937}
}
@phdthesis{nemenyi1963,
  author = {Nemenyi, Peter B.}, title = {Distribution-free multiple comparisons},
  school = {Princeton University}, address = {Princeton}, year = {1963}
}
@article{demsar2006,
  author  = {Dem{\v{s}}ar, Janez},
  title   = {Statistical comparisons of classifiers over multiple data sets},
  journal = {Journal of Machine Learning Research}, volume = {7}, pages = {1--30}, year = {2006}
}
@article{shapiro1965,
  author  = {Shapiro, Samuel S. and Wilk, Martin B.},
  title   = {An analysis of variance test for normality (complete samples)},
  journal = {Biometrika}, volume = {52}, number = {3/4}, pages = {591--611}, year = {1965}
}
```

Os PDFs de Billings e Voon (1986) e de Billings e Zhu (1995) estão em
`~/code/mimo_sys_v2/docs/pappers/`.
