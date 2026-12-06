import csv
import unittest
from pathlib import Path

from main import METODOS, executar
from minic.cyk import fnc, normalizar, reconhecer
from minic.grammar import EOF, EPSILON, Grammar, gramatica
from minic.lexer import LexicalError, scan
from minic.preditivo import Preditivo

EXEMPLOS = Path(__file__).resolve().parents[1] / "exemplos"


class TestesMiniC(unittest.TestCase):
    def test_casos_dos_tres_metodos(self):
        with (EXEMPLOS / "casos.csv").open(encoding="utf-8") as arquivo:
            for nome, esperado in csv.reader(arquivo):
                fonte = (EXEMPLOS / nome).read_text(encoding="utf-8")
                tokens = tuple(t.kind for t in scan(fonte)[:-1])
                for metodo in METODOS:
                    with self.subTest(arquivo=nome, metodo=metodo):
                        self.assertEqual(executar(tokens, metodo), esperado == "ACEITA")

    def test_retrocesso_depois_do_sucesso_local(self):
        rastro = []
        self.assertTrue(executar(("id", "(", ")", ";"), "backtracking", rastro.append))
        falha = next(i for i, s in enumerate(rastro) if "esperava ';', encontrou '('" in s)
        self.assertIn("restaura posição 0", rastro[falha + 1])
        self.assertIn("Acao -> id ( )", rastro[falha + 2])

    def test_funcoes_e_selecao_ll1(self):
        g = gramatica(True)
        for nome in g.nonterminals:
            self.assertTrue(callable(getattr(Preditivo, nome)))
            usadas = set()
            for indice in g.by_lhs[nome]:
                selecao = g.first_of(g.productions[indice].rhs)
                if EPSILON in selecao:
                    selecao = (selecao - {EPSILON}) | g.follow[nome]
                self.assertTrue(usadas.isdisjoint(selecao), (nome, selecao & usadas))
                usadas.update(selecao)

    def test_forma_normal(self):
        forma = fnc()
        variaveis = set().union(*forma.terminais.values(), *forma.pares.values())
        for terminal in forma.terminais:
            self.assertNotIn(terminal, variaveis)
        for b, c in forma.pares:
            self.assertIn(b, variaveis)
            self.assertIn(c, variaveis)
            self.assertNotIn(forma.inicio, (b, c))
        self.assertFalse(forma.aceita_vazia)

    def test_propagacao_de_anulaveis_e_s0(self):
        gr = Grammar("A", [("A", ("B", "C")), ("B", ()), ("B", ("b",)),
                           ("C", ()), ("C", ("c",))])
        forma = normalizar(gr)
        for entrada in [(), ("b",), ("c",), ("b", "c")]:
            self.assertTrue(reconhecer(entrada, forma=forma)[0])
        self.assertFalse(reconhecer(("c", "b"), forma=forma)[0])

    def test_scanner(self):
        itens = scan("/* comentário */\nf(); // fim")
        self.assertEqual([t.kind for t in itens], ["id", "(", ")", ";", EOF])
        self.assertEqual((itens[0].line, itens[0].column), (2, 1))
        with self.assertRaises(LexicalError):
            scan("x = @;")

    def test_operadores_e_construcoes(self):
        for fonte in ["{ int i; for (int j=0; j<=2; j=j+1) {} }",
                      "{ if (!x || +x >= -2 && x != (1 + 2) % 3) {} }",
                      "{ for (; x == y;) {} x = (x / 2) * 2; }"]:
            tokens = tuple(t.kind for t in scan(fonte)[:-1])
            for metodo in METODOS:
                with self.subTest(fonte=fonte, metodo=metodo):
                    self.assertTrue(executar(tokens, metodo))


if __name__ == "__main__":
    unittest.main()
