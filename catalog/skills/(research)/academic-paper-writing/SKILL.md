---
name: academic-paper-writing
description: Revisa e escreve artigos científicos, TCCs e ATCCs em português (normas ABNT, LaTeX/abntex2, Overleaf) para que fiquem com a estrutura correta, concisos e consistentes. Use sempre que o usuário pedir para revisar, enxugar, reestruturar ou escrever uma seção de artigo, paper, TCC, ATCC, monografia ou relatório científico; quando mencionar introdução, questão norteadora, objetivos, referencial teórico, metodologia, materiais e procedimentos, resultados e discussão ou conclusão; quando falar de Overleaf, abntex2, main.tex, template do TCC ou modelo da Unicuritiba; ou quando pedir para "deixar o texto mais direto", "alinhar com o template" ou "ver se a estrutura está certa", mesmo sem usar a palavra "paper".
---

# Escrita de artigos científicos

Um artigo existe para responder a uma pergunta. Cada seção tem um papel
nessa resposta, e o texto fica conciso quando cada parágrafo serve a esse
papel e a nada mais. Esta skill tem dois modos, **Revisar** e
**Escrever**, e um perfil por modelo de instituição ou periódico.

## 1. Antes de começar

1. **Identifique o perfil e siga a estrutura de títulos dele à risca.**
   O template da instituição define quais títulos existem; não invente
   níveis nem subtítulos que ele não tem, mesmo que ajudem a navegar.
   Organize o conteúdo dentro dos títulos do template. Se o trabalho é
   um ATCC/TCC da Unicuritiba
   (ou usa o template `TCC_3 - Modelo ATCC`), leia
   `references/atcc-unicuritiba.md`. Para outro periódico ou instituição,
   peça o guia de autores ou o template; sem eles, use a estrutura
   padrão da seção 2.
2. **Leia o texto inteiro antes de mexer.** Problemas de estrutura só
   aparecem no todo: a pergunta da introdução que a conclusão não
   responde, o número do resumo que diverge da tabela.
3. **Ache a fonte dos números.** Resultados vêm de arquivos (JSON, CSV,
   logs, notebooks), não da memória nem do texto anterior. Ao escrever
   ou corrigir um número, confirme-o na fonte.
4. **Se o texto é LaTeX**, leia `references/latex-abntex2.md` antes de
   editar o `.tex`.

## 2. O papel de cada seção

| Seção | Responde a | Contém |
|---|---|---|
| Resumo | tudo, em um parágrafo | objeto, objetivo, método, principal resultado em número, conclusão |
| Introdução | do que se trata, por que importa, o que se sabia, **o que não se sabia** | contexto → estado da arte → lacuna → **questão norteadora** → **objetivo geral** → **objetivos específicos** → estrutura do trabalho |
| Referencial teórico | quais conceitos e equações o leitor precisa | só o que é usado depois; toda equação usada no método aparece aqui, deduzida ou com referência |
| Metodologia | como foi feito, de forma reproduzível | fluxograma das etapas; **materiais** (dados, equipamentos, software, referências usadas); **procedimentos** (passo a passo, na ordem do fluxograma) |
| Resultados e discussão | o que foi encontrado e o que significa | na ordem dos objetivos; o resultado principal primeiro; comparação com o estado da arte no mesmo protocolo |
| Conclusão | a resposta à questão norteadora | uma resposta por objetivo, limitações, trabalhos futuros; sem números ou ideias novas |

Alguns pontos que costumam falhar e por quê:

- **A questão norteadora e os objetivos precisam estar explícitos**:
  em tópico próprio ou em parágrafo com rótulo em negrito, conforme o
  perfil (no ATCC, rótulo em negrito, porque o template não tem
  subtítulos na introdução). Eles são o contrato do artigo: a banca lê a conclusão
  contra eles. Se a introdução só "sugere" o objetivo, a avaliação vira
  subjetiva.
- **Cada objetivo específico deve ter um resultado e uma frase na
  conclusão.** Se um objetivo não tem resultado, corte o objetivo ou
  produza o resultado.
- **A discussão compara no protocolo certo.** Se o trabalho propõe algo
  para um uso (por exemplo, previsão de várias horas), o resultado
  principal é nesse uso. Comparações em protocolos que favorecem o
  trabalho de referência entram como verificação breve, não como centro.
- **O caminho até o método não é o método.** O histórico de tentativas
  ajuda a justificar decisões, mas cabe em poucos parágrafos; o que foi
  testado e descartado vai numa tabela de ablação ou numa frase.

## 3. Concisão

Texto conciso não é texto curto: é texto em que nada se repete e nada
falta. As regras abaixo vêm de onde o texto mais costuma inchar.

- **Uma ideia por parágrafo, anunciada na primeira frase.** Quem lê só as
  primeiras frases deve entender o argumento.
