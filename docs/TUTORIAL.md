# Testando CIs com vetores no BeeProg+ e em todos os programadores da Elnec: tutorial completo

Versão 1.03 – 25/12/2026 – Tabajara Labs

O BeeProg+, da Elnec, é um gravador universal. Ele também testa CIs lógicos, a partir de um arquivo de texto que qualquer um pode escrever. **O formato é padrão e vale para todos os programadores da Elnec que testam CIs por vetores**, porque pertence ao programa PG4UW, e não ao aparelho. Este tutorial vai do primeiro teste até uma CPU Z80 congelada no meio de um ciclo de barramento.

Não é preciso saber programar até o capítulo 12. É preciso saber ler a pinagem e a tabela de função de um datasheet.

**Como ler as afirmações deste texto**

- **Medido:** visto num BeeProg+ real, com PG4UW 3.76++/04.2022, em 25/12/2026.
- **Documentado:** está na ajuda do PG4UW ou no arquivo `exampl_e.lib`, da Elnec.
- **Suposto:** parece razoável, mas falta conferir na bancada.

O texto fala em BeeProg+ porque foi nele que medimos. Em outro modelo da Elnec o formato e os passos são os mesmos, mas as tensões medidas podem mudar: refaça o capítulo 3 no seu. Modelos só de memória, como o MEMprog2, não testam CIs lógicos.

## Sumário

1. O que é um teste por vetores
2. O primeiro teste em cinco minutos
3. Conhecendo o seu testador
4. Anatomia de uma biblioteca
5. Os caracteres, um a um
6. O que acontece dentro de um vetor
7. Do datasheet ao teste: 7400
8. CIs com memória: 7474
9. Barramentos e 3 estados: 74245
10. Coletor aberto, comparadores e displays
11. Memórias, periféricos e a CPU
12. O gerador automático
13. Lendo uma falha
14. Erros comuns
15. O que o teste não vê
16. Consulta rápida

## 1. O que é um teste por vetores

Um **vetor** é uma fotografia: estas entradas, nestes níveis, têm que dar estas saídas. Um teste é uma sequência de vetores. O testador aplica as entradas do primeiro, compara as saídas, passa ao segundo e assim por diante.

Uma porta NAND de duas entradas precisa de quatro vetores, um por linha da tabela verdade. Um contador precisa de dezenas, porque é preciso fazê-lo contar. Uma RAM de 128 bytes precisa de centenas.

O teste é **funcional e lento**. Ele responde "este CI faz o que o datasheet diz?", não "faz rápido o bastante?".

## 2. O primeiro teste em cinco minutos

1. Copie os arquivos `.lib` da pasta `vetores` para a pasta do programa. Numa instalação comum ela é `C:\Program Files (x86)\Elnec_sw\Programmer`. O PG4UW só enxerga as bibliotecas que estão ali.
2. Abra o PG4UW e entre no teste de CIs por vetores (*IC test*, no menu *Device*).
3. Escolha a biblioteca. Para um 74LS00, `tab_livre_ttl1`.
4. Escolha o CI na lista.
5. Encaixe o CI no soquete, do mesmo jeito que um chip DIL para gravar (veja o desenho no aparelho).
6. Rode. O resultado aparece no registro de atividades (*log*): `Passed`, ou `Failure` com a lista de pinos errados.

Há dois modos especiais, os dois documentados:

- **Loop testing:** repete até aparecer um erro ou você cancelar. Bom para defeito intermitente.
- **Single step:** anda passo a passo, esperando Enter. Bom para medir os pinos com o multímetro.

**TTL ou HC?** A mesma peça aparece nas bibliotecas `ttl` e `hc`. Para LS, ALS, S, F, HCT e TTL comum, use a `ttl`. Para HC e AC, use a `hc`. O motivo está no capítulo 4.

## 3. Conhecendo o seu testador

Antes de confiar num resultado, veja como o aparelho se comporta. A biblioteca `tab_cal` faz isso com o soquete **vazio**.

