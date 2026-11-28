# Análise Experimental de Algoritmos de Ordenação

![Python](https://img.shields.io/badge/Python-3-blue?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?logo=scipy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557c)

Comparação experimental do tempo de execução do **Quick Sort recursivo**, do **Quick Sort iterativo** e do **Merge Sort**, com número de repetições estimado para erro de 5% e 95% de confiança, intervalos de confiança, ANOVA e teste de Tukey.

Trabalho 2 da disciplina de **Análise de Algoritmos** (Prof. Artur Ricardo Bizon), Departamento de Sistemas e Computação, FURB.

**Autores:** Miguel Davi Serpa Wust e Gustavo Dala Rosa Bacca

---

## Resultado em uma frase

O **Merge Sort foi o mais lento** nos três tamanhos de entrada (entre 1,8 e 2,0 vezes o tempo dos Quick Sort), e o **Quick Sort recursivo foi cerca de 2% a 4% mais rápido** que o iterativo.

![Tempo médio de ordenação com IC de 95%](tempos.png)

| N | Algoritmo | Média (ms) | IC 95% (ms) |
| ---: | --- | ---: | :---: |
| 10.000 | Quick Sort recursivo | 20,68 | [20,60; 20,76] |
| 10.000 | Quick Sort iterativo | 21,60 | [21,50; 21,70] |
| 10.000 | Merge Sort | 41,94 | [41,63; 42,24] |
| 50.000 | Quick Sort recursivo | 130,71 | [130,29; 131,13] |
| 50.000 | Quick Sort iterativo | 133,35 | [131,55; 135,16] |
| 50.000 | Merge Sort | 247,44 | [246,05; 248,84] |
| 100.000 | Quick Sort recursivo | 278,05 | [273,83; 282,28] |
| 100.000 | Quick Sort iterativo | 285,76 | [283,02; 288,51] |
| 100.000 | Merge Sort | 532,11 | [531,25; 532,98] |

Os intervalos de confiança dos três algoritmos não se sobrepõem em nenhum tamanho. A ANOVA (p < 0,001) e o teste de Tukey confirmam as diferenças, e o Kruskal-Wallis, que não exige normalidade, chega à mesma conclusão. Os números completos estão em [`resumo.csv`](resumo.csv) e [`testes.csv`](testes.csv).

> Tempos medidos em Intel Core i5-3470, 16 GB de RAM DDR3, Windows 10 e Python. Em outra máquina os valores absolutos mudam; o esperado é que a ordem entre os algoritmos se mantenha.

---

## Como funciona o experimento

1. **Entrada.** Para cada N (10.000, 50.000 e 100.000) é gerado um vetor de inteiros aleatórios entre 0 e 1.000.000 (semente 42). Os três algoritmos ordenam cópias do **mesmo vetor**.
2. **Medição.** `time.perf_counter`, coletor de lixo desativado durante a contagem, uma execução de aquecimento descartada e conferência do resultado contra `sorted()` fora do tempo medido.
3. **Número de repetições.** Uma amostra inicial de 10 execuções estima o número necessário para erro de 5% com 95% de confiança:

   ```
   n = ceil( (z · s / (e · média))² ),   z = 1,96,   e = 0,05
   ```

   O mínimo é 10 execuções e o teto é 200. Como o intervalo usa a distribuição t de Student (mais larga que z com poucas amostras), o script confere a semilargura do intervalo e acrescenta execuções até ela ficar em até 5% da média.
4. **Comparação.** Sobreposição dos intervalos de confiança de 95%; depois ANOVA de um fator com Tukey (`scipy.stats.tukey_hsd`). Os pressupostos são checados com Shapiro-Wilk e Levene, e o Kruskal-Wallis serve de verificação não paramétrica.

## Os algoritmos

| Algoritmo | Ideia | Observação desta implementação |
| --- | --- | --- |
| Quick Sort recursivo | Particiona em torno de um pivô e ordena cada parte por chamadas recursivas | Pivô central; ordena no próprio vetor |
| Quick Sort iterativo | Mesma partição, com pilha explícita no lugar da recursão | Pivô central; ordena no próprio vetor |
| Merge Sort | Divide ao meio, ordena cada metade e intercala | Cria listas novas a cada divisão e intercalação |

## Estrutura do repositório

```
.
├── analise_ordenacao.py   # implementação dos algoritmos e do experimento
├── dados_brutos.csv       # um tempo por linha (algoritmo, N, repetição, tempo_s)
├── resumo.csv             # n estimado, média, desvio e IC 95% por algoritmo e N
├── testes.csv             # Shapiro, Levene, ANOVA, Kruskal e Tukey por N
├── tempos.png             # gráfico das médias com IC 95%
└── README.md
```

## Como executar

Requisitos: Python 3 e as bibliotecas `numpy`, `scipy` (1.8 ou mais nova) e `matplotlib`.

```bash
python -m pip install numpy scipy matplotlib
python analise_ordenacao.py
```

No Windows, se `python` não for reconhecido, use `py` no lugar. A execução leva alguns minutos e, ao final, regrava os quatro arquivos de resultado na pasta do script. Para tempos mais estáveis, feche outros programas durante o teste.

## Limitações

- Cada N usa um único vetor aleatório, e todas as medições vêm de uma só máquina.
- A implementação é em Python (linguagem interpretada); em linguagens compiladas a diferença entre os algoritmos pode ser menor.
- Não foram testadas entradas já ordenadas, em ordem inversa ou com muitos valores repetidos.