- **O número aparece uma vez, na tabela; o texto interpreta.** Não
  reescreva a tabela em prosa. Escreva o que ela mostra ("a diferença
  cresce com o horizonte") e cite um ou dois números que sustentam isso.
- **Corte o que repete a seção anterior.** Resultados não reexplicam o
  método; a conclusão não reapresenta os resultados.
- **Prefira a voz ativa e o verbo concreto.** "O modelo prevê" em vez de
  "é realizada a previsão pelo modelo".
- **Corte muletas e hedges vazios**: "vale ressaltar que", "é importante
  destacar", "de certa forma", "basicamente". Mantenha a ressalva que
  tem conteúdo ("com 27 janelas, o intervalo de confiança é largo").
- **Respeite o orçamento de páginas do perfil.** Se uma seção estoura,
  mova o detalhe para um apêndice ou para a documentação, em vez de
  apagar: o conteúdo pode ser cobrado pela banca.
- **Figuras demais diluem o argumento.** Junte figuras do mesmo tipo em
  painéis e mantenha no corpo só as que sustentam uma afirmação do
  texto.

## 4. Figuras, tabelas e equações

- **Toda figura e tabela é citada no texto antes de aparecer** e fica
  logo depois do parágrafo que a cita. Figura solta, sem menção, é
  ruído; figura longe do texto obriga o leitor a procurá-la.
- **Legenda diz o que é; o texto diz o que ela mostra.** Fonte sempre
  abaixo ("Fonte: Elaborado pelo autor." ou a citação do autor).
- **Toda equação é numerada, e cada símbolo é definido logo depois, com
  unidade.** Equação de física ou de modelo conhecido é deduzida no
  referencial teórico ou citada; nunca aparece "jogada" no meio de outro
  assunto.
- **Tabelas seguem o perfil** (no ATCC: fonte 10, preto e branco, sem
  negrito).

## 5. Citações e o trabalho dos outros

- Toda afirmação que não é resultado do próprio trabalho tem citação, e
  toda citação tem entrada nas referências (e vice-versa).
- **Descreva o trabalho de referência pelo que ele faz bem e pelo
  escopo que escolheu.** A diferença entre os trabalhos é de pergunta ou
  de protocolo, não "eles erraram". Isso vale em dobro quando o autor do
  trabalho de referência é o orientador, o coordenador ou membro da
  banca. O foco do texto é o próprio trabalho; a comparação dá contexto.
- No padrão ABNT autor-data: `\cite{}` → (SOBRENOME, ano);
  `\citeonline{}` → Sobrenome (ano).

## 6. Consistência

Antes de entregar, confira que o mesmo número é o mesmo em todo lugar:
resumo, introdução, tabelas, texto e conclusão. Procure por cada número
principal no arquivo (por exemplo, `grep -n "0,833"`) e confirme
arredondamento e unidade. Confira também que os nomes são estáveis (o
mesmo cenário, a mesma variável, o mesmo modelo não mudam de nome no
meio do texto).

## 7. Modo Revisar

Use quando o usuário pede para revisar, enxugar, conferir a estrutura ou
alinhar ao template. Entregue, nesta ordem:

1. **Diagnóstico** em 5 a 10 linhas: o que está bom e os três problemas
   de maior impacto.
2. **Conformidade com o perfil**: tópicos obrigatórios presentes ou não,
   formatação, orçamento de páginas por seção (estimado contra o
   previsto). Use `references/checklist.md`.
3. **Achados por seção**, do mais grave ao menos grave. Para cada um:
   onde (seção e trecho ou linha), o problema, por que importa e a
   proposta (corte, movimento ou reescrita, com o texto sugerido quando
   for curto).
4. **Plano de cortes** se o texto estoura o tamanho: o que sai, o que
   vai para apêndice, quantas páginas cada movimento economiza.

Não reescreva o artigo inteiro por conta própria. Aplique as edições
quando o usuário pedir, uma frente por vez, e mostre o que mudou. Se o
usuário já fez escolhas explícitas (ênfase, tom, o que entra no escopo),
elas valem mais que o checklist.

## 8. Modo Escrever

Use quando o usuário pede uma seção nova ou reescrita.

1. **Junte os fatos**: resultados nos arquivos, decisões tomadas na
   conversa, citações disponíveis no `.bib`.
2. **Para seções longas, proponha antes um esqueleto**: uma linha por
   parágrafo, dizendo a ideia de cada um. Isso evita reescrever duas
   vezes.
3. **Escreva no tom e na pessoa do texto existente** (no ATCC: terceira
   pessoa, voz ativa).
4. **Revise o que escreveu** com as seções 3 a 6 e com o checklist,
   e compile, se for LaTeX.

## 9. Entrega

- Ao editar `.tex`, compile e confira o log: erros (`^!`), referências
  ou citações indefinidas e `Overfull \hbox` acima de ~10 pt. Renderize
  as páginas alteradas e confira a posição de figuras e tabelas.
- Diga o que mudou por seção, o que ficou pendente e o que depende de
  decisão do usuário (por exemplo, cortar ou não um resultado).