| Teste | Resultado esperado | O que prova |
|---|---|---|
| `VAZIO_Z` | Passed | um pino solto é aceito como `Z` |
| `VAZIO_L` | Failure em todos | o pull-up interno funciona: sem CI, o pino sobe |
| `VAZIO_H` | Failure em todos | o pull-down interno funciona: sem CI, o pino desce |
| `R_GND_Z`, com 1 kΩ entre os pinos 1 e 7 | Failure, lido `L` | `Z` distingue solto de baixo |
| `R_GND_Z`, com 1 kΩ entre os pinos 1 e 14 | Failure, lido `H` | `Z` distingue solto de alto |

Sim, dois testes **têm que falhar**. Um testador que aprova `VAZIO_H` aprovaria qualquer coisa.

Para medir os níveis, rode `NIVEIS` em *single step*, com o multímetro nos pinos:

| Sinal | Medido no nosso aparelho |
|---|---|
| VCC pedido: 5000 mV | 5,092 V |
| `1` em biblioteca TTL | 2,907 V |
| `0` | 0,013 V |

Dois valores ainda não foram medidos: a partir de que tensão o aparelho lê `H`, e quanta corrente um pino `0` ou `1` consegue dar.

## 4. Anatomia de uma biblioteca

É um arquivo de texto com extensão `.lib`. Ponto e vírgula começa comentário. Use só letras sem acento.

```
name          = tutorial_v101.lib
type          = vector
vcc           = 5000 mV
icc           = 100 mA
compatibility = TTL

.EX1_7400 14 ; 4 portas NAND
00H00HGH00H00V ; 0,0 -> alto
01H01HGH01H01V
```

### Cabeçalho

Vale para o arquivo inteiro. CIs que precisam de valores diferentes vão em arquivos diferentes.

| Campo | O que é |
|---|---|
| `name` | igual ao nome do arquivo |
| `type` | sempre `vector` |
| `vcc` | alimentação, de 2300 a 5500 mV |
| `icc` | corrente máxima da alimentação, até 300 mA. É a proteção do CI: use um pouco mais que o máximo do datasheet |
| `compatibility` | nível do `1`: `TTL` = 3/5 de VCC, `CMOS` = 4/5 de VCC |

Na prática, `compatibility` decide se um HC pode ser testado. Um HC a 5 V costuma pedir cerca de 3,5 V para enxergar "1", e o modo TTL dá 2,9 V. Em CMOS o nível nominal é de 4 V. Para um LS, 2,0 V já bastam, e os dois modos servem.

### Cada CI

Uma linha com ponto, nome e número de pinos. Depois, um vetor por linha, **um caractere por pino, do pino 1 ao último**. O número do vetor (`V000`) é opcional.

### Limites

| Limite | Valor | Origem |
|---|---|---|
| Pinos | 48 | documentado |
| Letras no nome | 20 | documentado |
| Vetores por CI | 1.000 (V000 a V999) | documentado |
| CIs por biblioteca | **200** | medido |

O último não está na documentação que lemos. Passou de 200, o PG4UW mostra só os primeiros. Fique em 200 por arquivo.

## 5. Os caracteres, um a um

| Letra | O que o testador faz |
|---|---|
| `G` | liga o pino ao terra |
| `V` | liga o pino à alimentação |
| `0` `1` | aplica nível baixo ou alto |
| `C` | aplica um pulso baixo-alto-baixo |
| `K` | aplica um pulso alto-baixo-alto |
| `L` `H` | espera saída baixa ou alta |
| `Z` | espera o pino solto |
| `X` | não confere. O pino recebe um pull-down |

Três detalhes que fazem diferença:

- **Para ler `H`, o testador liga um resistor para baixo; para ler `L`, um resistor para cima.** O CI é obrigado a vencer o resistor. Por isso um pino quebrado, solto dentro do CI, reprova nos dois casos.
- **`Z` não é "tanto faz".** Ele exige que ninguém esteja segurando o pino. "Tanto faz" é `X`.
- **Uma entrada em `X` não está solta:** ela vê um pull-down fraco, ou seja, nível baixo na maioria das famílias. Numa entrada que importa, escreva `0` ou `1`.

