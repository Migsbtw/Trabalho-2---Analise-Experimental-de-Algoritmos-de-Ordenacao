import csv
import gc
import math
import os
import random
import statistics as st
import sys
import time

import numpy as np
from scipy import stats

sys.setrecursionlimit(10_000)

AQUI = os.path.dirname(os.path.abspath(__file__))
TAMANHOS = (10_000, 50_000, 100_000)
PILOTO = 10          
ERRO = 0.05          
CONFIANCA = 0.95     
TETO_N = 200         
SEMENTE = 42

def particiona(a, lo, hi):
    mid = (lo + hi) // 2                     
    a[mid], a[hi] = a[hi], a[mid]
    p, i = a[hi], lo
    for j in range(lo, hi):
        if a[j] < p:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]
    return i

def quick_rec(a, lo=0, hi=None):
    if hi is None:
        hi = len(a) - 1
    if lo < hi:
        p = particiona(a, lo, hi)
        quick_rec(a, lo, p - 1)
        quick_rec(a, p + 1, hi)


def quick_iter(a):
    pilha = [(0, len(a) - 1)]
    while pilha:
        lo, hi = pilha.pop()
        if lo < hi:
            p = particiona(a, lo, hi)
            pilha.append((lo, p - 1))
            pilha.append((p + 1, hi))

def merge_sort(a):
    if len(a) <= 1:
        return a
    m = len(a) // 2
    e, d = merge_sort(a[:m]), merge_sort(a[m:])
    saida, i, j = [], 0, 0
    while i < len(e) and j < len(d):
        if e[i] <= d[j]:
            saida.append(e[i]); i += 1
        else:
            saida.append(d[j]); j += 1
    saida.extend(e[i:])
    saida.extend(d[j:])
    return saida

ALGS = {
    "QuickRec": lambda a: quick_rec(a),
    "QuickIter": lambda a: quick_iter(a),
    "MergeSort": lambda a: merge_sort(a),
}

def medir(f, base, esperado):
    a = base.copy()                         
    gc.collect()
    gc.disable()                         
    t0 = time.perf_counter()
    r = f(a)
    t = time.perf_counter() - t0
    gc.enable()
    res = r if r is not None else a
    assert res == esperado                    
    return t


def n_necessario(amostra, erro=ERRO, conf=CONFIANCA):
    z = stats.norm.ppf(1 - (1 - conf) / 2)    
    return math.ceil((z * st.stdev(amostra) / (erro * st.mean(amostra))) ** 2)


def ic(amostra, conf=CONFIANCA):
    n, m = len(amostra), st.mean(amostra)
    h = stats.t.ppf(1 - (1 - conf) / 2, n - 1) * st.stdev(amostra) / math.sqrt(n)
    return m - h, m + h

