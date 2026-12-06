"""Conversão de GLC para FNC e reconhecimento CYK sobre a cadeia de tokens."""
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache

from .grammar import gramatica


@dataclass
class FormaNormal:
    inicio: str
    aceita_vazia: bool
    terminais: dict
    pares: dict

    def linhas(self):
        regras = defaultdict(list)
        for terminal, produtores in self.terminais.items():
            for nome in produtores:
                regras[nome].append(repr(terminal))
        for (b, c), produtores in self.pares.items():
            for nome in produtores:
                regras[nome].append(f"{b} {c}")
        if self.aceita_vazia:
            regras[self.inicio].append("ε")
        for nome in sorted(regras):
            yield nome + " -> " + " | ".join(sorted(regras[nome]))


def normalizar(g):
    # S0 é exclusivo da gramática normalizada e nunca aparece à direita.
    inicial = "S0"
    nao_terminais = set(g.nonterminals) | {inicial}
    regras = {(inicial, (g.start,))}
    marcadores = {}
    sufixos = {}

    def isolar(simbolo):
        if simbolo in g.nonterminals:
            return simbolo
        if simbolo not in marcadores:
            marcador = f"T{len(marcadores) + 1:02}"
            marcadores[simbolo] = marcador
            regras.add((marcador, (simbolo,)))
            nao_terminais.add(marcador)
        return marcadores[simbolo]

    def binarizar(direita):
        if len(direita) <= 2:
            return direita
        resto = direita[1:]
        if resto not in sufixos:
            auxiliar = f"B{len(sufixos) + 1:02}"
            sufixos[resto] = auxiliar
            nao_terminais.add(auxiliar)
            regras.add((auxiliar, binarizar(resto)))
        return (direita[0], sufixos[resto])

    for p in g.productions:
        rhs = p.rhs
        if len(rhs) >= 2:
            rhs = binarizar(tuple(isolar(s) for s in rhs))
        regras.add((p.lhs, rhs))

    # Depois de binarizar, cada regra tem no máximo dois símbolos anuláveis.
    anulaveis = set()
    while True:
        novos = {a for a, rhs in regras if all(s in anulaveis for s in rhs)}
        if novos <= anulaveis:
            break
        anulaveis.update(novos)

    sem_vazias = {(a, rhs) for a, rhs in regras if rhs}
    for a, rhs in regras:
        if len(rhs) == 2:
            b, c = rhs
            if b in anulaveis:
                sem_vazias.add((a, (c,)))
            if c in anulaveis:
                sem_vazias.add((a, (b,)))

    unitarias = defaultdict(set)
    concretas = defaultdict(set)
    for a, rhs in sem_vazias:
        if len(rhs) == 1 and rhs[0] in nao_terminais:
            unitarias[a].add(rhs[0])
        else:
            concretas[a].add(rhs)
    terminais, pares = defaultdict(set), defaultdict(set)
    for a in nao_terminais:
        fila, visitados = [a], {a}
        while fila:
            atual = fila.pop()
            for rhs in concretas[atual]:
                if len(rhs) == 1:
                    terminais[rhs[0]].add(a)
                else:
                    pares[rhs].add(a)
            for vizinho in unitarias[atual] - visitados:
                visitados.add(vizinho)
                fila.append(vizinho)
    return FormaNormal(inicial, inicial in anulaveis, dict(terminais), dict(pares))


@lru_cache(maxsize=1)
def fnc():
    return normalizar(gramatica())


def reconhecer(tokens, registrar=None, forma=None):
    forma = forma or fnc()
    n = len(tokens)
    tabela = {}
    if n == 0:
        if registrar:
            registrar("cadeia vazia: verifica se a FNC admite S0 -> ε")
        return forma.aceita_vazia, tabela
    for i, terminal in enumerate(tokens):
        tabela[i, i + 1] = set(forma.terminais.get(terminal, ()))
    for tamanho in range(2, n + 1):
        for i in range(n - tamanho + 1):
            j = i + tamanho
            celula = set()
            for k in range(i + 1, j):
                for b in sorted(tabela[i, k]):
                    for c in sorted(tabela[k, j]):
                        pais = forma.pares.get((b, c), ())
                        if pais:
                            celula.update(pais)
                            if registrar:
                                registrar(f"[{i},{k}) {b} + [{k},{j}) {c} -> "
                                          f"[{i},{j}) {', '.join(sorted(pais))}")
            tabela[i, j] = celula
    return forma.inicio in tabela[0, n], tabela


def linhas_tabela(tokens, tabela):
    if not tokens:
        yield "Sem células: 0 tokens."
    for tamanho in range(1, len(tokens) + 1):
        for i in range(len(tokens) - tamanho + 1):
            j = i + tamanho
            conteudo = ", ".join(sorted(tabela[i, j])) or "∅"
            yield f"[{i},{j})  {conteudo}"
