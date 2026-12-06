# MiniC · Três métodos de reconhecimento

O mesmo scanner entrega uma única sequência de tokens a três reconhecedores escritos em Python. O programa verifica a sintaxe e mostra como cada método decide. Requer Python 3.10 ou superior. Usa somente a biblioteca padrão.

## Executar

Abra a pasta que contém `main.py` no VS Code e abra o terminal nessa pasta. No Windows, se o comando instalado for `py`, substitua `python` por `py`. No Linux e macOS, também é possível usar `python3`.

```console
python main.py --texto "f();" --passos
python main.py --texto "f(); ;" --passos
python main.py --testes
```

Para ler um arquivo UTF-8 ou analisar com apenas um método, use os comandos abaixo.

```console
python main.py exemplos/09_programa.c
python main.py exemplos/01_chamada.c --metodo preditivo --passos
python main.py exemplos/01_chamada.c --metodo backtracking --passos
python main.py exemplos/01_chamada.c --metodo cyk --passos
python main.py --gramaticas
python -m unittest discover -s testes -v
```

Para abrir o menu, execute `python main.py`.

| Opção | O que faz |
| --- | --- |
| **1 – Analisar um trecho de MiniC** | Digite uma linha, como `f();`, e pressione Enter. Em **Ver passos? [s/N]**, digite `s` para ver o passo a passo dos três métodos e a tabela CYK. Digite `n` ou pressione Enter para ver os tokens e os resultados. |
| **2 – Explicar os três métodos** | Mostra como o preditivo, o backtracking e o CYK reconhecem uma entrada. |
| **0 – Sair** | Encerra o programa. |

Depois de cada análise ou explicação, escolha **1 – Voltar ao menu** ou **0 – Sair**. Você pode analisar vários trechos na mesma sessão e escolher se quer ver os passos a cada vez.

Arquivos podem conter várias linhas, comentários `//` ou `/* ... */` e espaços em branco. Use `--passos` com entradas curtas para examinar os rastros no terminal. A tabela CYK aparece por comprimento, com uma linha para cada intervalo de tokens [i,j). Os índices começam em zero e o limite direito é exclusivo.

No menu, **Sair** encerra a sessão com código 0. Nas execuções diretas, o código de saída é 0 para aceitação ou testes aprovados, 1 para rejeição ou divergência nos testes e 2 para erro de argumentos ou leitura. Um erro léxico interrompe a análise do trecho antes dos três métodos. A opção `--testes` apresenta a cadeia de tokens, o resultado esperado e os três resultados obtidos para cada arquivo de `exemplos/casos.csv`.

## Demonstração para a apresentação

Rode os dois primeiros comandos da seção Executar. Ambos passam a mesma cadeia aos três métodos. Em `f();`, procure a linha em que o backtracking esperava `;`, encontrou `(` e voltou à posição 0. Em `f(); ;`, o preditivo encontra um token extra, o backtracking esgota as alternativas e o CYK encontra apenas `Lista` no intervalo [0,5).

O enunciado menciona quatro casos de CYK sem enumerá-los. A tabela organiza quatro exemplos por comprimento e resultado. A entrada de zero tokens aparece em seguida. Em cada comando, a opção `--passos` mostra a tabela e as combinações de células.

| Caso | Comando | O que observar |
| --- | --- | --- |
| Um token aceito | `python main.py --texto ";" --metodo cyk --passos` | S0 está em [0,1). O ponto e vírgula forma um comando vazio. |
| Um token rejeitado | `python main.py --texto "f" --metodo cyk --passos` | O scanner produz id. Falta o terminador, e S0 está ausente de [0,1). |
| Vários tokens aceitos | `python main.py --texto "f();" --metodo cyk --passos` | Acao em [0,3) combina com T07 em [3,4), incluindo S0 em [0,4). |
| Vários tokens rejeitados | `python main.py --texto "f(); ;" --metodo cyk --passos` | [0,4) contém S0 e [0,5) contém apenas Lista. |