def main():
    random.seed(SEMENTE)
    brutos, resumo, testes = [], [], []

    for N in TAMANHOS:
        base = [random.randint(0, 10 ** 6) for _ in range(N)]
        esperado = sorted(base)
        dados = {}
        print(f"\n===== N = {N} =====", flush=True)

        for nome, f in ALGS.items():
            medir(f, base, esperado)    
            piloto = [medir(f, base, esperado) for _ in range(PILOTO)]
            n_est = n_necessario(piloto)
            n_final = min(max(n_est, PILOTO), TETO_N)
            extra = [medir(f, base, esperado) for _ in range(n_final - PILOTO)]
            amostra = piloto + extra
            
            while len(amostra) < TETO_N:
                lo_, hi_ = ic(amostra)
                if (hi_ - lo_) / 2 <= ERRO * st.mean(amostra):
                    break
                amostra.append(medir(f, base, esperado))
            n_final = len(amostra)
            dados[nome] = amostra

            
            n_est_final = n_necessario(amostra)
            lo, hi = ic(amostra)
            m, s = st.mean(amostra), st.stdev(amostra)
            for k, t in enumerate(amostra, 1):
                brutos.append([nome, N, k, f"{t:.6f}"])
            resumo.append([nome, N, n_est, n_final, n_est_final, f"{m:.6f}",
                           f"{s:.6f}", f"{lo:.6f}", f"{hi:.6f}",
                           f"{(hi - lo) / 2 / m * 100:.2f}"])
            aviso = " (limitado pelo teto)" if n_est > TETO_N else ""
            print(f"{nome}: n_est={n_est}{aviso}, n_usado={n_final}, media={m:.4f}s, "
                  f"IC95%=[{lo:.4f}; {hi:.4f}]", flush=True)

        nomes = list(dados)
        for i in range(len(nomes)):
            for j in range(i + 1, len(nomes)):
                a_lo, a_hi = ic(dados[nomes[i]])
                b_lo, b_hi = ic(dados[nomes[j]])
                sobrepoe = not (a_hi < b_lo or b_hi < a_lo)
                print(f"  IC {nomes[i]} x {nomes[j]}: {'SE SOBREPOEM' if sobrepoe else 'nao se sobrepoem'}")
                testes.append([N, "sobreposicao_IC", f"{nomes[i]} x {nomes[j]}",
                               "sim" if sobrepoe else "nao", ""])

        for nome, amostra in dados.items():
            w, p = stats.shapiro(amostra)
            testes.append([N, "shapiro", nome, f"{w:.4f}", f"{p:.4g}"])
        lev = stats.levene(*dados.values())
        testes.append([N, "levene", "todos", f"{lev.statistic:.4f}", f"{lev.pvalue:.4g}"])

        anova = stats.f_oneway(*dados.values())
        kw = stats.kruskal(*dados.values())
        print(f"ANOVA: F={anova.statistic:.2f}, p={anova.pvalue:.3g} | Kruskal: p={kw.pvalue:.3g}")
        testes.append([N, "anova", "todos", f"{anova.statistic:.4f}", f"{anova.pvalue:.4g}"])
        testes.append([N, "kruskal", "todos", f"{kw.statistic:.4f}", f"{kw.pvalue:.4g}"])

        tk = stats.tukey_hsd(*dados.values())
        ic_tk = tk.confidence_interval(confidence_level=CONFIANCA)
        for i in range(len(nomes)):
            for j in range(i + 1, len(nomes)):
                dif = st.mean(dados[nomes[i]]) - st.mean(dados[nomes[j]])
                print(f"  Tukey {nomes[i]} - {nomes[j]}: dif={dif:+.4f}s, p={tk.pvalue[i][j]:.3g}")
                testes.append([N, "tukey", f"{nomes[i]} - {nomes[j]}", f"{dif:.6f}",
                               f"{tk.pvalue[i][j]:.4g}"])

    def grava(nome, cab, linhas):
        with open(os.path.join(AQUI, nome), "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(cab)
            w.writerows(linhas)

    grava("dados_brutos.csv", ["algoritmo", "N", "repeticao", "tempo_s"], brutos)
    grava("resumo.csv", ["algoritmo", "N", "n_estimado_piloto", "n_usado",
                         "n_estimado_final", "media_s", "desvio_s", "ic95_inf",
                         "ic95_sup", "semilargura_pct"], resumo)
    grava("testes.csv", ["N", "teste", "comparacao", "estatistica_ou_dif", "p_valor"], testes)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4))
    cores = {"QuickRec": "#1f77b4", "QuickIter": "#ff7f0e", "MergeSort": "#2ca02c"}
    larg = 0.25
    for k, nome in enumerate(ALGS):
        linhas = [r for r in resumo if r[0] == nome]
        medias = [float(r[5]) for r in linhas]
        erros = [(float(r[8]) - float(r[7])) / 2 for r in linhas]
        xs = [i + (k - 1) * larg for i in range(len(TAMANHOS))]
        ax.bar(xs, medias, larg, yerr=erros, capsize=3, label=nome, color=cores[nome])
    ax.set_xticks(range(len(TAMANHOS)))
    ax.set_xticklabels([f"{n:,}".replace(",", ".") for n in TAMANHOS])
    ax.set_xlabel("Tamanho da entrada (N)")
    ax.set_ylabel("Tempo médio (s)")
    ax.set_title("Tempo médio de ordenação com IC de 95%")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(AQUI, "tempos.png"), dpi=200)
    print("\nArquivos gerados em", AQUI)

if __name__ == "__main__":
    main()
