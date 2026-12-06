"""Interface de terminal para executar, inspecionar e testar o recorte MiniC."""
import argparse
from pathlib import Path
import sys

from minic import cyk, retrocesso
from minic.grammar import gramatica
from minic.lexer import LexicalError, scan
from minic.preditivo import Preditivo

BASE = Path(__file__).resolve().parent
METODOS = ("preditivo", "backtracking", "cyk")


def executar(tokens, metodo, registrar=None):
    log = registrar or (lambda mensagem: None)
    if metodo == "preditivo":
        return Preditivo(tokens, log).reconhecer()
    if metodo == "backtracking":
        return retrocesso.reconhecer(tokens, log)
    aceito, tabela = cyk.reconhecer(tokens, registrar)
    if registrar:
        registrar("Tabela CYK por comprimento; intervalos [início,fim):")
        for linha in cyk.linhas_tabela(tokens, tabela):
            registrar(linha)
        if tokens:
            registrar(f"S0 {'presente' if aceito else 'ausente'} em [0,{len(tokens)})")
    return aceito


def analisar(fonte, metodos, passos=False):
    itens = scan(fonte)
    tokens = tuple(t.kind for t in itens[:-1])  # O marcador final fica fora da cadeia.
    print("Tokens:", " ".join(tokens) or "ε")
    if passos:
        for i, t in enumerate(itens[:-1]):
            print(f"  {i:2}  {t.lexeme!r} -> {t.kind}  (linha {t.line}, coluna {t.column})")
    resultados = []
    for metodo in metodos:
        if passos:
            print(f"\n[{metodo}]")
        aceito = executar(tokens, metodo, print if passos else None)
        print(f"{metodo}: {'ACEITA' if aceito else 'REJEITA'}")
        resultados.append(aceito)
    return resultados


def testes():
    import csv
    ok = True
    with (BASE / "exemplos" / "casos.csv").open(encoding="utf-8") as arquivo:
        for nome, esperado in csv.reader(arquivo):
            print(f"\n{nome} | esperado: {esperado}")
            fonte = (BASE / "exemplos" / nome).read_text(encoding="utf-8")
            resultados = analisar(fonte, METODOS)
            ok = all(r == (esperado == "ACEITA") for r in resultados) and ok
    print("\n" + ("Todos os resultados conferem." if ok else "Divergência encontrada."))
    return 0 if ok else 1


def perguntar_passos():
    while True:
        try:
            resposta = input("Ver passos? [s/N] ").strip().casefold()
        except EOFError:
            return False
        if resposta in ("s", "sim"):
            return True
        if resposta in ("", "n", "não", "nao"):
            return False
        print("Digite s para sim ou n para não.")


def escolher_opcao(opcoes):
    for numero, rotulo in opcoes.items():
        print(f"{numero} - {rotulo}")
    while True:
        escolha = input("Escolha uma opção: ").strip()
        if escolha in opcoes:
            return escolha
        print("Opção inválida. Digite um dos números exibidos.")


def explicar_metodos():
    print("\nPreditivo (descendente recursivo)")
    print("Começa no símbolo inicial e usa o próximo token para escolher uma regra. "
          "Em f();, lê o nome e reconhece a chamada quando vê o parêntese.")
    print("\nBacktracking (descendente com retrocesso)")
    print("Guarda a posição antes de testar uma regra. Em f();, tenta ler apenas o nome. "
          "Ao esperar ';' e encontrar '(', volta e tenta a regra da chamada.")
    print("\nCYK (ascendente)")
    print("Usa a gramática na Forma Normal de Chomsky e preenche uma tabela. "
          "Primeiro reconhece cada token, depois combina trechos vizinhos. "
          "Em f();, aceita quando o símbolo inicial aparece na célula dos quatro tokens.")


def menu():
    while True:
        print("\nMiniC | Menu principal")
        escolha = escolher_opcao({
            "1": "Analisar um trecho de MiniC",
            "2": "Explicar os três métodos",
            "0": "Sair",
        })
        if escolha == "0":
            return 0
        if escolha == "1":
            fonte = input("Digite um trecho de MiniC em uma linha (ex.: f();): ")
            passos = perguntar_passos()
            try:
                analisar(fonte, METODOS, passos)
            except LexicalError as erro:
                print(erro)
        else:
            explicar_metodos()
        print()
        if escolher_opcao({"1": "Voltar ao menu", "0": "Sair"}) == "0":
            return 0


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    grupo = cli.add_mutually_exclusive_group()
    grupo.add_argument("arquivo", nargs="?", type=Path, help="fonte MiniC em UTF-8")
    grupo.add_argument("--texto", help="trecho de código entre aspas")
    grupo.add_argument("--testes", action="store_true", help="executa a bateria registrada")
    grupo.add_argument("--gramaticas", action="store_true", help="mostra a GLC, a preditiva e a FNC")
    cli.add_argument("--metodo", choices=("todos",) + METODOS, default="todos")
    cli.add_argument("--passos", action="store_true", help="mostra o rastro e a tabela do CYK")
    args = cli.parse_args()
    if len(sys.argv) == 1:
        try:
            return menu()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
    if args.testes:
        return testes()
    if args.gramaticas:
        for modo in (False, True):
            g = gramatica(modo)
            print(g.name + " (símbolo inicial Inicio)")
            for p in g.productions:
                print(p)
        print("FNC (símbolo inicial S0)")
        print("\n".join(cyk.fnc().linhas()))
        return 0
    try:
        passos = args.passos
        if args.arquivo:
            fonte = args.arquivo.read_text(encoding="utf-8-sig")
        elif args.texto is not None:
            fonte = args.texto
        else:
            fonte = input("Digite um trecho de MiniC, por exemplo f(); > ")
            passos = passos or perguntar_passos()
        metodos = METODOS if args.metodo == "todos" else (args.metodo,)
        return 0 if all(analisar(fonte, metodos, passos)) else 1
    except LexicalError as erro:
        print(erro, file=sys.stderr)
        return 1
    except (UnicodeError, OSError, EOFError) as erro:
        print(erro, file=sys.stderr)
        return 2


if __name__ == "__main__":
    # Mantém ε, ∅ e acentos nos rastros redirecionados no Windows.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
