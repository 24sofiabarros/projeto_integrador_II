"""
========================================================================================
Testes Automatizados Obrigatórios — Proteção dos Beneficiários do IPTU Social (Sprint 5 - E3)
Projeto Integrador Eixo II — BIINAR / UFT | SEFIN Palmas-TO

Cobertura exigida (10 cenários):
  1. Idosos
  2. Aposentados
  3. Pensionistas
  4. Pessoas com deficiência de baixa renda (PCD baixa renda)
  5. Registros pertencentes a mais de uma categoria protegida
  6. Dados incompletos ou elegibilidade indeterminada (fail-closed)
  7. Contribuintes não protegidos
  8. Registros protegidos com score elevado
  9. Verificação do ranking final e preservação para auditoria
 10. Verificação dos caminhos de exportação e encaminhamento (Heap, Filtro, CSV)
========================================================================================
"""

import csv
import io
import os
import tempfile
import unittest

import pandas as pd

from src.estruturas.arquitetura_dados import FilaCobrancaHeap
from src.pipeline.carregamento_inferencia import PipelineInferencia
from src.scoring.protecao_social import (
    StatusProtecaoSocial,
    avaliar_protecao_social,
    avaliar_protecao_social_dataframe,
)
from src.scoring.recuperabilidade import (
    FaixaRecuperabilidade,
    ScoringRecuperabilidade,
    calcular_score_lote,
)


def _registro_base(id_devedor: str, **extras) -> dict:
    base = {
        "id_devedor": id_devedor,
        "tributo": "IPTU",
        "tipo_pessoa": "Pessoa Física (PF)",
        "tempo_inscricao_meses": 8.0,
        "valor_principal": 2000.0,
        "juros_multas": 200.0,
        "valor_total_divida": 2200.0,
        "quantidade_debitos": 1,
        "historico_parcelamentos": 1,
        "execucao_ajuizada": "Não",
        "possui_bens": "Sim",
        "contato_atualizado": "Sim",
        "faixa_renda": "2 a 5 SM",
        "regiao": "Plano Diretor Sul",
    }
    base.update(extras)
    return base


