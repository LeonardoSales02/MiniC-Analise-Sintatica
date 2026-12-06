import subprocess
import sys
import unittest
from pathlib import Path

PROJETO = Path(__file__).resolve().parents[1]


def abrir_menu(*respostas):
    processo = subprocess.run(
        [sys.executable, "-X", "utf8", "main.py"], cwd=PROJETO,
        input="\n".join(respostas) + "\n", capture_output=True,
        encoding="utf-8", timeout=10, check=True,
    )
    return processo.stdout


class TestesMenu(unittest.TestCase):
    def test_passos_independentes_e_explicacao_na_mesma_sessao(self):
        saida = abrir_menu("1", "f();", "s", "1",
                           "2", "1", "1", "f(); ;", "n", "0")
        self.assertEqual(saida.count("Menu principal"), 3)
        self.assertEqual(saida.count("Ver passos?"), 2)
        self.assertEqual(saida.count("Voltar ao menu"), 3)
        self.assertEqual(saida.count("Tabela CYK por comprimento"), 1)
        self.assertEqual(saida.count(": ACEITA"), 3)
        self.assertEqual(saida.count(": REJEITA"), 3)
        for titulo in ("Preditivo (descendente", "Backtracking (descendente", "CYK (ascendente)"):
            self.assertIn(titulo, saida)

    def test_erro_lexico_permite_voltar_ao_menu(self):
        saida = abrir_menu("1", "x = @;", "", "1", "0")
        self.assertIn("Erro léxico", saida)
        self.assertEqual(saida.count("Menu principal"), 2)
        self.assertIn("Voltar ao menu", saida)