Para o caso de zero tokens, rode `python main.py exemplos/06_vazia.c --metodo cyk --passos`. O arquivo só contém um comentário. O scanner o descarta e o CYK rejeita a entrada vazia, pois o símbolo inicial desta gramática não deriva ε. O teste automatizado `test_propagacao_de_anulaveis_e_s0` também verifica a aceitação de ε em uma gramática auxiliar que admite a cadeia vazia.

## Linguagem

Uma entrada pode ser um programa `int main() { ... }`, um bloco delimitado por chaves, uma ação avulsa terminada por ponto e vírgula, ou um comando vazio `;`. Uma ação pode ser um identificador isolado, uma chamada sem argumentos ou uma atribuição a uma variável. Para reunir comandos avulsos, coloque-os entre chaves, como em `{ f(); ; }`. A entrada vazia é rejeitada. O scanner retira os comentários e mantém linha e coluna dos tokens.

Nos blocos, a gramática aceita declarações de `int`, `float` e `double` com inicialização opcional, ações, blocos aninhados, `if` com `else` opcional, `while`, `do/while`, `for` e `return` com expressão. Os corpos de controle exigem chaves. Chamadas vazias são comandos e ficam fora das expressões. Atribuições usam `=`; no passo do `for`, use `i = i + 1`. Operadores aritméticos, relacionais, lógicos e unários aparecem na gramática exportável. Tipagem, declaração anterior ao uso e execução de funções são questões semânticas fora deste recorte.

## Onde acompanhar a execução

| Arquivo | O que observar |
| --- | --- |
| `main.py` | `analisar` chama o scanner uma vez. A mesma tupla imutável vai para os três métodos. O marcador interno de fim fica fora da entrada. |
| `minic/lexer.py` | `scan` reconhece lexemas, registra classe e posição e descarta comentários. |
| `minic/grammar.py` | `gramatica()` fornece a referência usada pelo backtracking e pelo conversor. `gramatica(True)` fatora as três formas de `Acao`. |
| `minic/preditivo.py` | Os métodos `Inicio`, `Acao`, `Sufixo` e os demais não terminais escolhem as produções. `regra` chama as funções ou consome terminais. `vazio` consulta FOLLOW. |
| `minic/retrocesso.py` | `alternativas` guarda o início. Cada `yield` oferece uma posição final. Se o restante falhar, `sequencia` pede a próxima alternativa. |
| `minic/cyk.py` | `normalizar` produz a FNC. `reconhecer` preenche a diagonal, tenta cada corte e verifica a célula total. |
| `exemplos/` e `testes/` | Programas comentados, expectativas e testes automatizados. |

## Procedência e referências

O scanner foi reutilizado do projeto MiniC anterior. O módulo de gramática adapta a representação das produções, FIRST/FOLLOW, as regras de controle e os níveis de expressão desse projeto. As alterações incluem o símbolo `Inicio`, o comando vazio, as três formas de ação e a fatoração de `Acao`. Os três reconhecedores, o conversor para FNC, os testes e a interface desta versão foram preparados com assistência do ChatGPT/Codex. As referências acadêmicas orientaram os algoritmos. Os executáveis analisam as entradas com o código Python presente neste diretório.

- [Projeto-base MiniC no GitHub](https://github.com/Belchior-Almeida/MiniC_Analisadores)
- [Cornell University · Top-down (LL) parsing](https://www.cs.cornell.edu/courses/cs4120/2021sp/notes/topdown/)
- [UCLA · Naive parsing of context free grammars](https://web.cs.ucla.edu/classes/winter26/cs131/hw/hw2.html)
- [University of Edinburgh · Parsing for context-free languages](https://opencourse.inf.ed.ac.uk/sites/default/files/2025-01/iads_23_cyk_parsing_2025.pdf)
