"""
========================================================================================
Módulo: Proteção Social de Beneficiários do IPTU Social (Sprint 5 - Governança e Ética)
Projeto Integrador Eixo II — BIINAR / Universidade Federal do Tocantins (UFT)
Órgão: Secretaria Municipal de Finanças de Palmas (SEFIN Palmas-TO)

OBJETIVO (Entregável E3 — Sprint 5):
Garantir a exclusão formal das ações preditivas de cobrança para os grupos protegidos:
  1. Idosos
  2. Aposentados
  3. Pensionistas
  4. Pessoas com deficiência de baixa renda (PCD baixa renda)

PRINCÍPIOS DE GOVERNANÇA E SEGURANÇA JURÍDICA:
  - Não inferir nem inventar critérios legais ausentes (ex.: idade mínima ou teto de renda)
    sem aprovação institucional formal da SEFIN Palmas / Código Tributário Municipal.
  - Falha segura (fail-closed): quando a elegibilidade não puder ser determinada com
    segurança (dados ausentes, incompletos ou indeterminados), NÃO encaminhar o registro
    automaticamente à ação preditiva de cobrança até verificação cadastral.
  - Preservação de auditoria: a exclusão aplica-se às ações preditivas de cobrança,
    rankings operacionais e exportações de listas de cobrança, sem apagar registros do
    banco histórico ou impedir auditoria estatística legítima.
========================================================================================
"""

from __future__ import annotations

import enum
import math
import re
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

import pandas as pd


class StatusProtecaoSocial(str, enum.Enum):
    """Estados formais de elegibilidade social para controle de cobrança preditiva."""
    PROTEGIDO_IPTU_SOCIAL = "PROTEGIDO_IPTU_SOCIAL"
    PENDENTE_VERIFICACAO = "PENDENTE_VERIFICACAO"
    NAO_PROTEGIDO = "NAO_PROTEGIDO"


CATEGORIAS_PROTEGIDAS_OFICIAIS: Tuple[str, ...] = (
    "idoso",
    "aposentado",
    "pensionista",
    "pcd_baixa_renda",
)

ROTULOS_CATEGORIAS_PROTEGIDAS: Dict[str, str] = {
    "idoso": "Idoso",
    "aposentado": "Aposentado",
    "pensionista": "Pensionista",
    "pcd_baixa_renda": "Pessoa com Deficiência de Baixa Renda",
}

_ALIASES_CATEGORIAS: Dict[str, str] = {
    "idoso": "idoso",
    "idosa": "idoso",
    "idosos": "idoso",
    "aposentado": "aposentado",
    "aposentada": "aposentado",
    "aposentados": "aposentado",
    "pensionista": "pensionista",
    "pensionistas": "pensionista",
    "pcd_baixa_renda": "pcd_baixa_renda",
    "pcd baixa renda": "pcd_baixa_renda",
    "pessoa_com_deficiencia_baixa_renda": "pcd_baixa_renda",
    "pessoa com deficiencia de baixa renda": "pcd_baixa_renda",
    "pessoa com deficiência de baixa renda": "pcd_baixa_renda",
    "deficiencia_baixa_renda": "pcd_baixa_renda",
}

_ALIASES_COLUNAS_CATEGORIA: Dict[str, Tuple[str, ...]] = {
    "idoso": ("idoso", "eh_idoso", "is_idoso", "grupo_idoso"),
    "aposentado": ("aposentado", "eh_aposentado", "is_aposentado", "grupo_aposentado"),
    "pensionista": ("pensionista", "eh_pensionista", "is_pensionista", "grupo_pensionista"),
    "pcd_baixa_renda": (
        "pcd_baixa_renda",
        "eh_pcd_baixa_renda",
        "is_pcd_baixa_renda",
        "pessoa_com_deficiencia_baixa_renda",
        "deficiencia_baixa_renda",
    ),
}

