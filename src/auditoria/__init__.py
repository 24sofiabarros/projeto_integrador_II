"""
Módulo de Auditoria Algorítmica, Fairness e Explicabilidade (Sprint 5 - Governança e Ética)
SITRIB — SEFIN Palmas-TO / UFT BIINAR
"""

from src.auditoria.fairness_explicabilidade import (
    auditar_fairness_subgrupos,
    calcular_importancia_global_rf,
    explicar_predicao_local_rf,
    executar_auditoria_completa,
)

__all__ = [
    "auditar_fairness_subgrupos",
    "calcular_importancia_global_rf",
    "explicar_predicao_local_rf",
    "executar_auditoria_completa",
]
