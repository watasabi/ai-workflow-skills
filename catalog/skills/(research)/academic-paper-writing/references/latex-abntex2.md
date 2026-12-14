# LaTeX com abntex2 e Overleaf: notas práticas

## Classe e títulos
- Artigo: `\documentclass[article, 12pt, oneside, a4paper, brazil]{abntex2}`.
- Título de nível 1 em CAIXA ALTA: opção de classe `section=TITLE`
  (também existem `subsection=TITLE` e `subsubsection=TITLE`).
- Títulos em Times negrito, tamanho 12, como no modelo Word:
  ```latex
  \renewcommand{\ABNTEXchapterfont}{\rmfamily\bfseries}
  \renewcommand{\ABNTEXsectionfontsize}{\normalsize}
  \renewcommand{\ABNTEXsubsectionfontsize}{\normalsize}
  \renewcommand{\ABNTEXsubsubsectionfontsize}{\normalsize}
  \renewcommand{\ABNTEXsubsubsectionfont}{\rmfamily\bfseries\itshape}
  ```
- O aviso `babel Warning: Name 'brazil' is deprecated` é inofensivo.

## Figuras e tabelas no lugar certo
- Com `[htb]`, o LaTeX empurra floats para longe e corta o parágrafo no
  meio quando a figura vai para o topo da página seguinte (o texto
  parece continuar "depois da imagem"). Use `\usepackage{float}` e
  `[H]`, com o ambiente logo depois do parágrafo que cita a figura.
- O preço do `[H]` são espaços em branco no fim de algumas páginas.
  Reduza figuras altas (`height=0.42\textheight, keepaspectratio`) ou
  agrupe figuras.
- Padrão de figura:
  ```latex
  \begin{figure}[H]
    \centering
    \caption{Título curto}
    \includegraphics[width=0.8\textwidth]{imagens/arquivo.pdf}
    \legend{Fonte: Elaborado pelo autor.}
    \label{fig:chave}
  \end{figure}
  ```
- Tabela no ATCC: `{\fontsize{10}{12}\selectfont ...}`, `booktabs`, sem
  `\textbf` nas células.
- Legendas e fonte como no modelo Word do ATCC (figura: 12, negrito, à
  esquerda; tabela: 12, negrito, centralizada; fonte: 10, à esquerda) e
  título das referências no estilo dos títulos de nível 1:
  ```latex
  \captionsetup[figure]{font={normalsize,bf}, justification=raggedright, singlelinecheck=false}
  \captionsetup[table]{font={normalsize,bf}, justification=centering}
  \renewcommand{\legend}[1]{\par\vspace{2pt}{\raggedright\fontsize{10}{12}\selectfont #1\par}}
  \renewcommand{\bibsection}{\section*{Referências bibliográficas}}
  ```
- Fonte de figura de terceiros com citação entre parênteses:
  `\legend{Fonte: \cite{chave}.}` → "Fonte: (SOBRENOME, ano)."
- Tabela larga demais (`Overfull \hbox`): encurte rótulos, tire colunas
  pouco informativas ou mova unidades para o cabeçalho; não reduza a
  fonte abaixo do que o perfil pede.

## Equações
- `\usepackage{amsmath, amssymb}` (`amssymb` é necessário para
  `\mathbb`).
- Blocos de equações largos: `align` com quebras `\\` e
  `\nonumber`; em último caso, `{\small ...}` em volta do bloco.

## Listas
- `enumitem` para objetivos específicos:
  `\begin{enumerate}[label=(\alph*)]`.

## Fluxograma
- TikZ resolve o fluxograma da metodologia sem imagem externa:
  `\usepackage{tikz}` e `\usetikzlibrary{positioning, arrows.meta}`;
  nós `draw, rounded corners, align=center, text width=3.4cm,
  font=\small`.

## Citações
- `abntex2cite` com opção `alf` (autor-data) e BibTeX clássico:
  `\bibliography{referencias}` no fim. Não misture com `biblatex`
  (`\addbibresource`, `\printbibliography`).

## Compilação
- Ciclo local: `pdflatex → bibtex → pdflatex → pdflatex`. No Overleaf é
  automático; na primeira vez pode exigir "Recompile from scratch".
- Se o TeX local não tiver `brazil.ldf`, baixe o pacote `portuges` do
  CTAN, rode `tex portuges.ins` e copie os `.ldf` para a pasta de
  compilação (só para teste local; o Overleaf já tem).
- Confira no log: `grep -E "^!" main.log`, referências e citações
  indefinidas, `Overfull \hbox` acima de ~10 pt.
- Para ver a diagramação: `pdftoppm -r 40 -png main.pdf p` e
  `montage p-*.png -tile 6x3 -geometry +3+3 m.png`.

## Overleaf integrado ao GitHub
- Antes de editar, `git pull` (o usuário pode ter mudado algo no
  Overleaf). Depois de commitar e enviar, no Overleaf:
  Menu → GitHub → "Pull GitHub changes into Overleaf".
- Garanta que toda imagem usada no `main.tex` está no commit; uma
  imagem faltando quebra a compilação no Overleaf.
