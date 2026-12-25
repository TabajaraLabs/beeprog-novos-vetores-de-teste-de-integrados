# Novos vetores de teste de integrados para o BeeProg+ e todos os programadores da Elnec

Bibliotecas de vetores para testar CIs no BeeProg+ e em **todos os programadores da Elnec** que testam CIs por vetores, de uma porta 7400 a uma CPU Z80. O formato `.lib` é padrão: pertence ao PG4UW, o programa que atende a linha toda, e não a um aparelho. São de graça, abertas e feitas a partir de datasheets.

**722 testes, 66.357 vetores**, um gerador automático e um [tutorial completo](docs/TUTORIAL.md) ([PDF](docs/TUTORIAL.pdf)) para escrever os seus.

Um presente de Natal da Tabajara Labs para a comunidade de retrocomputação e manutenção. 25/12/2026.

> **Situação: simulado.** Todos os testes passaram no simulador. No BeeProg+ real, só cinco CIs foram experimentados, com vetores anteriores aos desta coleção: 74244, 74393, 74670, NE555 e LM339. **Se um CI bom reprovar, desconfie primeiro do teste e abra uma *issue*.**

## Baixar e usar

1. Baixe o repositório (*Code → Download ZIP*).
2. Copie os `.lib` da pasta `vetores` para a pasta do programa, normalmente `C:\Program Files (x86)\Elnec_sw\Programmer`.
3. No PG4UW, abra o teste de CIs por vetores, escolha a biblioteca e o CI.

## Em quais programadores funciona

Em todo programador da Elnec que tenha o teste de CIs lógicos no PG4UW (*Device → IC test*): BeeProg, BeeProg+, BeeProg2, BeeProg2C, LabProg+, JetProg e parentes.

- **Modelos só de memória**, como o MEMprog2, testam RAM estática, não CIs lógicos.
- **Só o BeeProg+ foi experimentado aqui.** Tem outro modelo? Conte como foi numa *issue*.

## Bibliotecas

| Arquivo | Testes | Conteúdo |
|---|---|---|
| `tab_livre_ttl1`, `ttl2` | 178 + 177 | Série 74 com nível TTL: LS, ALS, S, F, HCT, TTL comum |
| `tab_livre_hc1`, `hc2` | 190 + 189 | Série 74 com nível CMOS: HC, AC, AHC, C |
| `tab_livre_4000` | 121 | CMOS 4000 e 14500, a 5 V |
| `tab_livre_int` | 40 | 8T, 81LS, 93xx, SN754xx |
| `tab_livre_intel` | 28 | 8155, 8185, 8212, 8216, 8228, 8237A, 8243, 8253, 8254, 8255A, 8259A, 8282 a 8288 e outros |
| `tab_livre_z80` | 10 | Z84C00 (CPU, 4 testes), DMA, PIO, CTC, SIO/0, SIO/1 e SIO/2 |
| `tab_livre_z80x` | 11 | Os mesmos em NMOS, mais o DART. **Experimental** |
| `tab_livre_65xx` | 7 | 6523, 6525, 6529, 65245, R65C21, R65C22, R65C51 |
| `tab_livre_mpu`, `mpuc` | 5 + 4 | 6810, 6820, 6821, 68HC34, 146818, 146823, 68HC24 |
| `tab_livre_exp` | 15 | 6522, 6526, 6532, 6551, 6845, 6850, 8251A e outros. **Experimental** |
| `tab_anl` | 100 | Comparadores, op-amps, 555, drivers de linha, Darlingtons |
| `tab_livre_disp` | 2 | Displays de 7 segmentos de 10 pinos |
| `tab_cal` | 6 | Conferência do próprio testador, com o soquete vazio |

A [lista completa](docs/LISTA_DE_CIS.md) diz, para cada periférico, o que é testado e o que fica de fora.

**TTL ou HC?** São os mesmos CIs; muda a tensão do "1". Para HC e AC, use a biblioteca `hc`.

**Experimental (`_X`):** o datasheet limita o período do clock e o testador pode ser lento demais. Uma reprovação ali não condena o CI. Se um chip bom passar, conte para nós.

## O que tem no repositório

| Pasta | Conteúdo |
|---|---|
| `vetores/` | Bibliotecas prontas para o PG4UW |
| `docs/` | Tutorial, lista de CIs e exemplos |
| `arquivao/` | Tudo num arquivo só, em `.json` e `.txt`, para quem tem outro testador |
| `gerador/` | O programa em Python e os modelos dos CIs |

## Formato do arquivão

Uma linha por vetor, um caractere por pino, do pino 1 ao último: `G` terra, `V` alimentação, `0` e `1` entradas, `C` e `K` pulsos, `L`, `H` e `Z` saídas esperadas, `X` não conferir. Primeiro soltam-se os pinos de barramento, depois aplicam-se os níveis, depois os pulsos, e por fim lê-se. Nos testes gerados, a ordem dos níveis não importa.

## Mudanças

- **v1.05 (25/12/2026):** 50 testes ganharam um vetor inicial com todas as entradas em 0. Antes, eles supunham que os pinos já começavam em 0, coisa que o testador não garante, e um CI bom podia reprovar logo no começo. Os afetados são principalmente registradores, contadores e memórias, como 74163, 74174, 74273 e 74595. **Se você baixou a v1.04, troque os arquivos.**
- **v1.04 (25/12/2026):** primeira versão pública.

## Como foi feito

Cada CI tem um modelo funcional escrito a partir de databooks da TI, Motorola/ON, Intersil, Intel, MOS Technology, Rockwell e Zilog. Um programa simula defeitos (pinos presos, curtos entre vizinhos, bits travados) e procura vetores que os acusem.

| | Testes | Falhas acusadas |
|---|---|---|
| CIs lógicos | 552 | 24.828 de 24.977 |
| Memórias, periféricos, CPU e displays | 70 | 12.940 de 14.443 |

Depois, os modelos foram comparados com bibliotecas de terceiros, só como "concorda" ou "discorda". Nenhum vetor de terceiros foi copiado.

## O que os testes não fazem

- Não medem velocidade, corrente, limiar nem consumo. Aprovado não quer dizer perfeito.
- 4020, 4040 e 4060: os últimos estágios só são vistos em zero.
- Periféricos: nada de varredura de vídeo ou teclado. A parte serial, quando existe, é testada só em parte ou não é testada.
- Família Z80: o datasheet pede VCC - 0,6 V no clock, e o modo CMOS do testador dá 4/5 de VCC. Falta confirmar na bancada.

## Ajude

O que mais falta é **bancada**. Abra uma *issue* com o CI e o fabricante, o nome do teste, se passou, e o log do PG4UW se falhou. Um chip sabidamente ruim que reprova vale tanto quanto um bom que passa.

## Licença

Vetores e documentação: [CC BY 4.0](LICENCA.md), cite **Tabajara Labs**. Gerador: MIT.

BeeProg+ e PG4UW são produtos da Elnec. Este projeto não tem vínculo com a Elnec nem com os fabricantes citados.
