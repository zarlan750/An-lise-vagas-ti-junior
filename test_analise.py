"""Testes da análise de vagas — classificação, dedup e contagens."""

import unittest
from pathlib import Path

import pandas as pd

from analise_vagas import (
    carregar,
    classificar_area,
    classificar_modalidade,
    classificar_nivel,
)

BASE = Path(__file__).parent


class TestClassificacao(unittest.TestCase):
    def test_area_suporte(self):
        self.assertEqual(classificar_area("analista de suporte júnior chamados"), "Suporte de TI")

    def test_area_dados(self):
        self.assertEqual(classificar_area("analista de dados sql python power bi"), "Dados")

    def test_area_ciberseguranca(self):
        self.assertEqual(classificar_area("monitoramento soc siem firewall"), "Cibersegurança")

    def test_area_outro(self):
        self.assertEqual(classificar_area("vendedor de loja atendimento ao público"), "Outro")

    def test_nivel(self):
        self.assertEqual(classificar_nivel("vaga júnior sem experiência"), "Júnior / Estágio")
        self.assertEqual(classificar_nivel("analista pleno"), "Pleno")
        self.assertEqual(classificar_nivel("engenheiro sênior"), "Sênior")

    def test_modalidade(self):
        self.assertEqual(classificar_modalidade("Remoto"), "Remoto")
        self.assertEqual(classificar_modalidade("Híbrido - São Paulo"), "Híbrido")
        self.assertEqual(classificar_modalidade(""), "Não informado")

    def test_modalidade_lida_tambem_da_coluna_tipo(self):
        import csv
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "alertas.csv"
            with open(caminho, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["data", "titulo", "empresa", "fonte", "local", "tipo", "link", "descricao"])
                w.writerow(["2026-12-08", "Assistente de Suporte", "Empresa X", "LinkedIn", "Cajamar SP", "Híbrido", "https://exemplo.com/1", "Suporte"])
            df = carregar(caminho)
            self.assertEqual(df.iloc[0]["modalidade"], "Híbrido")


class TestDadosExemplo(unittest.TestCase):
    def test_exemplo_tem_13_unicas(self):
        df = carregar(BASE / "dados" / "alertas_exemplo.csv")
        self.assertEqual(len(df), 13)

    def test_suporte_e_a_maior_area(self):
        df = carregar(BASE / "dados" / "alertas_exemplo.csv")
        contagem = df["area"].value_counts().to_dict()
        self.assertEqual(contagem.get("Suporte de TI"), 6)
        self.assertGreater(contagem.get("Suporte de TI", 0), contagem.get("Dados", 0))


if __name__ == "__main__":
    unittest.main()