`C` só pode vir depois de `0` ou de outro `C`. `K`, depois de `1` ou de outro `K`. Senão o pulso começaria do lado errado.

## 6. O que acontece dentro de um vetor

Esta é a sequência documentada, e é o capítulo mais importante do tutorial:

1. pull-down nos pinos lidos como `H` e `Z`, pull-up nos lidos como `L`;
2. `G`, depois `V`, se ainda não estavam ligados;
3. pull-down nos pinos `X`;
4. entradas `0` e `1`, **uma de cada vez, do pino 1 para o último**;
5. pulsos `C` e `K`, também um de cada vez, na mesma ordem;
6. leitura e comparação.

### As entradas não mudam juntas

Quando dois pinos mudam no mesmo vetor, um muda antes do outro. Numa porta lógica isso não importa, porque só o final é lido. Num CI com memória, importa muito.

Exemplo: um latch com o dado no pino 3 e o enable no pino 11. Fechar o latch e trocar o dado no mesmo vetor significa trocar o dado **antes** de fechar. O latch guarda o valor errado e o CI bom reprova.

Há três saídas:

- mudar o dado num vetor e o controle no seguinte;
- usar `C` ou `K` no controle, que sempre acontecem depois dos `0` e `1`;
- escrever o vetor de modo que o resultado não dependa da ordem.

As bibliotecas deste repositório seguem a terceira regra: todo vetor é simulado em várias ordens, e o que depende da ordem é descartado.

### O CI não é desligado entre vetores

O estado passa de um vetor para o outro. É isso que permite testar contadores e memórias. Também significa que uma falha no vetor 10 pode provocar falhas em todos os seguintes. **O primeiro vetor que falhou é o que interessa.**

### Antes do primeiro vetor, você não sabe nada

Ninguém garante em que nível os pinos estavam antes do primeiro vetor. Se ele já traz `1` num pino de clock, isso pode ter sido uma borda de subida, ou não. Se traz o clear em `1`, o CI pode ter sido zerado antes, ou não.

A cura custa uma linha: comece com um vetor que põe todas as entradas em 0 e não lê nada (`X` nas saídas). A v1.04 desta coleção errou nisso em 50 testes. O defeito só apareceu quando os vetores rodaram no simulador de outro testador, a Fairy IC Test Card do Apple II, em que os pinos começam em 1.

## 7. Do datasheet ao teste: 7400

**Passo 1: pinagem.** Olhe a *imagem* do datasheet, não o texto copiado do PDF. A barra de "ativo em baixo" some na cópia.

| Pinos | Função |
|---|---|
| 1, 2 → 3 | porta 1 |
| 4, 5 → 6 | porta 2 |
| 9, 10 → 8 | porta 3 |
| 12, 13 → 11 | porta 4 |
| 7, 14 | GND, VCC |

A saída da porta 3 é o pino **8**, antes das entradas. Quase todo erro de principiante mora aí.

**Passo 2: a tabela verdade, nas quatro portas ao mesmo tempo.**

```
.EX1_7400 14 ; 4 portas NAND
00H00HGH00H00V ; 0,0 -> alto
01H01HGH01H01V
10H10HGH10H10V
11L11LGL11L11V ; 1,1 -> baixo
```

Leia a primeira linha com o dedo: pino 1 = `0`, pino 2 = `0`, pino 3 = `H`, pino 4 = `0`, pino 5 = `0`, pino 6 = `H`, pino 7 = `G`, pino 8 = `H`, pino 9 = `0`, pino 10 = `0`, pino 11 = `H`, pino 12 = `0`, pino 13 = `0`, pino 14 = `V`.

**Passo 3: quebrar a simetria.** Os quatro vetores acima fazem todas as portas iguais. Se a porta 1 estivesse em curto com a 2, ninguém notaria. Então:

```
11L00HGH00H00V ; so a porta 1 em baixo
00H11LGH00H00V ; so a 2
00H00HGL11H00V ; so a 3
00H00HGH00L11V ; so a 4
```

**A regra geral:** pergunte "que defeito este vetor pegaria?". Um vetor que não pega nada de novo pode sair. Um defeito que ninguém pega pede mais um vetor.

Simulando defeitos neste teste, ele acusa 24 de 28: todas as entradas e saídas presas. Escapa o curto entre as duas entradas da mesma porta, e esse não tem jeito se o curto vencer em nível baixo: `0,1` vira `0,0`, e a NAND responde a mesma coisa.

## 8. CIs com memória: 7474

Ao ligar, um flip-flop pode estar em 0 ou em 1. **O primeiro trabalho é colocá-lo num estado conhecido.** Antes disso, a saída é `X`.

```
.EX2_7474 14 ; 2 flip-flops D
0001LHGHL1000V ; /CLR = 0: comeca conhecido, Q = 0
1101LHGHL1011V ; D = 1 sem clock: nada muda
11C1HLGLH1C11V ; pulso no clock: Q = 1
1001HLGLH1001V ; D = 0 sem clock: Q continua 1
10C1LHGHL1C01V ; pulso: Q = 0
1000HLGLH0001V ; /PR = 0: Q = 1
1001HLGLH1001V ; solta /PR: continua 1
```

Repare no método:

- **Mostre que muda quando deve.** Vetor 3: pulso, e Q vai a 1.
- **Mostre que não muda quando não deve.** Vetores 2 e 4: D mudou sem clock, e Q ficou parado. Sem eles, um latch transparente passaria por flip-flop.
- **O dado é aplicado e o pulso vem depois**, no mesmo vetor, porque `C` sempre espera os `0` e `1`.

### Contadores

Zere, conte, confira. Para chegar aos bits altos sem milhares de pulsos, use a carga paralela, se houver: carregue 14 num 74161 e bastam dois pulsos para ver o estouro. Sem carga, como no 4060, os últimos estágios ficam sem teste completo.

A ajuda da Elnec avisa que alguns CIs bons, contadores por exemplo, podem reprovar. As bordas dos sinais do aparelho foram ajustadas para gravar chips. Se um contador falhar, repita antes de jogar fora.

## 9. Barramentos e 3 estados: 74245

Num barramento, o mesmo pino ora é entrada, ora é saída. Há duas regras:

**Nunca deixe o testador e o CI empurrando o mesmo pino.** Um em `0` e o outro em nível alto é um curto controlado. Solte primeiro, vire depois.

**Teste o enable.** O teste de fábrica do 74244 que examinamos nunca o desliga. Um 244 com o enable morto passa ali e trava o barramento na placa.

```
.EX3_74245 20 ; transceptor de 3 estados
1ZZZZZZZZGZZZZZZZZ1V ; /OE = 1: os dois lados soltos
110101010GLHLHLHLH0V ; DIR = 1: A -> B
101010101GHLHLHLHL0V ; dados trocados
1ZZZZZZZZGZZZZZZZZ1V ; solta tudo antes de virar
0ZZZZZZZZGZZZZZZZZ1V ; vira DIR com os dois lados soltos
0LHLHLHLHG101010100V ; DIR = 0: B -> A
0HLHLHLHLG010101010V
```

O lado B está numerado ao contrário: o pino 18 é B1 e o 11 é B8. Por isso o padrão parece invertido e não está.

O padrão alternado `10101010` também não é enfeite. Ele deixa cada pino diferente do vizinho e revela curtos entre pinos ao lado, o defeito mais comum de solda e de soquete.

## 10. Coletor aberto, comparadores e displays

### Coletor aberto

A saída só puxa para baixo. O "alto" é um resistor que está na placa, não no CI. Aqui, o correto é `Z`, não `H`:

```
.EX4_7406 14 ; 6 inversores de coletor aberto
0Z0Z0ZGZ0Z0Z0V ; entrada 0: saida solta (Z), nao alta
1L1L1LGL1L1L1V ; entrada 1: saida em baixo
```