class TestProtecaoIPTUSocial(unittest.TestCase):
    """Suite obrigatória de testes de proteção formal dos beneficiários do IPTU Social."""

    def setUp(self):
        self.engine = ScoringRecuperabilidade()
        self.pipeline = PipelineInferencia()

    def test_01_idosos_protegidos(self):
        """1. Idosos confirmados devem ser protegidos e bloqueados da cobrança preditiva."""
        av = avaliar_protecao_social(idoso=True, isencao_iptu_social=False)
        self.assertTrue(av.protegido)
        self.assertFalse(av.elegivel_acao_preditiva)
        self.assertEqual(av.status, StatusProtecaoSocial.PROTEGIDO_IPTU_SOCIAL)
        self.assertIn("idoso", av.categorias_identificadas)

        res = self.engine.calcular_score_individual(
            probabilidade_recuperacao=0.95,
            tempo_inscricao_meses=6.0,
            valor_total_divida=2500.0,
            isencao_iptu_social=False,
            idoso=True,
        )
        self.assertTrue(res.bloqueio_cobranca_social)
        self.assertFalse(res.elegivel_acao_preditiva)
        self.assertIn("Proteção Social", res.canal_recomendado)

    def test_02_aposentados_protegidos(self):
        """2. Aposentados confirmados devem ser excluídos das ações preditivas de cobrança."""
        av = avaliar_protecao_social({"aposentado": "Sim", "isencao_iptu_social": False})
        self.assertTrue(av.protegido)
        self.assertFalse(av.elegivel_acao_preditiva)
        self.assertEqual(av.status, StatusProtecaoSocial.PROTEGIDO_IPTU_SOCIAL)
        self.assertEqual(av.categorias_identificadas, ("aposentado",))

    def test_03_pensionistas_protegidos(self):
        """3. Pensionistas confirmados devem ser excluídos das ações preditivas de cobrança."""
        av = avaliar_protecao_social({"eh_pensionista": "True"})
        self.assertTrue(av.protegido)
        self.assertFalse(av.elegivel_acao_preditiva)
        self.assertEqual(av.status, StatusProtecaoSocial.PROTEGIDO_IPTU_SOCIAL)
        self.assertEqual(av.categorias_identificadas, ("pensionista",))

    def test_04_pcd_baixa_renda_protegidos(self):
        """4. Pessoas com deficiência de baixa renda devem ser protegidas."""
        av = avaliar_protecao_social({"pcd_baixa_renda": True})
        self.assertTrue(av.protegido)
        self.assertFalse(av.elegivel_acao_preditiva)
        self.assertEqual(av.status, StatusProtecaoSocial.PROTEGIDO_IPTU_SOCIAL)
        self.assertIn("pcd_baixa_renda", av.categorias_identificadas)

    def test_05_multiplas_categorias_protegidas(self):
        """5. Registros pertencentes a mais de uma categoria protegida devem registrar todas."""
        av_flags = avaliar_protecao_social(
            idoso=True,
            aposentado=True,
            pensionista=True,
            isencao_iptu_social=True,
        )
        self.assertTrue(av_flags.protegido)
        self.assertFalse(av_flags.elegivel_acao_preditiva)
        self.assertEqual(
            set(av_flags.categorias_identificadas),
            {"idoso", "aposentado", "pensionista"},
        )

        av_texto = avaliar_protecao_social(
            {"categorias_protegidas": "aposentado, pessoa com deficiência de baixa renda"}
        )
        self.assertTrue(av_texto.protegido)
        self.assertEqual(
            set(av_texto.categorias_identificadas),
            {"aposentado", "pcd_baixa_renda"},
        )

    def test_06_dados_incompletos_ou_elegibilidade_indeterminada(self):
        """6. Dados incompletos/indeterminados NÃO devem encaminhar automaticamente à cobrança."""
        casos_indeterminados = [
            {},  # Sem nenhum campo de elegibilidade
            {"isencao_iptu_social": None},
            {"isencao_iptu_social": float("nan")},
            {"isencao_iptu_social": "indeterminado"},
            {"isencao_iptu_social": False, "status_elegibilidade_social": "INCOMPLETO"},
            {"pcd": True},  # PCD sem confirmação de baixa renda (sem inventar teto de renda)
        ]
        for idx, caso in enumerate(casos_indeterminados):
            with self.subTest(caso=idx, payload=caso):
                av = avaliar_protecao_social(caso)
                self.assertEqual(av.status, StatusProtecaoSocial.PENDENTE_VERIFICACAO)
                self.assertTrue(av.elegibilidade_indeterminada)
                self.assertFalse(av.elegivel_acao_preditiva)

        # Em lote, ausência de coluna de elegibilidade também bloqueia encaminhamento (fail-closed)
        df_sem_coluna = pd.DataFrame([_registro_base("DIV-INDET-1")])
        df_scored = calcular_score_lote(df_sem_coluna, [0.92], self.engine)
        self.assertTrue(bool(df_scored.loc[0, "bloqueio_cobranca_social"]))
        self.assertFalse(bool(df_scored.loc[0, "elegivel_acao_preditiva"]))
        self.assertEqual(
            df_scored.loc[0, "status_protecao_social"],
            StatusProtecaoSocial.PENDENTE_VERIFICACAO.value,
        )

    def test_07_contribuintes_nao_protegidos_elegiveis(self):
        """7. Contribuintes verificados como não protegidos permanecem elegíveis à fila."""
        av = avaliar_protecao_social({"isencao_iptu_social": False, "idoso": False})
        self.assertFalse(av.protegido)
        self.assertFalse(av.elegibilidade_indeterminada)
        self.assertTrue(av.elegivel_acao_preditiva)
        self.assertEqual(av.status, StatusProtecaoSocial.NAO_PROTEGIDO)

        res = self.engine.calcular_score_individual(
            probabilidade_recuperacao=0.92,
            tempo_inscricao_meses=6.0,
            valor_total_divida=3500.0,
            possui_bens="Sim",
            contato_atualizado="Sim",
            historico_parcelamentos=1,
            faixa_renda="5 a 10 SM",
            isencao_iptu_social=False,
        )
        self.assertFalse(res.bloqueio_cobranca_social)
        self.assertTrue(res.elegivel_acao_preditiva)
        self.assertEqual(res.faixa, FaixaRecuperabilidade.ALTA)

    def test_08_registros_protegidos_com_score_elevado(self):
        """8. Mesmo com score elevado (95+), protegidos são bloqueados em todas as camadas."""
        df_alto = pd.DataFrame([
            _registro_base("DIV-IDOSO-ALTO", isencao_iptu_social=False, idoso=True),
            _registro_base("DIV-APOS-ALTO", isencao_iptu_social=False, aposentado=True),
            _registro_base("DIV-PENS-ALTO", isencao_iptu_social=False, pensionista=True),
            _registro_base("DIV-PCD-ALTO", isencao_iptu_social=False, pcd_baixa_renda=True),
            _registro_base("DIV-ELEGIVEL", isencao_iptu_social=False),
        ])
        # Injeta score alto manualmente para testar resistência da camada de fila/exportação
        df_alto["score_recuperabilidade"] = [99.0, 97.5, 96.0, 95.0, 72.0]

        ranking = self.pipeline.priorizar_fila_cobranca(df_alto)
        ids_ranking = [r["id_divida"] for r in ranking]
        self.assertEqual(ids_ranking, ["DIV-ELEGIVEL"])

        # Também testa diretamente o motor de scoring com probabilidade 0.99
        res = self.engine.calcular_score_individual(
            probabilidade_recuperacao=0.99,
            tempo_inscricao_meses=3.0,
            valor_total_divida=3000.0,
            possui_bens="Sim",
            contato_atualizado="Sim",
            historico_parcelamentos=2,
            faixa_renda="Acima de 10 SM",
            isencao_iptu_social=False,
            pensionista=True,
        )
        self.assertTrue(res.bloqueio_cobranca_social)
        self.assertFalse(res.elegivel_acao_preditiva)
        self.assertLessEqual(res.score, 25.0)
        self.assertEqual(res.faixa, FaixaRecuperabilidade.BAIXA)

    def test_09_verificacao_ranking_final_e_preservacao_auditoria(self):
        """9. Ranking final exclui protegidos e indeterminados, preservando auditoria da base."""
        df_misto = pd.DataFrame([
            _registro_base("DEV-NAO-PROT-1", isencao_iptu_social=False, valor_total_divida=4000.0),
            _registro_base("DEV-IDOSO", isencao_iptu_social=False, idoso=True, valor_total_divida=3500.0),
            _registro_base("DEV-APOSENTADO", isencao_iptu_social=False, aposentado=True, valor_total_divida=3000.0),
            _registro_base("DEV-PENSIONISTA", isencao_iptu_social=False, pensionista=True, valor_total_divida=2800.0),
            _registro_base("DEV-PCD-BR", isencao_iptu_social=False, pcd_baixa_renda=True, valor_total_divida=2600.0),
            _registro_base("DEV-MULTIPLO", isencao_iptu_social=True, idoso=True, aposentado=True),
            _registro_base("DEV-INDETERMINADO", isencao_iptu_social=None),
            _registro_base("DEV-NAO-PROT-2", isencao_iptu_social=False, tempo_inscricao_meses=54.0, possui_bens="Não"),
        ])

        df_res, meta = self.pipeline.executar_inferencia(df_misto, "random_forest_debt_model.joblib")

        # Auditoria preservada: todos os 8 registros permanecem no DataFrame completo
        self.assertEqual(len(df_res), 8)
        self.assertEqual(meta["total_registros_processados"], 8)
        self.assertEqual(meta["total_casos_protegidos_iptu_social"], 5)
        self.assertEqual(meta["total_casos_pendentes_verificacao"], 1)
        self.assertEqual(meta["total_casos_elegiveis_cobranca"], 2)

        # Ranking preditivo final contém exclusivamente os 2 contribuintes verificados não protegidos
        ranking = self.pipeline.priorizar_fila_cobranca(df_res)
        ids_ranking = {r["id_divida"] for r in ranking}
        self.assertEqual(ids_ranking, {"DEV-NAO-PROT-1", "DEV-NAO-PROT-2"})

        df_elegiveis, df_bloqueados = self.pipeline.filtrar_elegiveis_cobranca(df_res)
        self.assertEqual(set(df_elegiveis["id_devedor"]), {"DEV-NAO-PROT-1", "DEV-NAO-PROT-2"})
        self.assertEqual(len(df_bloqueados), 6)

    def test_10_caminhos_exportacao_e_encaminhamento(self):
        """10. Exportação CSV e Heap rejeitam qualquer registro protegido ou indeterminado."""
        # A. Valida proteção direta na estrutura FilaCobrancaHeap (inclusive string/NaN)
        heap = FilaCobrancaHeap()
        heap.inserir_divida(99.0, "PROT-BOOL", "IMP-1", 1000.0, True)
        heap.inserir_divida(98.0, "PROT-STR", "IMP-2", 1000.0, "Sim")
        heap.inserir_divida(97.0, "INDET-NONE", "IMP-3", 1000.0, None)
        heap.inserir_divida(96.0, "INDET-NAN", "IMP-4", 1000.0, float("nan"))
        heap.inserir_divida(95.0, "BLOQ-FLAG", "IMP-5", 1000.0, "Não", elegivel_acao_preditiva=False)
        heap.inserir_divida(80.0, "ELEGIVEL-STR", "IMP-6", 1500.0, "Não")

        extraido = heap.extrair_proxima_cobranca()
        self.assertIsNotNone(extraido)
        self.assertEqual(extraido[1], "ELEGIVEL-STR")
        self.assertIsNone(heap.extrair_proxima_cobranca())

        # B. Valida exportação CSV (memória e disco)
        df_lote = pd.DataFrame([
            _registro_base("EXP-PROT-1", idoso=True, isencao_iptu_social=False),
            _registro_base("EXP-PROT-2", pcd_baixa_renda=True, isencao_iptu_social=False),
            _registro_base("EXP-INDET", isencao_iptu_social="pendente"),
            _registro_base("EXP-OK", isencao_iptu_social=False),
        ])
        df_res, _ = self.pipeline.executar_inferencia(df_lote)

        csv_texto = self.pipeline.exportar_ranking_cobranca_csv(df_res)
        linhas = list(csv.DictReader(io.StringIO(csv_texto)))
        self.assertEqual(len(linhas), 1)
        self.assertEqual(linhas[0]["id_devedor"], "EXP-OK")

        with tempfile.TemporaryDirectory() as tmpdir:
            arq_csv = os.path.join(tmpdir, "cobranca_segura.csv")
            self.pipeline.exportar_ranking_cobranca_csv(df_res, destino=arq_csv)
            df_lido = pd.read_csv(arq_csv)
            self.assertEqual(list(df_lido["id_devedor"]), ["EXP-OK"])


if __name__ == "__main__":
    unittest.main()
