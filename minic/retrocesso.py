"""Busca em profundidade. Cada gerador devolve posições finais candidatas."""
from .grammar import EOF, gramatica


def reconhecer(tokens, registrar):
    g = gramatica()

    def sequencia(rhs, pos):
        if not rhs:
            yield pos
            return
        primeiro, *resto = rhs
        if primeiro in g.nonterminals:
            for fim in alternativas(primeiro, pos):
                yield from sequencia(resto, fim)
        elif pos < len(tokens) and tokens[pos] == primeiro:
            registrar(f"consome {primeiro!r}: {pos} -> {pos + 1}")
            yield from sequencia(resto, pos + 1)
        else:
            atual = tokens[pos] if pos < len(tokens) else EOF
            registrar(f"falha em {pos}: esperava {primeiro!r}, encontrou {atual!r}")

    def alternativas(nome, inicio):
        for indice, numero in enumerate(g.by_lhs[nome]):
            rhs = g.productions[numero].rhs
            if indice:
                registrar(f"restaura posição {inicio} para a próxima alternativa de {nome}")
            registrar(f"ponto de escolha {inicio}: {nome} -> {' '.join(rhs) or 'ε'}")
            # O índice inicial fica salvo neste quadro durante a exploração do restante.
            yield from sequencia(rhs, inicio)

    for fim in alternativas(g.start, 0):
        if fim == len(tokens):
            registrar(f"fim na posição {fim}: entrada completa")
            return True
        registrar(f"prefixo termina em {fim}: sobrou {tokens[fim]!r}; retoma a busca")
    registrar("alternativas esgotadas: nenhuma cobre a entrada completa")
    return False