### Comparadores e o 555

Um comparador responde alto ou baixo, então cabe num teste lógico:

```
.EX5_LM339 14 ; comparador usado como logica
LLV10101010GLL ; IN- maior que IN+: conduz
ZZV01010101GZZ ; IN+ maior que IN-: solta
```

O teste mostra que cada comparador está vivo e comuta. Não mede offset nem precisão.

O 555 traz um truque: o pino THRESHOLD precisa passar de 2/3 de VCC, e o `1` em TTL fica abaixo disso. A solução é usar `V`, a alimentação direta, naquele pino. Funcionou num BeeProg+ real.

### Displays de 7 segmentos

Aplica-se `1` ao anodo e lê-se `H` no catodo, que tem o pull-down do testador. Se o LED conduz, o catodo sobe. A corrente é mínima: não estraga nada e quase não acende. Está em `tab_livre_disp` e ainda não foi à bancada.

**Optoacopladores** não vão direto ao soquete. O LED precisa de alguns miliampères, e o limite do pino do testador não é conhecido. Use um adaptador com resistor em série.

## 11. Memórias, periféricos e a CPU

### RAM

Escreva em **todos** os endereços antes de ler qualquer um. Escrever e ler um por vez não revela linha de endereço em curto: você leria sempre o último dado gravado, que estaria certo.

Use um dado que dependa do endereço. Aqui se usa `endereço × 37 + 91`. Depois repita com o complemento, para que cada bit seja visto em 0 e em 1.

### Um periférico: 8255A

Um ciclo de escrita cabe num vetor: endereço e dado como `0` e `1`, e `/WR` como `K`. O pulso vem por último.

```
LLLL10G11LLLLLLLLLLLLLLLLV100000000KLLLL ; modo 0, tudo saida
HHHH10G00LLLLLLLLLLLLLLLLV111111110KHHHH ; porta A = FF
```

Um ciclo de leitura pede três: soltar o barramento e pôr o endereço; baixar `/RD` e ler; subir `/RD`. Só depois o testador volta a usar o barramento.

A receita que serve para quase todo periférico:

1. reset, e conferir o estado inicial do datasheet;
2. gravar e ler de volta cada registro, com `55`, `AA` e um bit por vez;
3. portas como saída, um bit por vez;
4. portas como entrada, com padrões;
5. interrupção: provocar, conferir, limpar, conferir de novo;
6. chip select inativo: o barramento tem que ficar em `Z`.

### Clock mínimo: por que alguns testes são "experimentais"

Muitos chips NMOS guardam o estado em capacitores internos e precisam de clock contínuo. O datasheet traz isso como um valor **máximo** de período ou de largura de pulso. O testador é lento, e o tempo de cada vetor não foi medido.

Os testes desses chips têm `_X` no nome. **Se um deles reprovar, o CI pode estar bom.** Se passar, melhor: avise.

### Uma CPU no soquete

O Z84C00 é a versão CMOS do Z80. Seu datasheet aceita clock parado, e o pino `/WAIT` dá o truque:

1. Com `/WAIT` em baixo, a CPU começa um ciclo e congela: endereço, `/M1`, `/MREQ` e `/RD` ficam firmes nos pinos.
2. Dão-se clocks de sobra, sem precisar acertar quantos.
3. Conferem-se todos os pinos.
4. Põe-se uma instrução no barramento, como se o testador fosse a memória.
5. Solta-se `/WAIT` por **um** clock e volta-se a prendê-lo. A CPU lê a instrução, executa e congela no ciclo seguinte.

```
LLLLLCXXXXVXXXX11HLHLHH011LHGLLLLLLLLLLL ; busca 0000 ; LD SP
XXXXXC1010V001011XXXXXX111XXGXXXXXXXXXXX
LLLLLC1010V001011XXHHHH011HLGLLLLLLLLLLL
```

