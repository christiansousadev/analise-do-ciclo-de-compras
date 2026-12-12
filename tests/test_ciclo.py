import tempfile
import unittest
from pathlib import Path

from ciclo_compras.__main__ import analisar

RAIZ = Path(__file__).resolve().parents[1]


class CicloTest(unittest.TestCase):
    def test_gabaritos(self):
        with tempfile.TemporaryDirectory() as tmp:
            saida = Path(tmp)
            analisar(RAIZ / "dados/exemplo/eventos.csv", saida)
            for esperado in (RAIZ / "esperado").glob("*.csv"):
                self.assertEqual(esperado.read_text(encoding="utf8").splitlines(),
                                 (saida / esperado.name).read_text(encoding="utf8").splitlines())

    def test_conflitos_e_salto(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            eventos = pasta / "entrada.csv"
            eventos.write_text("evento_id,pedido_id,etapa,ocorrido_em\n"
                               "E1,X,ABERTO,2026-04-06T08:00Z\n"
                               "E1,Y,ABERTO,2026-04-06T08:00Z\n"
                               "E2,Z,RECEBIDO,2026-04-07T08:00Z\n", encoding="utf8")
            analisar(eventos, pasta)
            erros = (pasta / "inconsistencias.csv").read_text(encoding="utf8")
            self.assertTrue(all(f"{pedido}," in erros for pedido in "XYZ"))
            self.assertIn("mediana_total_h,\n", (pasta / "resumo.csv").read_text())
