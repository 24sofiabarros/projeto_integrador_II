"""
Módulo de Scoring de Recuperabilidade - SEFIN Palmas / UFT BIINAR (Sprint 4)
Responsável: Hyag Herrcolis Silva Queiroz
"""

from src.scoring.recuperabilidade import (
    ScoringRecuperabilidade,
    ResultadoScoring,
    FaixaRecuperabilidade,
    calcular_score_lote,
)
from src.scoring.protecao_social import (
    AvaliacaoProtecaoSocial,
    StatusProtecaoSocial,
    CATEGORIAS_PROTEGIDAS_OFICIAIS,
    ROTULOS_CATEGORIAS_PROTEGIDAS,
    avaliar_protecao_social,
    avaliar_protecao_social_dataframe,
)

__all__ = [
    "ScoringRecuperabilidade",
    "ResultadoScoring",
    "FaixaRecuperabilidade",
    "calcular_score_lote",
    "AvaliacaoProtecaoSocial",
    "StatusProtecaoSocial",
    "CATEGORIAS_PROTEGIDAS_OFICIAIS",
    "ROTULOS_CATEGORIAS_PROTEGIDAS",
    "avaliar_protecao_social",
    "avaliar_protecao_social_dataframe",
]