- **Linha 1:** a CPU está congelada buscando a instrução no endereço 0000.
- **Linha 2:** `/WAIT` (pino 24) sobe, e o testador põe `31` no barramento, o código de `LD SP,nn`.
- **Linha 3:** `/WAIT` já voltou a 0. A CPU leu a instrução e está no refresh, com `/RFSH` (pino 28) em baixo.

O testador vira memória e a CPU executa um programa de verdade, um ciclo de cada vez. As contas saem para fora com `PUSH AF`, que mostra o acumulador e as flags no barramento.

Os quatro testes têm nome de fase: `_1_BUS`, `_2_ULA`, `_3_REGS` e `_4_FLUXO`. O PG4UW não mostra mensagens durante o teste, então o nome diz em que parte falhou.

**Ressalva:** o datasheet pede VCC - 0,6 V no clock do Z80, e o modo CMOS dá 4/5 de VCC, um pouco menos. Deve funcionar, porque o limiar real costuma ser bem menor, mas isso é **suposto**.

## 12. O gerador automático

Escrever 482 vetores do 8259 à mão é pedir para errar. Na pasta `gerador` há um programa em Python 3, sem dependências, que faz isso.

### A ideia

1. Descreve-se o CI como um pequeno modelo: quais pinos entram, quais saem e o que ele faz.
2. O programa cria cópias defeituosas: uma entrada presa em 0, uma saída presa em alto, dois pinos vizinhos em curto, um bit interno travado.
3. Sorteia vetores e fica com os que fazem uma cópia defeituosa responder diferente da boa.
4. Descarta os que dependem da ordem dos pinos e os que fazem testador e CI brigarem.
5. Um segundo simulador, independente, lê o `.lib` pronto e confere tudo.

### Usar

```
cd gerador
python3 monta.py saida
python3 ve.py confere ../docs/exemplos/tutorial_v101.lib
```

O primeiro comando refaz todas as bibliotecas e leva alguns minutos. O segundo confere a sintaxe de um arquivo seu: tamanho das linhas, letras inválidas, regra do `C` e do `K`, limites.

### Descrever um CI

Uma porta cabe numa linha. Este é o 7400:

```python
porta('7400', 14, ((3,1,2),(6,4,5),(8,9,10),(11,12,13)), lambda a, b: not (a and b))
```

Nome, pinos, a lista de portas (saída, entradas) e a função. O gerador faz o resto. Flip-flops, registradores, contadores e transceptores têm fábricas prontas em `fab.py`. Os periféricos, em `tmpu.py`, `tintel.py`, `t65.py` e `tz80.py`, são classes com um roteiro escrito à mão.

### Quando o modelo não sabe, ele diz que não sabe

Uma saída pode ser `L`, `H`, `Z` ou **desconhecida**, que vira `X`. Onde o datasheet é vago, o modelo não afirma nada. É melhor deixar de conferir um pino do que reprovar um CI bom.

### O ponto cego

O modelo e os vetores nascem da mesma leitura do datasheet. Se a leitura estiver errada, os dois erram juntos e a simulação aprova. **Só um CI sabidamente bom, no soquete, valida um teste.**

## 13. Lendo uma falha

O log traz o número do vetor, o pino, o esperado e o lido.

1. **Vá ao primeiro vetor que falhou.** Os seguintes costumam ser consequência.
2. Abra o `.lib`, ache o CI e conte as linhas a partir de zero: a primeira é o vetor 0. O comentário diz o que estava sendo feito.
3. Compare com a tabela:

| Sintoma | Causa provável |
|---|---|
| Falha no vetor 0, muitos pinos | CI trocado, invertido ou mal encaixado |
| Todos os pinos lidos em `H` onde se esperava `L`, e vice-versa | CI sem alimentação: pinagem de VCC ou GND diferente |
| Um único pino, sempre o mesmo valor | saída queimada ou mau contato |
| Dois pinos vizinhos errados ao mesmo tempo | curto entre eles |
| Esperado `Z`, lido `H` ou `L` | enable com defeito, ou saída que não solta |
| Esperado `H`, lido `L`, num coletor aberto | erro do vetor: deveria ser `Z` |
| Falha muda a cada rodada | mau contato, ou chip que não tolera o clock lento |
| Corrente excedida | curto interno, CI invertido, ou `icc` baixo demais |

