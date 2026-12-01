"""
========================================================================================
Módulo: Auditoria de Justiça Algorítmica (Fairness) e Explicabilidade (Sprint 5 - E2)
Projeto Integrador Eixo II — BIINAR / Universidade Federal do Tocantins (UFT)
Órgão: Secretaria Municipal de Finanças de Palmas (SEFIN Palmas-TO)

RESPONSABILIDADES:
  1. Avaliação de Fairness por Subgrupo (Faixa de Renda, Região Administrativa, Setor Urbano):
     - Paridade Demográfica: P(Y_pred = 1 | G = g)
     - Igualdade de Oportunidade (TPR): P(Y_pred = 1 | Y = 1, G = g)
     - Métricas complementares (FPR, Acurácia, Precisão, F1, ROC-AUC) com marcação
       explícita de métricas/grupos não avaliáveis (sem converter falta de dados em zero).
  2. Explicabilidade Global e Local (Art. 20 da LGPD):
     - Importância Global (Gini / MDI e Permutation Importance) agregada por atributo.
     - Decomposição Local Exata nos Caminhos das Árvores (Tree Path / Saabas) para o
       modelo campeão Random Forest, garantindo rastreabilidade até a probabilidade
       predita e geração de resumo em linguagem acessível ao cidadão.
========================================================================================
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import accuracy_score, f1_score, precision_score, roc_auc_score

RAIZ_PROJETO = Path(__file__).resolve().parents[2]

FEATURES_NUMERICAS = [
    "tempo_inscricao_meses",
    "valor_principal",
    "juros_multas",
    "valor_total_divida",
    "quantidade_debitos",
    "historico_parcelamentos",
]

FEATURES_CATEGORICAS = [
    "tributo",
    "tipo_pessoa",
    "execucao_ajuizada",
    "possui_bens",
    "contato_atualizado",
    "faixa_renda",
    "regiao",
]

TODAS_FEATURES = FEATURES_NUMERICAS + FEATURES_CATEGORICAS


def preparar_alvo_binario(df: pd.DataFrame, limiar_score: float = 50.0) -> pd.Series:
    """
    Reproduz exatamente a definição da variável alvo de `models/train_models.py`:
      target_recuperavel = 1 se score_recuperabilidade >= 50.0, senão 0.
    """
    if "target_recuperavel" in df.columns:
        return df["target_recuperavel"].astype(int)
    if "score_recuperabilidade" not in df.columns:
        raise ValueError("DataFrame deve conter 'target_recuperavel' ou 'score_recuperabilidade'.")
    return (pd.to_numeric(df["score_recuperabilidade"], errors="coerce") >= limiar_score).astype(int)


def auditar_fairness_subgrupos(
    df: pd.DataFrame,
    y_true: pd.Series,
    y_pred: np.ndarray,
    y_prob: Optional[np.ndarray],
    coluna_grupo: str,
    min_amostra_aviso: int = 30,
    min_positivos_aviso: int = 10,
) -> Dict[str, Any]:
    """
    Calcula Paridade Demográfica, Igualdade de Oportunidade (TPR) e métricas
    complementares por subgrupo, preservando rastreabilidade e sinalizando
    subgrupos não avaliáveis ou com amostra reduzida.
    """
    if coluna_grupo not in df.columns:
        raise ValueError(f"Coluna de agrupamento '{coluna_grupo}' não encontrada no DataFrame.")

    trabalho = pd.DataFrame({
        "grupo": df[coluna_grupo].fillna("Não Informado").astype(str).values,
        "y_true": np.asarray(y_true, dtype=int),
        "y_pred": np.asarray(y_pred, dtype=int),
    })
    if y_prob is not None:
        trabalho["y_prob"] = np.asarray(y_prob, dtype=float)

    resultados_grupos: List[Dict[str, Any]] = []

    for grupo, g in trabalho.groupby("grupo", sort=True):
        n = int(len(g))
        n_pos = int((g["y_true"] == 1).sum())
        n_neg = int((g["y_true"] == 0).sum())
        n_pred_pos = int((g["y_pred"] == 1).sum())
        tp = int(((g["y_true"] == 1) & (g["y_pred"] == 1)).sum())
        fp = int(((g["y_true"] == 0) & (g["y_pred"] == 1)).sum())

        dp = round(n_pred_pos / n, 4) if n > 0 else None
        tpr = round(tp / n_pos, 4) if n_pos > 0 else None
        fpr = round(fp / n_neg, 4) if n_neg > 0 else None
        acc = round(float(accuracy_score(g["y_true"], g["y_pred"])), 4) if n > 0 else None
        prec = round(float(precision_score(g["y_true"], g["y_pred"], zero_division=0)), 4) if n_pred_pos > 0 else None
        f1 = round(float(f1_score(g["y_true"], g["y_pred"], zero_division=0)), 4) if (n_pos > 0 and n_pred_pos > 0) else None

        if y_prob is not None and n_pos > 0 and n_neg > 0:
            auc = round(float(roc_auc_score(g["y_true"], g["y_prob"])), 4)
        else:
            auc = None

        avisos: List[str] = []
        if n < min_amostra_aviso:
            avisos.append(f"amostra reduzida (n={n} < {min_amostra_aviso})")
        if n_pos == 0:
            avisos.append("sem casos positivos reais (TPR não avaliável)")
        elif n_pos < min_positivos_aviso:
            avisos.append(f"poucos positivos reais (n_pos={n_pos} < {min_positivos_aviso})")
        if n_neg == 0:
            avisos.append("sem casos negativos reais (FPR e ROC-AUC não avaliáveis)")
        elif n_neg < 5:
            avisos.append(f"poucos negativos reais (n_neg={n_neg} < 5)")

        resultados_grupos.append({
            "grupo": str(grupo),
            "n_registros": n,
            "n_positivos_reais": n_pos,
            "n_negativos_reais": n_neg,
            "n_preditos_positivos": n_pred_pos,
            "paridade_demografica": dp,
            "igualdade_oportunidade_tpr": tpr,
            "taxa_falsos_positivos_fpr": fpr,
            "acuracia": acc,
            "precisao": prec,
            "f1_score": f1,
            "roc_auc": auc,
            "status_avaliação": "AVALIAVEL_COM_RESSALVA" if avisos else "AVALIAVEL",
            "observacoes_amostra": avisos,
        })

    # Síntese de disparidades apenas entre grupos efetivamente avaliáveis na métrica
    def _resumo_disparidade(chave: str) -> Dict[str, Any]:
        validos = [r for r in resultados_grupos if r[chave] is not None]
        if len(validos) < 2:
            return {
                "avaliavel": False,
                "motivo": "Menos de 2 grupos com dados suficientes para comparação.",
            }
        maior = max(validos, key=lambda r: r[chave])
        menor = min(validos, key=lambda r: r[chave])
        dif = round(float(maior[chave] - menor[chave]), 4)
        razao = round(float(menor[chave] / maior[chave]), 4) if maior[chave] > 0 else None
        return {
            "avaliavel": True,
            "grupo_maior": maior["grupo"],
            "valor_maior": maior[chave],
            "grupo_menor": menor["grupo"],
            "valor_menor": menor[chave],
            "diferenca_absoluta": dif,
            "razao_min_max": razao,
        }

    return {
        "atributo_sensivel": coluna_grupo,
        "total_registros": int(len(trabalho)),
        "grupos": resultados_grupos,
        "disparidade_paridade_demografica": _resumo_disparidade("paridade_demografica"),
        "disparidade_igualdade_oportunidade": _resumo_disparidade("igualdade_oportunidade_tpr"),
    }


def _mapear_feature_codificada_para_original(nome_codificado: str) -> str:
    """Converte nomes do ColumnTransformer ('num__x', 'cat__col_val') ao atributo original."""
    if nome_codificado.startswith("num__"):
        return nome_codificado[len("num__"):]
    if nome_codificado.startswith("cat__"):
        resto = nome_codificado[len("cat__"):]
        for col in sorted(FEATURES_CATEGORICAS, key=len, reverse=True):
            if resto.startswith(col + "_"):
                return col
        return resto
    return nome_codificado


def calcular_importancia_global_rf(
    modelo_pipeline: Any,
    X_eval: Optional[pd.DataFrame] = None,
    y_eval: Optional[pd.Series] = None,
    random_state: int = 42,
) -> Dict[str, Any]:
    """
    Extrai importância global por impureza (Gini/MDI) do Random Forest e,
    quando X_eval/y_eval são fornecidos, Permutation Importance no conjunto de avaliação.
    """
    prep = modelo_pipeline.named_steps["preprocessor"]
    clf = modelo_pipeline.named_steps["classifier"]
    nomes_codificados = list(prep.get_feature_names_out())

    importancias_mdi = getattr(clf, "feature_importances_", None)
    if importancias_mdi is None:
        raise ValueError("O classificador informado não expõe 'feature_importances_'.")

    agregado_mdi: Dict[str, float] = {}
    detalhado_mdi: List[Dict[str, Any]] = []
    for nome_cod, val in zip(nomes_codificados, importancias_mdi):
        orig = _mapear_feature_codificada_para_original(nome_cod)
        agregado_mdi[orig] = agregado_mdi.get(orig, 0.0) + float(val)
        detalhado_mdi.append({
            "feature_codificada": nome_cod,
            "atributo_original": orig,
            "importancia_mdi": round(float(val), 6),
        })

    ranking_mdi_original = [
        {"atributo": k, "importancia_mdi": round(v, 4)}
        for k, v in sorted(agregado_mdi.items(), key=lambda x: -x[1])
    ]
    detalhado_mdi.sort(key=lambda x: -x["importancia_mdi"])

    perm_list: Optional[List[Dict[str, Any]]] = None
    if X_eval is not None and y_eval is not None and len(X_eval) > 0:
        perm = permutation_importance(
            modelo_pipeline,
            X_eval[TODAS_FEATURES],
            y_eval,
            n_repeats=10,
            random_state=random_state,
            scoring="roc_auc" if len(np.unique(y_eval)) > 1 else "accuracy",
            n_jobs=1,
        )
        perm_list = []
        for idx, col in enumerate(TODAS_FEATURES):
            perm_list.append({
                "atributo": col,
                "importancia_media_permutacao": round(float(perm.importances_mean[idx]), 4),
                "desvio_padrao": round(float(perm.importances_std[idx]), 4),
            })
        perm_list.sort(key=lambda x: -x["importancia_media_permutacao"])

    return {
        "ranking_mdi_por_atributo": ranking_mdi_original,
        "top_15_features_codificadas_mdi": detalhado_mdi[:15],
        "permutation_importance_teste": perm_list,
    }


def explicar_predicao_local_rf(
    modelo_pipeline: Any,
    registro: pd.Series | Dict[str, Any],
) -> Dict[str, Any]:
    """
    Calcula explicação local exata (método de decomposição em caminhos de árvore / Saabas)
    para uma instância individual no RandomForestClassifier.

    Propriedade matemática verificável:
      prob_base_treino + sum(contribuicoes_por_atributo) == probabilidade_classe_1
    """
    df_um = pd.DataFrame([dict(registro)])[TODAS_FEATURES]
    prep = modelo_pipeline.named_steps["preprocessor"]
    clf = modelo_pipeline.named_steps["classifier"]

    X_enc = prep.transform(df_um)
    if hasattr(X_enc, "toarray"):
        X_enc = X_enc.toarray()
    nomes_codificados = list(prep.get_feature_names_out())

    classes = list(getattr(clf, "classes_", [0, 1]))
    idx_pos = classes.index(1) if 1 in classes else -1
    prob_predita = float(clf.predict_proba(X_enc)[0, idx_pos])

    n_trees = len(clf.estimators_)
    n_features_enc = X_enc.shape[1]
    contrib_enc = np.zeros(n_features_enc, dtype=float)
    bias_acumulado = 0.0

    for estimator in clf.estimators_:
        tree = estimator.tree_
        node_indicator = estimator.decision_path(X_enc)
        caminho = node_indicator.indices[node_indicator.indptr[0]:node_indicator.indptr[1]]

        # Valor da classe positiva em cada nó (normalizado)
        def _prob_no(node_id: int) -> float:
            vals = tree.value[node_id][0]
            total = float(np.sum(vals))
            return float(vals[idx_pos] / total) if total > 0 else 0.0

        bias_acumulado += _prob_no(0)
        for pos_idx in range(len(caminho) - 1):
            pai = int(caminho[pos_idx])
            filho = int(caminho[pos_idx + 1])
            feat_idx = int(tree.feature[pai])
            if feat_idx >= 0:
                delta = _prob_no(filho) - _prob_no(pai)
                contrib_enc[feat_idx] += delta

    bias_medio = bias_acumulado / n_trees
    contrib_enc /= n_trees

    # Agrega contribuições de variáveis One-Hot para os 13 atributos de negócio originais
    contrib_original: Dict[str, float] = {col: 0.0 for col in TODAS_FEATURES}
    for nome_cod, val_c in zip(nomes_codificados, contrib_enc):
        orig = _mapear_feature_codificada_para_original(nome_cod)
        contrib_original[orig] = contrib_original.get(orig, 0.0) + float(val_c)

    soma_contribs = sum(contrib_original.values())
    erro_reconstrucao = abs((bias_medio + soma_contribs) - prob_predita)

    itens_ordenados = sorted(
        [
            {
                "atributo": k,
                "valor_observado": (
                    float(df_um.iloc[0][k])
                    if k in FEATURES_NUMERICAS
                    else str(df_um.iloc[0][k])
                ),
                "contribuicao_probabilidade": round(v, 4),
                "contribuicao_percentual_pp": round(v * 100.0, 2),
                "direcao": "favoravel" if v > 0.0005 else ("desfavoravel" if v < -0.0005 else "neutra"),
            }
            for k, v in contrib_original.items()
        ],
        key=lambda x: -abs(x["contribuicao_probabilidade"]),
    )

    principais_pos = [x for x in itens_ordenados if x["contribuicao_probabilidade"] > 0][:3]
    principais_neg = [x for x in itens_ordenados if x["contribuicao_probabilidade"] < 0][:3]

    partes_texto = [
        f"A probabilidade estimada de recuperação em até 12 meses é de {prob_predita * 100:.1f}% "
        f"(partindo de uma taxa base média de {bias_medio * 100:.1f}% na amostra de treinamento)."
    ]
    if principais_pos:
        desc_pos = "; ".join(
            f"{p['atributo']}={p['valor_observado']} (+{p['contribuicao_percentual_pp']:.1f} p.p.)"
            for p in principais_pos
        )
        partes_texto.append(f"Fatores que aumentaram a estimativa: {desc_pos}.")
    if principais_neg:
        desc_neg = "; ".join(
            f"{n['atributo']}={n['valor_observado']} ({n['contribuicao_percentual_pp']:.1f} p.p.)"
            for n in principais_neg
        )
        partes_texto.append(f"Fatores que reduziram a estimativa: {desc_neg}.")
    partes_texto.append(
        "Nota: Esta explicação apoia a análise humana e pode ser contestada mediante revisão cadastral na SEFIN Palmas."
    )

    return {
        "probabilidade_recuperacao_predita": round(prob_predita, 4),
        "classe_predita": int(prob_predita >= 0.5),
        "probabilidade_base_treino": round(bias_medio, 4),
        "erro_reconstrucao_aditiva": round(erro_reconstrucao, 8),
        "contribuicoes_por_atributo": itens_ordenados,
        "texto_explicacao_leigo": " ".join(partes_texto),
    }


def executar_auditoria_completa(
    caminho_dados: Optional[Path] = None,
    caminho_modelo: Optional[Path] = None,
    caminho_saida_json: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Executa a auditoria completa de Sprint 5 sobre o conjunto de teste temporal (2024)
    e análise de sensibilidade (2023-2024), salvando o JSON de evidências quando solicitado.
    """
    dados_path = caminho_dados or (RAIZ_PROJETO / "data" / "divida_ativa_palmas.csv")
    modelo_path = caminho_modelo or (RAIZ_PROJETO / "models" / "random_forest_debt_model.joblib")

    df = pd.read_csv(dados_path)
    df["target_recuperavel"] = preparar_alvo_binario(df)

    modelo = joblib.load(modelo_path)

    df_teste = df[df["ano_inscricao"] >= 2024].copy()
    X_teste = df_teste[TODAS_FEATURES]
    y_teste = df_teste["target_recuperavel"]
    y_pred_teste = modelo.predict(X_teste)
    y_prob_teste = modelo.predict_proba(X_teste)[:, 1]

    df_sens = df[df["ano_inscricao"] >= 2023].copy()
    X_sens = df_sens[TODAS_FEATURES]
    y_sens = df_sens["target_recuperavel"]
    y_pred_sens = modelo.predict(X_sens)
    y_prob_sens = modelo.predict_proba(X_sens)[:, 1]

    fairness_teste_2024 = {
        "faixa_renda": auditar_fairness_subgrupos(df_teste, y_teste, y_pred_teste, y_prob_teste, "faixa_renda"),
        "regiao": auditar_fairness_subgrupos(df_teste, y_teste, y_pred_teste, y_prob_teste, "regiao"),
        "bairro_setor": auditar_fairness_subgrupos(df_teste, y_teste, y_pred_teste, y_prob_teste, "bairro_setor"),
        "tipo_pessoa": auditar_fairness_subgrupos(df_teste, y_teste, y_pred_teste, y_prob_teste, "tipo_pessoa"),
    }

    fairness_sensibilidade_2023_2024 = {
        "faixa_renda": auditar_fairness_subgrupos(df_sens, y_sens, y_pred_sens, y_prob_sens, "faixa_renda"),
        "regiao": auditar_fairness_subgrupos(df_sens, y_sens, y_pred_sens, y_prob_sens, "regiao"),
    }

    explicabilidade_global = calcular_importancia_global_rf(modelo, X_teste, y_teste)

    # Seleciona dois exemplos reais anonimizados do teste 2024 (1 positivo de maior prob e 1 negativo/limítrofe)
    df_teste_aug = df_teste.copy()
    df_teste_aug["y_prob"] = y_prob_teste
    df_teste_aug["y_pred"] = y_pred_teste

    ex_alto = df_teste_aug.sort_values("y_prob", ascending=False).iloc[0]
    ex_baixo = df_teste_aug.sort_values("y_prob", ascending=True).iloc[0]

    exemplos_locais = []
    for rotulo, row in [("caso_alta_propensao", ex_alto), ("caso_baixa_propensao", ex_baixo)]:
        exp = explicar_predicao_local_rf(modelo, row)
        exemplos_locais.append({
            "rotulo": rotulo,
            "id_sintetico": str(row.get("id_devedor", "ANON")),
            "tributo": str(row["tributo"]),
            "regiao": str(row["regiao"]),
            "faixa_renda": str(row["faixa_renda"]),
            "target_real": int(row["target_recuperavel"]),
            "explicacao": exp,
        })

    relatorio = {
        "modelo_auditado": modelo_path.name,
        "dataset_auditado": str(dados_path.relative_to(RAIZ_PROJETO)).replace("\\", "/"),
        "natureza_dados": "sintetico_calibrado_palmas",
        "variavel_alvo": "target_recuperavel (1 se score_recuperabilidade >= 50.0, senao 0)",
        "particao_temporal": {
            "treino_ate_2022": int((df["ano_inscricao"] <= 2022).sum()),
            "validacao_2023": int((df["ano_inscricao"] == 2023).sum()),
            "teste_2024": int(len(df_teste)),
            "teste_2024_positivos": int(y_teste.sum()),
            "teste_2024_negativos": int((1 - y_teste).sum()),
            "teste_2024_taxa_positiva": round(float(y_teste.mean()), 4),
        },
        "fairness_teste_2024": fairness_teste_2024,
        "fairness_sensibilidade_2023_2024": fairness_sensibilidade_2023_2024,
        "explicabilidade_global": explicabilidade_global,
        "exemplos_explicabilidade_local": exemplos_locais,
    }

    if caminho_saida_json is not None:
        caminho_saida_json.parent.mkdir(parents=True, exist_ok=True)
        with open(caminho_saida_json, "w", encoding="utf-8") as f:
            json.dump(relatorio, f, indent=2, ensure_ascii=False)

    return relatorio


if __name__ == "__main__":
    saida = RAIZ_PROJETO / "docs" / "auditoria_fairness_resultados.json"
    res = executar_auditoria_completa(caminho_saida_json=saida)
    print(f"Auditoria concluída e salva em: {saida}")
    dp_renda = res["fairness_teste_2024"]["faixa_renda"]["disparidade_paridade_demografica"]
    eo_renda = res["fairness_teste_2024"]["faixa_renda"]["disparidade_igualdade_oportunidade"]
    print(f"Disparidade DP (faixa_renda, teste 2024): {dp_renda}")
    print(f"Disparidade EO/TPR (faixa_renda, teste 2024): {eo_renda}")
