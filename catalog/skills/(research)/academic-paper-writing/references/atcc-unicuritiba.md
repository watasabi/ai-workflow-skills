# Perfil: ATCC (Artigo de TCC), Unicuritiba

Fonte: modelo Word `TCC_3 - Modelo ATCC.docx` e os comentários da
coordenação nele, adaptado para LaTeX/abntex2. É um **artigo de cerca de
12 páginas**, não uma monografia.

## Estrutura e orçamento de páginas

| Seção (título de nível 1, CAIXA ALTA) | Páginas | O que a coordenação pede |
|---|---|---|
| Cabeçalho | — | título, autores, e-mail, "Professor orientador: …" ("Professores orientadores:" quando forem dois, um por linha) e o curso no formato "Engenharia de …" |
| RESUMO + Palavras-chave | ~0,5 | parágrafo único, espaço simples, 100 a 250 palavras; objeto, objetivo, metodologia, resultados/conclusão; voz ativa, 3ª pessoa do singular; sem nomes de autores e obras. Palavras-chave: no máximo 5, separadas por ponto |
| INTRODUÇÃO | ~1 | responder: do que se trata o estudo? por que foi feito? o que se sabia? o que **não** se sabia e motivou a investigação? Trazer a delimitação do assunto e os objetivos |
| REFERENCIAL TEÓRICO | ~3 | embasamento com artigos e livros; quem estudou, principais descobertas, opiniões dos autores, estado atual. **Toda equação usada no trabalho é explicada aqui; equação que não é usada não entra** |
| METODOLOGIA | ~3 | começar com **fluxograma** de todas as etapas; dividir em subtópicos (**Materiais** e **Procedimentos**); fonte legível nas figuras |
| RESULTADOS E DISCUSSÕES | ~4 | resultados claros, objetivos, em sequência lógica, com tabelas e figuras; na discussão, interpretar e relacionar com outros autores: os achados concordam ou divergem? o que o estudo acrescenta? |
| CONCLUSÕES | ~0,5 | responder aos objetivos propostos (é o teste de que a conclusão está certa) |
| AGRADECIMENTOS | — | lembrar laboratórios e instituições parceiras |
| REFERÊNCIAS BIBLIOGRÁFICAS | — | toda citação do texto, em ordem alfabética (ABNT) |

**A estrutura de títulos é a do template, sem acréscimos.** Os únicos
títulos numerados são os de nível 1 da tabela acima, os subtítulos
(nível 2) do Referencial teórico e, na Metodologia, exatamente
**Materiais** e **Procedimentos**. Não crie subtítulos na Introdução, nos
Resultados e discussões nem níveis 3 e 4 dentro de Materiais e
Procedimentos: o assunto de cada trecho é anunciado na primeira frase do
parágrafo, e os Resultados abrem com um parágrafo-roteiro.

A Introdução precisa trazer a **questão norteadora**, o **objetivo geral**
e os **objetivos específicos**, mas como parágrafos com rótulo em negrito
(`\textbf{Questão norteadora.}`, `\textbf{Objetivo geral.}`,
`\textbf{Objetivos específicos.}` seguido de lista), não como
subseções.

## Formatação

- Margens: 3 cm (superior e esquerda), 2 cm (direita e inferior).
- Fonte Times ou Arial 12; espaço simples nos títulos e no resumo.
- **Título de nível 1**: CAIXA ALTA, negrito, 12. **Subtítulo**: negrito,
  caixa baixa, 12.
- **Figura**: legenda acima ("Figura 1 – Título"), 12, caixa baixa,
  justificada à esquerda; "Fonte: …" abaixo, 10. Autoria própria:
  "Fonte: Elaborado pelo autor." (ou "pelos autores"); de terceiros:
  citar, por exemplo "Fonte: (FERNANDES, 2018)". Sempre mencionar e
  explicar a figura no texto.
- **Tabela**: título acima ("Tabela 2 – Título"), centralizado, 12;
  corpo em fonte 10, Times ou Arial, **preto e branco e nada em
  negrito**; "Fonte: Autor." abaixo.
- **Equação**: numerada, equação à esquerda e número à direita (o
  ambiente `equation` já faz isso).
- Citações em ABNT autor-data, nunca numéricas: (SOBRENOME, ano) ou
  Sobrenome (ano).

## Armadilhas vistas na prática

- O texto cresce para 30+ páginas quando a análise exploratória entra
  inteira com uma figura por teste. No ATCC, a EDA serve à metodologia:
  mantenha as 2 ou 3 figuras que justificam decisões e mova o resto
  para apêndice ou para a documentação do projeto.
- A comparação com o trabalho do orientador ou coordenador deve dar
  contexto, sem tom de crítica.
- Deduções físicas (por exemplo, um balanço de massa) vão para o
  referencial teórico com referência de livro, e a metodologia só usa o
  resultado.