4. Limpe os terminais, reencaixe e repita. Mau contato é mais comum que defeito.
5. Teste um segundo CI igual. Se os dois falham no mesmo ponto, desconfie do vetor.

Um caso real: um "NE556" que falhou logo no vetor 0 era, na verdade, um NE558.

## 14. Erros comuns

| Erro | Efeito | Como evitar |
|---|---|---|
| Linha com um caractere a mais ou a menos | erro ao abrir, ou tudo deslocado | `ve.py confere` |
| `C` depois de `1` | aviso do programa | ponha `0` no vetor anterior |
| Dado e enable no mesmo vetor | CI bom reprova | separe, ou use `C` e `K` |
| Conferir saída antes do reset | falha que vai e vem | use `X` até o estado ser conhecido |
| `X` numa entrada que importa | a entrada fica em baixo | escreva `0` ou `1` |
| `H` em coletor aberto | CI bom reprova | `Z` |
| Família HC em biblioteca TTL | CI bom reprova às vezes | biblioteca `CMOS` |
| Mais de 200 CIs no arquivo | os últimos somem da lista | divida |
| `name` diferente do nome do arquivo | o verificador deste projeto acusa | ajuste ao renomear |
| Confiar no texto copiado do PDF | pino ativo em baixo tratado como ativo em alto | olhe a imagem da página |

## 15. O que o teste não vê

- **Velocidade.** Um CI lento demais para a sua placa passa aqui.
- **Corrente de saída.** Uma saída enfraquecida ainda vence o resistor do testador.
- **Limiares, ruído, consumo.**
- **Temperatura.** Um CI que falha depois de quente passa a frio. O modo *loop* ajuda um pouco.
- **Tudo que os vetores não exercitam.** Leia a descrição do teste: ela diz o que ficou de fora.

A própria Elnec resume assim: se reprovou, está com defeito; se passou, ainda pode falhar em outros testes.

## 16. Consulta rápida

```
name          = arquivo.lib      ; igual ao nome do arquivo
type          = vector
vcc           = 5000 mV          ; 2300 a 5500
icc           = 100 mA           ; ate 300
compatibility = TTL              ; ou CMOS

.NOME pinos ; comentario         ; nome com ate 20 letras
vetor ; comentario               ; um caractere por pino
```

| | |
|---|---|
| `G` `V` | terra, alimentação |
| `0` `1` | entrada baixa, alta |
| `C` `K` | pulso para cima, pulso para baixo |
| `L` `H` `Z` | espera baixo, alto, solto |
| `X` | não confere |

**Ordem:** solta → `G` → `V` → `0` e `1`, do pino 1 ao último → `C` e `K` → lê.

**Lista de conferência antes de publicar um teste**

1. Pinagem conferida na imagem do datasheet.
2. Estado inicial forçado antes da primeira conferência.
3. Cada saída vista em `L` e em `H`, e em `Z` se tiver 3 estados.
4. Cada entrada mostrada mudando alguma coisa.
5. Pinos vizinhos vistos com valores diferentes.
6. Nenhum vetor dependente da ordem dos pinos.
7. `ve.py confere` sem erros.
8. Aprovado com um CI bom e reprovado com um ruim.

## Fontes

- Arquivo `exampl_e.lib` e ajuda do PG4UW (*IC test by test vectors*, *Test vector libraries*, *Test options*), da instalação do programa.
- Medidas próprias num BeeProg+, em 25/12/2026.
- Zilog, *Z80 Family Data Book*, janeiro de 1989, para o Z84C00.

## Licença

Texto e exemplos: Creative Commons Atribuição 4.0 Internacional (CC BY 4.0), © 2026 Tabajara Labs. Os cinco exemplos completos estão em `exemplos/tutorial_v101.lib`.

BeeProg+ e PG4UW são produtos da Elnec. Este projeto não tem vínculo com a Elnec.
