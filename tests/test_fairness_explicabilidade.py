"""
========================================================================================
Testes Automatizados — Auditoria de Fairness e Explicabilidade (Sprint 5 - E2)
SITRIB — SEFIN Palmas-TO / UFT BIINAR
========================================================================================
"""

import unittest

import joblib
import numpy as np
import pandas as pd

from src.auditoria.fairness_explicabilidade import (
    TODAS_FEATURES,
    auditar_fairness_subgrupos,
    calcular_importancia_global_rf,
    executar_auditoria_completa,
    explicar_predicao_local_rf,
)


class TestFairnessEExplicabilidade(unittest.TestCase):
    """Valida métricas de equidade, tratamento de grupos não avaliáveis e explicabilidade."""

    @classmethod
    def setUpClass(cls):
        cls.modelo = joblib.load("models/random_forest_debt_model.joblib")
        cls.df = pd.read_csv("data/divida_ativa_palmas.csv")
        cls.df["target_recuperavel"] = (cls.df["score_recuperabilidade"] >= 50.0).astype(int)
        cls.df_teste = cls.df[cls.df["ano_inscricao"] >= 2024].copy()

    def test_grupo_sem_positivos_nao_vira_zero(self):
        """Grupos sem positivos reais devem marcar Igualdade de Oportunidade como None (não avaliável)."""
        df_sim = pd.DataFrame({
            "faixa_renda": ["G1", "G1", "G2", "G2"],
        })
        y_true = pd.Series([1, 0, 0, 0])  # G2 não tem nenhum positivo real!
        y_pred = np.array([1, 0, 0, 1])
        y_prob = np.array([0.9, 0.2, 0.3, 0.6])

        res = auditar_fairness_subgrupos(df_sim, y_true, y_pred, y_prob, "faixa_renda")
        g1 = next(g for g in res["grupos"] if g["grupo"] == "G1")
        g2 = next(g for g in res["grupos"] if g["grupo"] == "G2")

        self.assertEqual(g1["igualdade_oportunidade_tpr"], 1.0)
        self.assertIsNone(g2["igualdade_oportunidade_tpr"])
        self.assertIsNone(g2["roc_auc"])
        self.assertFalse(res["disparidade_igualdade_oportunidade"]["avaliavel"])

    def test_fairness_subgrupos_teste_temporal_real(self):
        """Auditoria nos dados reais sintéticos de teste (2024) retorna grupos esperados."""
        y_pred = self.modelo.predict(self.df_teste[TODAS_FEATURES])
        y_prob = self.modelo.predict_proba(self.df_teste[TODAS_FEATURES])[:, 1]

        res_renda = auditar_fairness_subgrupos(
            self.df_teste, self.df_teste["target_recuperavel"], y_pred, y_prob, "faixa_renda"
        )
        self.assertEqual(res_renda["total_registros"], 359)
        self.assertEqual(len(res_renda["grupos"]), 4)
        self.assertTrue(res_renda["disparidade_paridade_demografica"]["avaliavel"])
        self.assertTrue(res_renda["disparidade_igualdade_oportunidade"]["avaliavel"])

        # 'Acima de 10 SM' possui 0 negativos no teste 2024 -> ROC-AUC deve ser None
        grp_10sm = next(g for g in res_renda["grupos"] if g["grupo"] == "Acima de 10 SM")
        self.assertEqual(grp_10sm["n_negativos_reais"], 0)
        self.assertIsNone(grp_10sm["roc_auc"])
        self.assertIsNone(grp_10sm["taxa_falsos_positivos_fpr"])

    def test_importancia_global_rf(self):
        """Importância global MDI deve somar ~1.0 e Permutation Importance deve listar 13 atributos."""
        X_teste = self.df_teste[TODAS_FEATURES]
        y_teste = self.df_teste["target_recuperavel"]
        imp = calcular_importancia_global_rf(self.modelo, X_teste, y_teste)

        soma_mdi = sum(item["importancia_mdi"] for item in imp["ranking_mdi_por_atributo"])
        self.assertAlmostEqual(soma_mdi, 1.0, places=2)
        self.assertEqual(len(imp["permutation_importance_teste"]), len(TODAS_FEATURES))

    def test_explicacao_local_aditiva_exata(self):
        """Decomposição nos caminhos das árvores deve reconstruir exatamente P(recuperável)."""
        amostra = self.df_teste.iloc[0]
        exp = explicar_predicao_local_rf(self.modelo, amostra)

        self.assertLess(exp["erro_reconstrucao_aditiva"], 1e-5)
        self.assertEqual(len(exp["contribuicoes_por_atributo"]), len(TODAS_FEATURES))
        self.assertIn("SEFIN Palmas", exp["texto_explicacao_leigo"])

    def test_execucao_auditoria_completa_em_memoria(self):
        """Pipeline completo de auditoria gera todas as seções esperadas."""
        rel = executar_auditoria_completa()
        self.assertIn("fairness_teste_2024", rel)
        self.assertIn("explicabilidade_global", rel)
        self.assertEqual(len(rel["exemplos_explicabilidade_local"]), 2)


if __name__ == "__main__":
    unittest.main()