_VALORES_VERDADEIROS = {"sim", "s", "true", "1", "yes", "y", "ativo", "protegido", "elegivel", "elegível"}
_VALORES_FALSOS = {"nao", "não", "n", "false", "0", "no", "inativo", "nao_protegido", "não_protegido"}
_VALORES_INDETERMINADOS = {
    "indeterminado",
    "pendente",
    "incompleto",
    "desconhecido",
    "nao_informado",
    "não_informado",
    "nao informado",
    "não informado",
    "em_analise",
    "em análise",
    "a_verificar",
    "verificar",
    "?",
    "na",
    "n/a",
    "null",
    "none",
}


def _eh_nulo(valor: Any) -> bool:
    if valor is None:
        return True
    try:
        if pd.isna(valor):
            return True
    except Exception:
        pass
    if isinstance(valor, float) and math.isnan(valor):
        return True
    if isinstance(valor, str) and valor.strip() == "":
        return True
    return False


def _interpretar_booleano_triestado(valor: Any) -> Optional[bool]:
    """
    Converte valor heterogêneo para:
      - True: confirmação positiva explícita
      - False: confirmação negativa explícita
      - None: ausente, nulo ou indeterminado/incompleto
    """
    if _eh_nulo(valor):
        return None
    if isinstance(valor, (bool,)):
        return bool(valor)
    # Trata numpy.bool_
    if type(valor).__name__ in {"bool_", "boolean"}:
        return bool(valor)
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        if valor == 1:
            return True
        if valor == 0:
            return False
        return None

    texto = str(valor).strip().lower()
    if texto in _VALORES_VERDADEIROS:
        return True
    if texto in _VALORES_FALSOS:
        return False
    if texto in _VALORES_INDETERMINADOS:
        return None
    return None


def _valor_explicitamente_indeterminado(valor: Any) -> bool:
    """Retorna True se o campo contiver marcador explícito de indeterminação/incompletude."""
    if _eh_nulo(valor):
        return False
    return str(valor).strip().lower() in _VALORES_INDETERMINADOS


def _extrair_categorias_texto(valor: Any) -> Tuple[List[str], bool]:
    """
    Extrai categorias protegidas a partir de texto, lista ou conjunto.
    Retorna (categorias_reconhecidas, possui_marcador_indeterminado).
    """
    if _eh_nulo(valor):
        return [], False

    if isinstance(valor, (list, tuple, set)):
        itens = [str(v).strip() for v in valor if not _eh_nulo(v)]
    else:
        texto = str(valor).strip()
        if not texto:
            return [], False
        itens = [p.strip() for p in re.split(r"[,;|/]+", texto) if p.strip()]

    categorias: List[str] = []
    indeterminado = False
    for item in itens:
        chave = item.lower()
        if chave in _VALORES_INDETERMINADOS:
            indeterminado = True
            continue
        if chave in {"nenhum", "nenhuma", "nao_se_aplica", "não se aplica", "none"}:
            continue
        cat_norm = _ALIASES_CATEGORIAS.get(chave)
        if cat_norm and cat_norm not in categorias:
            categorias.append(cat_norm)
        elif chave in {"pcd", "pessoa_com_deficiencia", "pessoa com deficiencia", "pessoa com deficiência"}:
            # PCD sem confirmação de baixa renda exige verificação institucional
            indeterminado = True

    return categorias, indeterminado


@dataclass(frozen=True)
class AvaliacaoProtecaoSocial:
    """Resultado auditável da verificação de proteção do IPTU Social."""
    status: StatusProtecaoSocial
    protegido: bool
    elegibilidade_indeterminada: bool
    elegivel_acao_preditiva: bool
    categorias_identificadas: Tuple[str, ...] = field(default_factory=tuple)
    motivo: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status_protecao_social": self.status.value,
            "protegido_iptu_social": self.protegido,
            "elegibilidade_indeterminada": self.elegibilidade_indeterminada,
            "elegivel_acao_preditiva": self.elegivel_acao_preditiva,
            "categorias_protegidas": ", ".join(self.categorias_identificadas),
            "motivo_protecao_social": self.motivo,
        }


def avaliar_protecao_social(
    registro: Optional[Mapping[str, Any]] = None,
    *,
    isencao_iptu_social: Any = None,
    idoso: Any = None,
    aposentado: Any = None,
    pensionista: Any = None,
    pcd_baixa_renda: Any = None,
    categorias_protegidas: Any = None,
    status_elegibilidade_social: Any = None,
) -> AvaliacaoProtecaoSocial:
    """
    Avalia a proteção formal do IPTU Social para um contribuinte/débito.

    Regras:
      1. Se houver qualquer categoria protegida confirmada (idoso, aposentado,
         pensionista, pcd_baixa_renda) ou `isencao_iptu_social` confirmada como True:
         -> PROTEGIDO_IPTU_SOCIAL (bloqueio de cobrança preditiva).
      2. Se `status_elegibilidade_social` ou qualquer indicador indicar estado
         indeterminado/incompleto, ou se não houver confirmação explícita negativa
         (`isencao_iptu_social=False` ou `status_elegibilidade_social=NAO_PROTEGIDO`):
         -> PENDENTE_VERIFICACAO (bloqueado por segurança até verificação institucional).
      3. Somente quando houver confirmação negativa válida e nenhuma pendência/categoria:
         -> NAO_PROTEGIDO (elegível à fila preditiva de cobrança).
    """
    dados: Dict[str, Any] = dict(registro) if registro is not None else {}

    # Sobreposições explícitas via argumentos nomeados
    if isencao_iptu_social is not None or "isencao_iptu_social" not in dados:
        if isencao_iptu_social is not None:
            dados["isencao_iptu_social"] = isencao_iptu_social
    if idoso is not None:
        dados["idoso"] = idoso
    if aposentado is not None:
        dados["aposentado"] = aposentado
    if pensionista is not None:
        dados["pensionista"] = pensionista
    if pcd_baixa_renda is not None:
        dados["pcd_baixa_renda"] = pcd_baixa_renda
    if categorias_protegidas is not None:
        dados["categorias_protegidas"] = categorias_protegidas
    if status_elegibilidade_social is not None:
        dados["status_elegibilidade_social"] = status_elegibilidade_social

    categorias_encontradas: List[str] = []
    possui_indeterminacao = False

    # 1. Verifica flags individuais das 4 categorias oficiais
    for cat, aliases in _ALIASES_COLUNAS_CATEGORIA.items():
        for col in aliases:
            if col in dados:
                val = dados[col]
                if _valor_explicitamente_indeterminado(val):
                    possui_indeterminacao = True
                parsed = _interpretar_booleano_triestado(val)
                if parsed is True and cat not in categorias_encontradas:
                    categorias_encontradas.append(cat)

    # Caso especial: flag 'pcd' genérica sem confirmação de 'baixa_renda' ou 'pcd_baixa_renda'
    for col_pcd in ("pcd", "is_pcd", "eh_pcd", "pessoa_com_deficiencia"):
        if col_pcd in dados:
            pcd_val = _interpretar_booleano_triestado(dados[col_pcd])
            if pcd_val is True and "pcd_baixa_renda" not in categorias_encontradas:
                baixa_renda_val = None
                for col_br in ("baixa_renda", "eh_baixa_renda", "baixa_renda_confirmada", "cadunico_baixa_renda"):
                    if col_br in dados:
                        baixa_renda_val = _interpretar_booleano_triestado(dados[col_br])
                        break
                if baixa_renda_val is True:
                    categorias_encontradas.append("pcd_baixa_renda")
                elif baixa_renda_val is None:
                    # Não inventar critério de baixa renda a partir de faixa salarial sem regra institucional
                    possui_indeterminacao = True

    # 2. Verifica coluna consolidada de categorias
    for col_lista in ("categoria_iptu_social", "categorias_protegidas", "grupos_protegidos", "grupo_iptu_social"):
        if col_lista in dados:
            cats, indet = _extrair_categorias_texto(dados[col_lista])
            for c in cats:
                if c not in categorias_encontradas:
                    categorias_encontradas.append(c)
            if indet:
                possui_indeterminacao = True

    # 3. Verifica flag booleana/textual direta de isenção IPTU Social
    isencao_val: Optional[bool] = None
    for col_isencao in ("isencao_iptu_social", "isencao_social", "possui_iptu_social"):
        if col_isencao in dados:
            raw_isencao = dados[col_isencao]
            if _valor_explicitamente_indeterminado(raw_isencao):
                possui_indeterminacao = True
            parsed = _interpretar_booleano_triestado(raw_isencao)
            if parsed is True:
                isencao_val = True
                break
            elif parsed is False and isencao_val is None:
                isencao_val = False

    # 4. Verifica coluna explícita de status de elegibilidade
    status_declarado_val: Optional[str] = None
    for col_status in ("status_elegibilidade_social", "elegibilidade_iptu_social", "status_verificacao_social"):
        if col_status in dados and not _eh_nulo(dados[col_status]):
            st_txt = str(dados[col_status]).strip().upper()
            if st_txt in {"PROTEGIDO", "PROTEGIDO_IPTU_SOCIAL", "ISENTO", "VERIFICADO_PROTEGIDO"}:
                status_declarado_val = "PROTEGIDO"
            elif st_txt in {"NAO_PROTEGIDO", "NÃO_PROTEGIDO", "VERIFICADO_NAO_PROTEGIDO", "ELEGIVEL_COBRANCA"}:
                status_declarado_val = "NAO_PROTEGIDO"
            else:
                possui_indeterminacao = True

    # --- DECISÃO FAIL-CLOSED ---
    if categorias_encontradas or isencao_val is True or status_declarado_val == "PROTEGIDO":
        nomes_legiveis = [ROTULOS_CATEGORIAS_PROTEGIDAS.get(c, c) for c in categorias_encontradas]
        desc_cats = ", ".join(nomes_legiveis) if nomes_legiveis else "Beneficiário declarado do IPTU Social"
        return AvaliacaoProtecaoSocial(
            status=StatusProtecaoSocial.PROTEGIDO_IPTU_SOCIAL,
            protegido=True,
            elegibilidade_indeterminada=False,
            elegivel_acao_preditiva=False,
            categorias_identificadas=tuple(categorias_encontradas),
            motivo=f"Excluído das ações preditivas de cobrança (IPTU Social: {desc_cats}).",
        )

    if possui_indeterminacao or (isencao_val is None and status_declarado_val != "NAO_PROTEGIDO"):
        return AvaliacaoProtecaoSocial(
            status=StatusProtecaoSocial.PENDENTE_VERIFICACAO,
            protegido=False,
            elegibilidade_indeterminada=True,
            elegivel_acao_preditiva=False,
            categorias_identificadas=tuple(),
            motivo=(
                "Elegibilidade ao IPTU Social não determinada com segurança "
                "(dados ausentes, incompletos ou pendentes de validação institucional). "
                "Encaminhamento automático bloqueado até verificação."
            ),
        )

    return AvaliacaoProtecaoSocial(
        status=StatusProtecaoSocial.NAO_PROTEGIDO,
        protegido=False,
        elegibilidade_indeterminada=False,
        elegivel_acao_preditiva=True,
        categorias_identificadas=tuple(),
        motivo="Elegibilidade verificada: contribuinte não enquadrado nos grupos protegidos do IPTU Social.",
    )


def avaliar_protecao_social_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica `avaliar_protecao_social` linha a linha sem remover registros da base
    (preservando auditoria e estatísticas), adicionando colunas padronizadas de governança.
    """
    df_out = df.copy()
    avaliacoes: List[AvaliacaoProtecaoSocial] = [
        avaliar_protecao_social(row.to_dict()) for _, row in df_out.iterrows()
    ]
    df_out["status_protecao_social"] = [a.status.value for a in avaliacoes]
    df_out["protegido_iptu_social"] = [a.protegido for a in avaliacoes]
    df_out["elegibilidade_indeterminada"] = [a.elegibilidade_indeterminada for a in avaliacoes]
    df_out["elegivel_acao_preditiva"] = [a.elegivel_acao_preditiva for a in avaliacoes]
    df_out["categorias_protegidas"] = [", ".join(a.categorias_identificadas) for a in avaliacoes]
    df_out["motivo_protecao_social"] = [a.motivo for a in avaliacoes]
    df_out["bloqueio_cobranca_social"] = [not a.elegivel_acao_preditiva for a in avaliacoes]
    return df_out
