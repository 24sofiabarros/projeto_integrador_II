"""
========================================================================================
SISTEMA DE INTELIGÊNCIA TRIBUTÁRIA - SEFIN PALMAS (TO)
PAINEL MVP INTERATIVO: PRIORIZAÇÃO DA COBRANÇA DA DÍVIDA ATIVA
Sprint 4 - Projeto Integrador Eixo II | BIINAR - Universidade Federal do Tocantins (UFT)
Coordenação: Prof. Dr. David Nadler Prata
Equipe Executora: Hyag, Ludmylla, Maiara, Sofia e Vitória
========================================================================================
"""

import os
import glob
import json
import io
import hashlib
import urllib.parse
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import joblib
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk

from src.pipeline.carregamento_inferencia import (
    get_pipeline_inferencia_singleton,
    GerenciadorModelos,
)
from src.scoring.recuperabilidade import (
    ScoringRecuperabilidade,
    FaixaRecuperabilidade,
)
from src.scoring.protecao_social import StatusProtecaoSocial
from src.auditoria.fairness_explicabilidade import explicar_predicao_local_rf

# ======================================================================================
# 1. CONFIGURAÇÃO INICIAL E ESTILIZAÇÃO (LAYOUT WIDE & CSS CORPORATIVO SEFIN)
# ======================================================================================

st.set_page_config(
    page_title="SEFIN Palmas | Inteligência Tributária",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilização CSS Personalizada com Identidade Visual da SEFIN Palmas
CUSTOM_CSS = """
<style>
    /* Estilo geral e tipografia */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Top Header Institucional */
    .sefin-header {
        background: linear-gradient(135deg, #0b2545 0%, #134074 50%, #0077b6 100%);
        color: #ffffff;
        padding: 24px 30px;
        border-radius: 12px;
        margin-bottom: 24px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
    }
    .sefin-header h1 {
        margin: 0;
        font-size: 1.85rem;
        font-weight: 700;
        letter-spacing: -0.5px;
        color: #ffffff !important;
    }
    .sefin-header p {
        margin: 6px 0 0 0;
        font-size: 0.95rem;
        color: #e0f2fe;
        opacity: 0.95;
    }
    .badge-sprint {
        display: inline-block;
        background: rgba(255, 255, 255, 0.18);
        border: 1px solid rgba(255, 255, 255, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-top: 8px;
    }

    /* Cartões de Métricas (KPIs) */
    .kpi-card {
        background: #ffffff;
        border-radius: 10px;
        padding: 16px 20px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 6px rgba(0,0,0,0.03);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.06);
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: #64748b;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 2px;
    }
    .kpi-sub {
        font-size: 0.80rem;
        color: #10b981;
        font-weight: 500;
    }

    /* Badges de Faixa de Recuperabilidade */
    .badge-alta {
        background-color: #dcfce7;
        color: #15803d;
        padding: 3px 10px;
        border-radius: 14px;
        font-weight: 600;
        font-size: 0.82rem;
        display: inline-block;
    }
    .badge-media {
        background-color: #fef3c7;
        color: #b45309;
        padding: 3px 10px;
        border-radius: 14px;
        font-weight: 600;
        font-size: 0.82rem;
        display: inline-block;
    }
    .badge-baixa {
        background-color: #fee2e2;
        color: #b91c1c;
        padding: 3px 10px;
        border-radius: 14px;
        font-weight: 600;
        font-size: 0.82rem;
        display: inline-block;
    }

    /* Avisos e Rodapés LGPD */
    .lgpd-box {
        background-color: #f8fafc;
        border-left: 4px solid #0284c7;
        padding: 12px 16px;
        border-radius: 0 8px 8px 0;
        font-size: 0.82rem;
        color: #334155;
        margin-top: 15px;
    }
    .proto-badge {
        display: inline-block;
        background-color: #fef3c7;
        color: #92400e;
        border: 1px solid #f59e0b;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .cookie-banner {
        background-color: #f0f9ff;
        border: 1px solid #bae6fd;
        border-left: 5px solid #0284c7;
        padding: 14px 18px;
        border-radius: 10px;
        margin-bottom: 16px;
        color: #0f172a;
        font-size: 0.90rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ======================================================================================
# 1.0. POLÍTICA DE COOKIES (LGPD) E TERMOS DE USO (VERSÃO 1.0)
# ======================================================================================

TERMOS_VERSAO = "1.0"
TERMOS_DATA_ATUALIZACAO = "01/12/2026"
COOKIE_CONSENT_NAME = "sitrib_lgpd_consent"

COOKIE_POLICY_ROWS = [
    {
        "Tipo": "Estritamente necessários",
        "Para que serve": "Sessão do Streamlit, estado de autenticação simulada (RF01) e registro da sua escolha de consentimento LGPD.",
        "Precisa de consentimento?": "Não (obrigatório)",
        "Duração": "Sessão (ou 30 dias para o registro de consentimento)",
    },
    {
        "Tipo": "Preferências",
        "Para que serve": "Lembrar preferências de exibição e configuração de consentimento entre recarregamentos.",
        "Precisa de consentimento?": "Sim (opt-in)",
        "Duração": "30 dias (ou até revogação)",
    },
    {
        "Tipo": "Estatísticas anônimas",
        "Para que serve": "Contagem agregada de interações na sessão atual para avaliação acadêmica, sem identificar pessoa.",
        "Precisa de consentimento?": "Sim (opt-in)",
        "Duração": "Sessão atual",
    },
]

TERMOS_DE_USO_CLAUSULAS = [
    ("1. Finalidade", "O SITRIB apoia a Secretaria Municipal de Finanças de Palmas-TO (SEFIN) a priorizar administrativamente a cobrança da dívida ativa. O escore é uma recomendação estatística e não substitui a decisão de um servidor público."),
    ("2. Quem pode usar", "Servidores autorizados da SEFIN Palmas e a equipe e banca avaliadora do Projeto Integrador II (BIINAR/UFT). Cada usuário responde pelo uso da sua conta e não deve compartilhar o acesso."),
    ("3. Usos proibidos", "É proibido usar o sistema para cobrar grupos protegidos do IPTU Social (idosos, aposentados, pensionistas e PcD de baixa renda) ou casos com elegibilidade indeterminada (trava fail-closed), tentar reidentificar contribuintes na base anonimizada, discriminar pessoas por renda ou bairro ou extrair dados para outros fins."),
    ("4. Dados e anonimização", "Os dados são anonimizados antes de serem armazenados, conforme descrito no RIA (docs/RIA.md), em conformidade com a LGPD (Lei nº 13.709/2018). Na versão atual de protótipo, o painel opera exclusivamente com dados sintéticos calibrados."),
    ("5. Transparência e contestação", "Todo contribuinte pode solicitar explicação dos critérios utilizados (Art. 20 da LGPD) e revisão humana de ação baseada no escore pelo canal oficial da SEFIN Palmas: PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL."),
    ("6. Limitação de responsabilidade", "Modelos estatísticos podem errar. Toda medida de cobrança exige revisão humana prévia, e a equipe acadêmica não responde por decisões administrativas tomadas pela SEFIN."),
    ("7. Mudanças nestes termos", f"Estes Termos de Uso podem ser atualizados a qualquer momento. A versão vigente (v{TERMOS_VERSAO}) e a data da última alteração ({TERMOS_DATA_ATUALIZACAO}) permanecem visíveis na interface."),
    ("8. Foro e contato", "Dúvidas, solicitações LGPD e contato com o Encarregado (DPO): PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL. Foro: Palmas-TO."),
]


def _ler_cookie_consentimento() -> dict | None:
    """Lê de forma defensiva o cookie de consentimento LGPD enviado pelo navegador."""
    try:
        raw_val = st.context.cookies.get(COOKIE_CONSENT_NAME)
        if not raw_val:
            return None
        parsed = json.loads(urllib.parse.unquote(raw_val))
        if isinstance(parsed, dict) and "necessarios" in parsed:
            return {
                "necessarios": True,
                "preferencias": bool(parsed.get("preferencias", False)),
                "estatisticas": bool(parsed.get("estatisticas", False)),
                "termos_aceitos": bool(parsed.get("termos_aceitos", False)),
                "versao_termos": str(parsed.get("versao_termos", TERMOS_VERSAO)),
                "atualizado_em": str(parsed.get("atualizado_em", "")),
            }
    except Exception:
        return None
    return None


def _inicializar_estado_lgpd() -> None:
    """Inicializa estado de consentimento de cookies e aceite de Termos de Uso."""
    if "lgpd_consent" not in st.session_state:
        cookie_salvo = _ler_cookie_consentimento()
        if cookie_salvo is not None:
            st.session_state["lgpd_consent"] = cookie_salvo
            st.session_state["lgpd_banner_pendente"] = False
        else:
            st.session_state["lgpd_consent"] = {
                "necessarios": True,
                "preferencias": False,
                "estatisticas": False,
                "termos_aceitos": False,
                "versao_termos": TERMOS_VERSAO,
                "atualizado_em": "",
            }
            st.session_state["lgpd_banner_pendente"] = True

    if "lgpd_banner_pendente" not in st.session_state:
        st.session_state["lgpd_banner_pendente"] = True
    if "lgpd_cookie_sync_pending" not in st.session_state:
        st.session_state["lgpd_cookie_sync_pending"] = False
    if "lgpd_stats_anonimas" not in st.session_state:
        st.session_state["lgpd_stats_anonimas"] = {"visitas_sessao": 1, "acoes_registradas": 0}


def _sincronizar_cookie_navegador() -> None:
    """Grava o registro de consentimento no cookie do navegador quando houver alteração."""
    if not st.session_state.get("lgpd_cookie_sync_pending"):
        return
    consent = st.session_state.get("lgpd_consent", {})
    payload = urllib.parse.quote(json.dumps(consent, ensure_ascii=False))
    # Cookie de registro de consentimento (sem dados pessoais de contribuintes)
    components.html(
        f"""
        <script>
        try {{
            document.cookie = "{COOKIE_CONSENT_NAME}={payload}; max-age=2592000; path=/; SameSite=Lax";
        }} catch (e) {{}}
        </script>
        """,
        height=0,
    )
    st.session_state["lgpd_cookie_sync_pending"] = False


def _salvar_consentimento_lgpd(
    preferencias: bool,
    estatisticas: bool,
    termos_aceitos: bool | None = None,
    origem: str = "banner",
) -> None:
    """Atualiza consentimento LGPD em sessão, agenda gravação em cookie e audita o evento."""
    atual = st.session_state.get("lgpd_consent", {})
    novo_termos = atual.get("termos_aceitos", False) if termos_aceitos is None else bool(termos_aceitos)
    st.session_state["lgpd_consent"] = {
        "necessarios": True,
        "preferencias": bool(preferencias),
        "estatisticas": bool(estatisticas),
        "termos_aceitos": novo_termos,
        "versao_termos": TERMOS_VERSAO,
        "atualizado_em": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
    }
    st.session_state["lgpd_banner_pendente"] = False
    st.session_state["lgpd_cookie_sync_pending"] = True
    registrar_evento_auditoria(
        "CONSENTIMENTO_COOKIES_LGPD",
        f"Origem={origem} | necessarios=True | preferencias={bool(preferencias)} | estatisticas={bool(estatisticas)} | termos_v{TERMOS_VERSAO}={novo_termos}",
    )


def _registrar_acao_estatistica_anonima() -> None:
    """Incrementa contador anônimo de uso apenas quando o usuário consentiu estatísticas."""
    consent = st.session_state.get("lgpd_consent", {})
    if consent.get("estatisticas"):
        stats = st.session_state.setdefault("lgpd_stats_anonimas", {"visitas_sessao": 1, "acoes_registradas": 0})
        stats["acoes_registradas"] = stats.get("acoes_registradas", 0) + 1


@st.dialog("🍪 Política e Preferências de Cookies (LGPD)")
def abrir_modal_cookies() -> None:
    """Modal para consulta da Política de Cookies e gestão granular de consentimento."""
    consent = st.session_state.get("lgpd_consent", {})
    st.markdown(
        "O **SITRIB** utiliza apenas os cookies abaixo para funcionamento da interface em Streamlit. "
        "**Não utilizamos cookies de publicidade nem rastreamento entre sites**, e **nenhum cookie "
        "armazena CPF, nome, endereço ou dado pessoal de contribuinte**."
    )
    st.table(pd.DataFrame(COOKIE_POLICY_ROWS))

    st.markdown("#### ⚙️ Gerenciar Consentimento")
    st.toggle(
        "Cookies estritamente necessários (sessão, segurança e registro de consentimento)",
        value=True,
        disabled=True,
        key="dlg_ck_nec",
    )
    opt_pref = st.toggle(
        "Cookies de Preferências (lembrar configurações de tela)",
        value=bool(consent.get("preferencias", False)),
        key="dlg_ck_pref",
    )
    opt_stat = st.toggle(
        "Estatísticas Anônimas de Uso (métricas agregadas da sessão, sem identificar pessoas)",
        value=bool(consent.get("estatisticas", False)),
        key="dlg_ck_stat",
    )

    c1, c2, c3 = st.columns(3)
    if c1.button("💾 Salvar Preferências", type="primary", use_container_width=True, key="dlg_ck_save"):
        _salvar_consentimento_lgpd(opt_pref, opt_stat, origem="modal_personalizado")
        st.rerun()
    if c2.button("✅ Aceitar Todos", use_container_width=True, key="dlg_ck_all"):
        _salvar_consentimento_lgpd(True, True, origem="modal_aceitar_todos")
        st.rerun()
    if c3.button("🛡️ Apenas Necessários", use_container_width=True, key="dlg_ck_min"):
        _salvar_consentimento_lgpd(False, False, origem="modal_apenas_necessarios")
        st.rerun()


@st.dialog(f"📜 Termos de Uso — SITRIB (v{TERMOS_VERSAO})")
def abrir_modal_termos() -> None:
    """Modal com o texto completo dos Termos de Uso e opção de aceite."""
    st.caption(f"Versão vigente: **v{TERMOS_VERSAO}** • Última atualização: **{TERMOS_DATA_ATUALIZACAO}**")
    for titulo, texto in TERMOS_DE_USO_CLAUSULAS:
        st.markdown(f"**{titulo}.** {texto}")

    consent = st.session_state.get("lgpd_consent", {})
    if consent.get("termos_aceitos"):
        st.success(f"Termos de Uso v{TERMOS_VERSAO} aceitos nesta sessão/navegador.")
    else:
        if st.button("✅ Li e concordo com os Termos de Uso", type="primary", use_container_width=True, key="dlg_termos_ok"):
            _salvar_consentimento_lgpd(
                bool(consent.get("preferencias", False)),
                bool(consent.get("estatisticas", False)),
                termos_aceitos=True,
                origem="modal_termos",
            )
            st.rerun()


def render_lgpd_cookie_banner() -> None:
    """Exibe aviso inicial de Cookies (LGPD) e link para Termos de Uso até o usuário decidir."""
    if not st.session_state.get("lgpd_banner_pendente", True):
        return

    st.markdown(
        f"""
        <div class="cookie-banner">
            <strong>🍪 Aviso de Cookies & Privacidade (LGPD — Lei nº 13.709/2018)</strong><br>
            Utilizamos cookies <strong>estritamente necessários</strong> para sessão e segurança do painel, e cookies
            opcionais de <strong>preferências</strong> e <strong>estatísticas anônimas</strong> somente mediante seu
            consentimento. Nenhum cookie armazena CPF, nome ou dado pessoal de contribuintes.
            Consulte também os <strong>Termos de Uso (v{TERMOS_VERSAO} • {TERMOS_DATA_ATUALIZACAO})</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )
    b1, b2, b3, b4 = st.columns([1.3, 1.3, 1.4, 1.2])
    if b1.button("✅ Aceitar Todos os Cookies", type="primary", use_container_width=True, key="bnr_ck_all"):
        _salvar_consentimento_lgpd(True, True, origem="banner")
        st.rerun()
    if b2.button("🛡️ Apenas Necessários", use_container_width=True, key="bnr_ck_min"):
        _salvar_consentimento_lgpd(False, False, origem="banner")
        st.rerun()
    if b3.button("⚙️ Personalizar Cookies", use_container_width=True, key="bnr_ck_cfg"):
        abrir_modal_cookies()
    if b4.button("📜 Ler Termos de Uso", use_container_width=True, key="bnr_termos"):
        abrir_modal_termos()


# ======================================================================================
# 1.1. AUTENTICAÇÃO SIMULADA (RF01) E TRILHA DE AUDITORIA EM SESSÃO (RF10)
# ======================================================================================

MOCK_USERS = {
    "gestor.sefin@palmas.to.gov.br": {
        "senha": "sefin2026",
        "nome": "Gestor Fazendário (Demo)",
        "perfil": "Gestor Fazendário",
        "matricula": "PMW-GEST-001",
    },
    "auditor.sefin@palmas.to.gov.br": {
        "senha": "sefin2026",
        "nome": "Auditor Fiscal (Demo)",
        "perfil": "Auditor Fiscal",
        "matricula": "PMW-AUD-042",
    },
    "cidadao@palmas.to.gov.br": {
        "senha": "palmas2026",
        "nome": "Contribuinte Palmas (Demo)",
        "perfil": "Cidadão / Contribuinte",
        "matricula": "PORTAL-CIDADAO",
    },
}


def registrar_evento_auditoria(acao: str, detalhe: str) -> None:
    """Registra eventos simulados de auditoria LGPD na sessão atual (RF10)."""
    if "audit_logs" not in st.session_state:
        st.session_state["audit_logs"] = []
    usuario_atual = st.session_state.get("auth_user") or {}
    st.session_state["audit_logs"].insert(
        0,
        {
            "timestamp_iso": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
            "usuario": usuario_atual.get("email", "anonimo"),
            "perfil": usuario_atual.get("perfil", "Não autenticado"),
            "ip_simulado": "127.0.0.1",
            "acao": acao,
            "detalhe": detalhe,
        },
    )
    _registrar_acao_estatistica_anonima()


def _autenticar_usuario(email: str) -> None:
    dados = MOCK_USERS[email]
    st.session_state["auth_user"] = {
        "email": email,
        "nome": dados["nome"],
        "perfil": dados["perfil"],
        "matricula": dados["matricula"],
    }
    st.session_state["login_tentativas"] = 0
    consent = st.session_state.get("lgpd_consent", {})
    if not consent.get("termos_aceitos"):
        _salvar_consentimento_lgpd(
            bool(consent.get("preferencias", False)),
            bool(consent.get("estatisticas", False)),
            termos_aceitos=True,
            origem="login_aceite_termos",
        )
    registrar_evento_auditoria("LOGIN_SIMULADO", f"Acesso autenticado via RBAC/MFA mock ({dados['perfil']}).")


def render_login_gate() -> None:
    """Exibe tela de login mockada para demonstração do RF01 (RBAC + MFA simulado)."""
    _inicializar_estado_lgpd()
    _sincronizar_cookie_navegador()

    if "auth_user" not in st.session_state:
        st.session_state["auth_user"] = None
    if "login_tentativas" not in st.session_state:
        st.session_state["login_tentativas"] = 0

    if st.session_state["auth_user"] is not None:
        return

    st.markdown(
        """
        <div class="sefin-header">
            <h1>Secretaria Municipal de Finanças de Palmas — SEFIN</h1>
            <p>SITRIB • Acesso Institucional Simulado (Protótipo RF01 — RBAC & MFA)</p>
            <span class="badge-sprint">Ambiente de Apresentação • Credenciais Mockadas</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_lgpd_cookie_banner()

    col_esq, col_centro, col_dir = st.columns([1, 1.5, 1])
    with col_centro:
        st.warning(
            "🚧 **Tela de Login Simulada (RF01 — Em Desenvolvimento para Produção):** "
            "Autenticação com dados mockados apenas para simular reconhecimento de perfil (RBAC) e MFA na apresentação."
        )

        bloqueado = st.session_state["login_tentativas"] >= 3
        if bloqueado:
            st.error("🔒 Acesso temporariamente bloqueado após 3 tentativas inválidas consecutivas (simulação RF01).")
            if st.button("🔄 Desbloquear Ambiente Demo", use_container_width=True):
                st.session_state["login_tentativas"] = 0
                st.rerun()

        with st.form("form_login_mock"):
            email_input = st.text_input("E-mail institucional / Gov.br:", value="gestor.sefin@palmas.to.gov.br")
            senha_input = st.text_input("Senha:", type="password", value="sefin2026")
            mfa_input = st.text_input("Token MFA (simulado: 123456):", value="123456")
            entrar = st.form_submit_button("🔐 Entrar no SITRIB", use_container_width=True, disabled=bloqueado)

        aceitou_termos = st.checkbox(
            f"Li e concordo com os Termos de Uso (v{TERMOS_VERSAO}) e com a Política de Cookies (LGPD).",
            value=True,
            key="chk_termos_login",
        )

        c_doc1, c_doc2 = st.columns(2)
        if c_doc1.button(f"📜 Ler Termos de Uso (v{TERMOS_VERSAO})", use_container_width=True, key="lgn_btn_termos"):
            abrir_modal_termos()
        if c_doc2.button("🍪 Política e Preferências de Cookies", use_container_width=True, key="lgn_btn_cookies"):
            abrir_modal_cookies()

        if entrar:
            if not aceitou_termos:
                st.error(f"É necessário concordar com os Termos de Uso (v{TERMOS_VERSAO}) para acessar o sistema.")
            else:
                email_norm = email_input.strip().lower()
                user_rec = MOCK_USERS.get(email_norm)
                if user_rec and senha_input == user_rec["senha"] and mfa_input.strip() == "123456":
                    _autenticar_usuario(email_norm)
                    st.rerun()
                else:
                    st.session_state["login_tentativas"] += 1
                    registrar_evento_auditoria("LOGIN_FALHA", f"Tentativa inválida para '{email_norm}'.")
                    restantes = max(0, 3 - st.session_state["login_tentativas"])
                    st.error(f"Credenciais ou token MFA inválidos. Tentativas restantes: {restantes}.")

        st.markdown("##### ⚡ Acesso Rápido para Apresentação (Dados Mockados)")
        c_q1, c_q2, c_q3 = st.columns(3)
        if c_q1.button("🏛️ Gestor Fazendário", use_container_width=True):
            if not st.session_state.get("chk_termos_login", True):
                st.error(f"Aceite os Termos de Uso (v{TERMOS_VERSAO}) antes de entrar.")
            else:
                _autenticar_usuario("gestor.sefin@palmas.to.gov.br")
                st.rerun()
        if c_q2.button("🕵️ Auditor Fiscal", use_container_width=True):
            if not st.session_state.get("chk_termos_login", True):
                st.error(f"Aceite os Termos de Uso (v{TERMOS_VERSAO}) antes de entrar.")
            else:
                _autenticar_usuario("auditor.sefin@palmas.to.gov.br")
                st.rerun()
        if c_q3.button("👤 Cidadão", use_container_width=True):
            if not st.session_state.get("chk_termos_login", True):
                st.error(f"Aceite os Termos de Uso (v{TERMOS_VERSAO}) antes de entrar.")
            else:
                _autenticar_usuario("cidadao@palmas.to.gov.br")
                st.rerun()

        with st.expander("🔑 Credenciais Mockadas Disponíveis"):
            st.markdown(
                """
                - **Gestor Fazendário:** `gestor.sefin@palmas.to.gov.br` | senha: `sefin2026` | MFA: `123456`
                - **Auditor Fiscal:** `auditor.sefin@palmas.to.gov.br` | senha: `sefin2026` | MFA: `123456`
                - **Cidadão:** `cidadao@palmas.to.gov.br` | senha: `palmas2026` | MFA: `123456`
                """
            )

    st.stop()


render_login_gate()
render_lgpd_cookie_banner()


# ======================================================================================
# 2. CARREGAMENTO E GERENCIAMENTO DE DADOS E MODELOS (CACHE OTIMIZADO)
# ======================================================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
DATA_DIR = os.path.join(BASE_DIR, "data")
DEFAULT_DATA_FILE = os.path.join(DATA_DIR, "divida_ativa_palmas.csv")

@st.cache_data(show_spinner="Carregando base de dados tributários...")
def load_data(file_source=None):
    """
    Carrega a base de dados tratada de dívida ativa da SEFIN Palmas.
    Se o arquivo não existir fisicamente, aciona dinamicamente a geração sintética.
    """
    if file_source is not None:
        if isinstance(file_source, str) and os.path.exists(file_source):
            df = pd.read_csv(file_source)
        else:
            df = pd.read_csv(file_source)
        return df

    if os.path.exists(DEFAULT_DATA_FILE):
        return pd.read_csv(DEFAULT_DATA_FILE)

    # Fallback automático: gera sinteticamente respeitando Palmas-TO
    try:
        import sys
        sys.path.append(DATA_DIR)
        from generate_synthetic_data import generate_sefin_data
        df = generate_sefin_data(n_samples=2500)
        os.makedirs(DATA_DIR, exist_ok=True)
        df.to_csv(DEFAULT_DATA_FILE, index=False, encoding="utf-8")
        return df
    except Exception:
        # Mini gerador de contingência caso os módulos externos não estejam no path
        np.random.seed(42)
        n = 1000
        return pd.DataFrame({
            "id_devedor": [f"SEFIN-PMW-{100000+i}" for i in range(n)],
            "contribuinte": [f"Contribuinte Anonimizado {i} (PF/PJ)" for i in range(n)],
            "documento_mascarado": [f"***.{100+i%899}.***-**" for i in range(n)],
            "tipo_pessoa": np.random.choice(["Pessoa Física (PF)", "Pessoa Jurídica (PJ)"], n),
            "numero_cda": [f"2023/CDA-{10000+i}" for i in range(n)],
            "tributo": np.random.choice(["IPTU", "ISSQN", "ITBI", "Taxas de Licenciamento"], n),
            "ano_inscricao": np.random.choice([2020, 2021, 2022, 2023, 2024], n),
            "tempo_inscricao_meses": np.random.randint(12, 72, n),
            "valor_principal": np.random.exponential(4500, n).round(2),
            "juros_multas": np.random.exponential(1200, n).round(2),
            "valor_total_divida": np.random.exponential(5700, n).round(2),
            "quantidade_debitos": np.random.randint(1, 8, n),
            "historico_parcelamentos": np.random.randint(0, 3, n),
            "execucao_ajuizada": np.random.choice(["Sim", "Não"], n),
            "possui_bens": np.random.choice(["Sim", "Não"], n),
            "contato_atualizado": np.random.choice(["Sim", "Não"], n),
            "faixa_renda": np.random.choice(["Até 2 SM", "2 a 5 SM", "5 a 10 SM", "Acima de 10 SM"], n),
            "regiao": np.random.choice(["Plano Diretor Sul", "Plano Diretor Norte", "Região Sul (Taquaralto)", "Jardins Aureny"], n),
            "bairro_setor": np.random.choice(["Quadra 104 Sul", "Quadra 110 Norte", "Taquaralto", "Jardim Aureny III"], n),
            "latitude": np.random.uniform(-10.33, -10.16, n),
            "longitude": np.random.uniform(-48.34, -48.29, n),
            "score_recuperabilidade": np.random.uniform(10, 95, n).round(1),
            "faixa_recuperabilidade": np.random.choice(["Alta", "Média", "Baixa"], n),
            "canal_recomendado": "Cobrança Digital (WhatsApp / DDA)"
        })

@st.cache_resource(show_spinner="Carregando modelo preditivo serializado...")
def load_ml_model(model_path_or_bytes):
    """
    Carrega pipeline de machine learning previamente serializado (.joblib ou .pkl).
    """
    try:
        if isinstance(model_path_or_bytes, str):
            model = joblib.load(model_path_or_bytes)
        else:
            model = joblib.load(io.BytesIO(model_path_or_bytes))
        return model, "OK"
    except Exception as e:
        return None, str(e)

def load_metrics_audit():
    """Carrega as métricas de auditoria da Sprint 4 caso disponíveis."""
    metrics_file = os.path.join(MODELS_DIR, "model_metrics.json")
    if os.path.exists(metrics_file):
        try:
            with open(metrics_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    return None



def load_fairness_audit():
    """Carrega os resultados de auditoria de fairness e explicabilidade da Sprint 5."""
    audit_file = os.path.join(BASE_DIR, "docs", "auditoria_fairness_resultados.json")
    if os.path.exists(audit_file):
        try:
            with open(audit_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    return None


@st.cache_data(show_spinner="Executando pipeline de inferência preditiva e scoring...")
def run_pipeline_inference(df_input: pd.DataFrame, model_name: str):
    """
    Executa o pipeline de inferência e scoring com cache do Streamlit,
    garantindo velocidade e rastreabilidade nas interações.
    """
    pipeline = get_pipeline_inferencia_singleton()
    df_result, metadata = pipeline.executar_inferencia(df_input, model_name)
    return df_result, metadata

# ======================================================================================
# 3. BARRA LATERAL (SIDEBAR): GESTÃO DE ARTEFATOS, MODELOS E FILTROS TRIBUTÁRIOS
# ======================================================================================

st.sidebar.image(
    "https://img.icons8.com/fluency/96/courthouse.png", 
    width=64
)
st.sidebar.markdown("## **SEFIN Palmas**")
st.sidebar.caption("Inteligência Tributária • Dívida Ativa | Sprint 5 (UFT BIINAR)")

auth_info = st.session_state.get("auth_user") or {}
st.sidebar.info(
    f"👤 **{auth_info.get('nome', 'Usuário Demo')}**  \n"
    f"Perfil: `{auth_info.get('perfil', 'Gestor Fazendário')}` *(RBAC Simulado)*"
)
if st.sidebar.button("🚪 Sair / Trocar Perfil", use_container_width=True):
    registrar_evento_auditoria("LOGOUT_SIMULADO", "Sessão encerrada pelo usuário.")
    st.session_state["auth_user"] = None
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.subheader("🤖 Modelos Preditivos (/models)")

# Busca automática por modelos disponíveis no diretório /models (campeão primeiro)
available_models = []
if os.path.exists(MODELS_DIR):
    raw_models = [
        os.path.basename(p)
        for p in glob.glob(os.path.join(MODELS_DIR, "*.joblib")) + glob.glob(os.path.join(MODELS_DIR, "*.pkl"))
    ]
    available_models = sorted(
        raw_models,
        key=lambda nome: (0 if nome == GerenciadorModelos.MODELO_CAMPEAO_DEFAULT else 1, nome),
    )

model_options = ["Carregar do repositório (/models)", "Fazer Upload de Modelo (.joblib / .pkl)"]
model_mode = st.sidebar.radio("Origem do Modelo:", model_options, label_visibility="collapsed")

active_model = None
active_model_name = "Nenhum modelo ativo"

if model_mode == "Carregar do repositório (/models)":
    if available_models:
        selected_model_file = st.sidebar.selectbox("Selecione o modelo treinado:", available_models)
        model_path = os.path.join(MODELS_DIR, selected_model_file)
        active_model, err = load_ml_model(model_path)
        if active_model:
            active_model_name = selected_model_file
            st.sidebar.success(f"Modelo Ativo: `{selected_model_file}`", icon="✅")
        else:
            st.sidebar.error(f"Erro ao carregar modelo: {err}")
    else:
        st.sidebar.warning("Nenhum modelo (.joblib/.pkl) encontrado em `/models`.")
else:
    uploaded_model_file = st.sidebar.file_uploader("Upload do modelo serializado:", type=["joblib", "pkl"])
    if uploaded_model_file is not None:
        active_model, err = load_ml_model(uploaded_model_file.read())
        if active_model:
            active_model_name = uploaded_model_file.name
            st.sidebar.success(f"Modelo carregado: `{uploaded_model_file.name}`", icon="✅")
        else:
            st.sidebar.error(f"Erro ao carregar: {err}")

st.sidebar.markdown("---")
st.sidebar.subheader("📂 Base de Dados Tributária")
data_source_mode = st.sidebar.radio(
    "Base de dados ativa:", 
    ["Padrão SEFIN (Palmas-TO Tratada)", "Fazer Upload de CSV/Excel"],
    label_visibility="collapsed"
)

df_raw = None
if data_source_mode == "Padrão SEFIN (Palmas-TO Tratada)":
    df_raw = load_data()
else:
    uploaded_data_file = st.sidebar.file_uploader("Envie arquivo CSV ou Excel:", type=["csv", "xlsx"])
    if uploaded_data_file is not None:
        try:
            if uploaded_data_file.name.endswith(".csv"):
                df_raw = pd.read_csv(uploaded_data_file)
            else:
                df_raw = pd.read_excel(uploaded_data_file)
            st.sidebar.success(f"Base carregada: {len(df_raw)} registros", icon="📊")
        except Exception as e:
            st.sidebar.error(f"Erro ao ler arquivo: {e}")
            df_raw = load_data()
    else:
        df_raw = load_data()

# Garantia de integridade das colunas
if "valor_total_divida" not in df_raw.columns and "valor_principal" in df_raw.columns:
    df_raw["valor_total_divida"] = df_raw["valor_principal"] + df_raw.get("juros_multas", 0)

# Integração do Pipeline de Inferência e Scoring (Hyag - Sprint 4)
inference_meta = None
if active_model_name and active_model_name != "Nenhum modelo ativo":
    try:
        df_raw, inference_meta = run_pipeline_inference(df_raw, active_model_name)
    except Exception as e:
        st.sidebar.warning(f"Inferência automática em contingência: {e}")

# ======================================================================================
# FILTROS GLOBAIS DE PERFIL TRIBUTÁRIO (SIDEBAR)
# ======================================================================================
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Filtros Globais Fiscais")

# 1. Filtro de Tributos
todos_tributos = sorted(list(df_raw["tributo"].dropna().unique()))
filtro_tributos = st.sidebar.multiselect(
    "Espécie Tributária:",
    options=todos_tributos,
    default=todos_tributos
)

# 2. Filtro de Regiões de Palmas
todas_regioes = sorted(list(df_raw["regiao"].dropna().unique()))
filtro_regioes = st.sidebar.multiselect(
    "Região de Palmas-TO:",
    options=todas_regioes,
    default=todas_regioes
)

# 3. Filtro Tipo de Pessoa
filtro_pessoa = st.sidebar.selectbox(
    "Perfil do Contribuinte:",
    options=["Todos", "Pessoa Física (PF)", "Pessoa Jurídica (PJ)"]
)

# 4. Filtro Faixa de Valor (Slider Dinâmico)
min_val = float(df_raw["valor_total_divida"].min())
max_val = float(df_raw["valor_total_divida"].max())
filtro_valor = st.sidebar.slider(
    "Faixa de Valor da Dívida (R$):",
    min_value=round(min_val, 0),
    max_value=round(max_val, 0),
    value=(round(min_val, 0), round(max_val, 0)),
    step=500.0,
    format="R$ %.0f"
)

# 5. Filtro Tempo de Inscrição (meses)
if "tempo_inscricao_meses" in df_raw.columns:
    max_meses = int(df_raw["tempo_inscricao_meses"].max())
    filtro_meses = st.sidebar.slider(
        "Tempo em Dívida Ativa (meses):",
        min_value=1,
        max_value=max_meses,
        value=(1, max_meses)
    )
else:
    filtro_meses = (1, 120)

# 6. Filtro Situação da Execução Fiscal
filtro_execucao = st.sidebar.radio(
    "Execução Fiscal Ajuizada:",
    options=["Todos", "Somente Ajuizados", "Não Ajuizados"],
    horizontal=True
)

# Aplicação dos Filtros Globais
df_filtered = df_raw.copy()

if filtro_tributos:
    df_filtered = df_filtered[df_filtered["tributo"].isin(filtro_tributos)]

if filtro_regioes:
    df_filtered = df_filtered[df_filtered["regiao"].isin(filtro_regioes)]

if filtro_pessoa != "Todos":
    df_filtered = df_filtered[df_filtered["tipo_pessoa"] == filtro_pessoa]

df_filtered = df_filtered[
    (df_filtered["valor_total_divida"] >= filtro_valor[0]) &
    (df_filtered["valor_total_divida"] <= filtro_valor[1])
]

if "tempo_inscricao_meses" in df_filtered.columns:
    df_filtered = df_filtered[
        (df_filtered["tempo_inscricao_meses"] >= filtro_meses[0]) &
        (df_filtered["tempo_inscricao_meses"] <= filtro_meses[1])
    ]

if filtro_execucao == "Somente Ajuizados" and "execucao_ajuizada" in df_filtered.columns:
    df_filtered = df_filtered[df_filtered["execucao_ajuizada"] == "Sim"]
elif filtro_execucao == "Não Ajuizados" and "execucao_ajuizada" in df_filtered.columns:
    df_filtered = df_filtered[df_filtered["execucao_ajuizada"] == "Não"]

# Rodapé de Conformidade LGPD na Sidebar
consent_sb = st.session_state.get("lgpd_consent", {})
st.sidebar.markdown(
    f"""
    <div class="lgpd-box">
        <strong>🔒 Conformidade Ética & LGPD</strong><br>
        Ambiente homologado com anonimização de dados pessoais e identificadores sintéticos 
        (Art. 13 da Lei 13.709/2018).<br>
        <small>🍪 Cookies: Necessários (Ativos) • Preferências ({'Sim' if consent_sb.get('preferencias') else 'Não'}) • Estatísticas ({'Sim' if consent_sb.get('estatisticas') else 'Não'})</small>
    </div>
    """,
    unsafe_allow_html=True
)
if st.sidebar.button("🍪 Preferências de Cookies (LGPD)", use_container_width=True, key="sb_btn_cookies"):
    abrir_modal_cookies()
if st.sidebar.button(f"📜 Termos de Uso (v{TERMOS_VERSAO})", use_container_width=True, key="sb_btn_termos"):
    abrir_modal_termos()


# ======================================================================================
# 4. CABEÇALHO PRINCIPAL E PAINEL DE KPIS EXECUTIVOS
# ======================================================================================

st.markdown(
    f"""
    <div class="sefin-header">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap;">
            <div>
                <h1>Secretaria Municipal de Finanças de Palmas — SEFIN</h1>
                <p>Painel Inteligente de Priorização e Scoring de Recuperabilidade da Dívida Ativa</p>
                <span class="badge-sprint">Sprint 5 • Governança, Ética e MVP Operacional de IA (UFT BIINAR)</span>
            </div>
            <div style="text-align: right; margin-top: 8px;">
                <span style="font-size: 0.85rem; color: #bae6fd;">Modelo Ativo no Backend:</span><br>
                <strong style="color: #ffffff; font-size: 0.95rem;">{active_model_name}</strong>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Cálculo dos Indicadores-Chave Globais
total_divida = df_filtered["valor_total_divida"].sum()
total_devedores = len(df_filtered)
ticket_medio = total_divida / total_devedores if total_devedores > 0 else 0.0

df_alta = df_filtered[df_filtered["faixa_recuperabilidade"] == "Alta"]
total_potencial_alta = df_alta["valor_total_divida"].sum()
score_medio = df_filtered["score_recuperabilidade"].mean() if total_devedores > 0 else 0.0

col_kpi1, col_kpi2, col_kpi3, col_kpi4, col_kpi5 = st.columns(5)

with col_kpi1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Volume Total em Dívida</div>
            <div class="kpi-value">R$ {total_divida:,.2f}</div>
            <div class="kpi-sub" style="color: #0284c7;">Base Selecionada</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col_kpi2:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Potencial Imediato (Alta)</div>
            <div class="kpi-value" style="color: #15803d;">R$ {total_potencial_alta:,.2f}</div>
            <div class="kpi-sub">{len(df_alta)} contribuintes prioritários</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col_kpi3:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Devedores Filtrados</div>
            <div class="kpi-value">{total_devedores:,}</div>
            <div class="kpi-sub" style="color: #64748b;">De {len(df_raw):,} registros totais</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col_kpi4:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Ticket Médio</div>
            <div class="kpi-value">R$ {ticket_medio:,.2f}</div>
            <div class="kpi-sub" style="color: #64748b;">Por certidão ativa</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col_kpi5:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Score Médio da IA</div>
            <div class="kpi-value" style="color: #0369a1;">{score_medio:.1f} <span style="font-size: 1rem;">/ 100</span></div>
            <div class="kpi-sub" style="color: #0284c7;">Índice de Recuperabilidade</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)


# ======================================================================================
# ESTRUTURAÇÃO POR ABAS FUNCIONAIS (MÓDULOS 1, 2, 3 E GOVERNANÇA)
# ======================================================================================

tab_ranking, tab_mapa, tab_simulador, tab_governanca, tab_prototipos = st.tabs([
    "📋 Módulo 1: Ranking de Devedores",
    "🗺️ Módulo 2: Mapa de Calor de Inadimplência",
    "💰 Módulo 3: Projeção de Arrecadação",
    "🛡️ Governança, Fairness & Auditoria (Sprint 5)",
    "🚧 Protótipos Complementares (RF03–RF10)"
])


# ======================================================================================
# MÓDULO 1: RANKING DE DEVEDORES E PRIORIZAÇÃO DA COBRANÇA
# ======================================================================================

with tab_ranking:
    st.subheader("📋 Ranking Estratégico de Recuperabilidade da Dívida")
    st.caption("Ordenação inteligente com salvaguarda formal do IPTU Social: registros protegidos ou sem verificação cadastral não são encaminhados nem exportados para ações preditivas de cobrança.")

    # Resumo de Governança Social na visão filtrada
    n_total_f = len(df_filtered)
    n_elegiveis_f = int(df_filtered.get("elegivel_acao_preditiva", pd.Series([False] * n_total_f)).sum())
    n_protegidos_f = int((df_filtered.get("status_protecao_social", pd.Series(dtype=str)) == StatusProtecaoSocial.PROTEGIDO_IPTU_SOCIAL.value).sum())
    n_pendentes_f = int((df_filtered.get("status_protecao_social", pd.Series(dtype=str)) == StatusProtecaoSocial.PENDENTE_VERIFICACAO.value).sum())

    if n_total_f > 0:
        if n_elegiveis_f == 0:
            st.warning(
                f"🛡️ **Salvaguarda Social (Fail-Closed):** Dos **{n_total_f:,}** registros selecionados, "
                f"**{n_protegidos_f:,}** são protegidos pelo IPTU Social e **{n_pendentes_f:,}** aguardam verificação cadastral de elegibilidade "
                f"(ex.: base sintética sem confirmação formal de isenção). Nenhum registro sem verificação é exportado para cobrança preditiva.",
                icon="🛡️",
            )
        else:
            st.info(
                f"🛡️ **Proteção IPTU Social Ativa:** **{n_elegiveis_f:,}** elegíveis à cobrança preditiva | "
                f"**{n_protegidos_f:,}** protegidos (IPTU Social) | **{n_pendentes_f:,}** pendentes de verificação.",
                icon="✅",
            )

    # Filtros e controles rápidos do ranking
    c_filt1, c_filt2, c_filt3, c_filt4 = st.columns([2, 2, 2, 2])
    
    with c_filt1:
        faixas_selecionadas = st.multiselect(
            "Filtrar por Faixa de Recuperabilidade:",
            options=["Alta", "Média", "Baixa"],
            default=["Alta", "Média", "Baixa"],
            help="Alta: Score >= 68 | Média: 42 a 67 | Baixa: < 42"
        )
    
    with c_filt2:
        search_query = st.text_input(
            "Pesquisar Contribuinte, CDA ou Documento:",
            placeholder="Digite parte do nome, CDA ou ID...",
            help="Busca dinâmica em tempo real"
        )

    with c_filt3:
        visao_protecao = st.selectbox(
            "Escopo de Governança (Tabela):",
            options=[
                "Todos (Modo Auditoria / Preservar Histórico)",
                "Somente Elegíveis à Cobrança Preditiva",
                "Somente Protegidos / Pendentes (IPTU Social)",
            ],
            help="A exportação de lista de cobrança inclui exclusivamente registros elegíveis verificados."
        )

    with c_filt4:
        ordem_ranking = st.selectbox(
            "Critério de Ordenação:",
            options=[
                "Score de Recuperabilidade (Decrescente)",
                "Fila Priorizada Heap Máximo SEFIN (O(log n))",
                "Valor Total da Dívida (Decrescente)",
                "Menor Tempo em Dívida (Mais Recente)",
                "Maior Tempo em Dívida (Mais Antigo)"
            ]
        )

    # Filtragem interna do Ranking (mantém visão de auditoria configurável sem expor protegidos na exportação)
    df_rank = df_filtered.copy()
    if faixas_selecionadas:
        df_rank = df_rank[df_rank["faixa_recuperabilidade"].isin(faixas_selecionadas)]

    if visao_protecao == "Somente Elegíveis à Cobrança Preditiva" and "elegivel_acao_preditiva" in df_rank.columns:
        df_rank = df_rank[df_rank["elegivel_acao_preditiva"] == True]
    elif visao_protecao == "Somente Protegidos / Pendentes (IPTU Social)" and "elegivel_acao_preditiva" in df_rank.columns:
        df_rank = df_rank[df_rank["elegivel_acao_preditiva"] == False]

    if search_query:
        q = search_query.strip().lower()
        mask = (
            df_rank["contribuinte"].astype(str).str.lower().str.contains(q) |
            df_rank["id_devedor"].astype(str).str.lower().str.contains(q) |
            df_rank["numero_cda"].astype(str).str.lower().str.contains(q) |
            df_rank["documento_mascarado"].astype(str).str.lower().str.contains(q)
        )
        df_rank = df_rank[mask]

    # Ordenação
    if ordem_ranking == "Fila Priorizada Heap Máximo SEFIN (O(log n))":
        pipeline_heap = get_pipeline_inferencia_singleton()
        ranking_heap = pipeline_heap.priorizar_fila_cobranca(df_rank)
        map_ordem = {item["id_divida"]: item["posicao"] for item in ranking_heap}
        id_col = "id_devedor" if "id_devedor" in df_rank.columns else "numero_cda"
        df_rank["posicao_heap"] = df_rank[id_col].map(map_ordem)
        df_rank = df_rank.dropna(subset=["posicao_heap"]).sort_values(by="posicao_heap")
    elif ordem_ranking == "Score de Recuperabilidade (Decrescente)":
        df_rank = df_rank.sort_values(by="score_recuperabilidade", ascending=False)
    elif ordem_ranking == "Valor Total da Dívida (Decrescente)":
        df_rank = df_rank.sort_values(by="valor_total_divida", ascending=False)
    elif ordem_ranking == "Menor Tempo em Dívida (Mais Recente)":
        df_rank = df_rank.sort_values(by="tempo_inscricao_meses", ascending=True)
    else:
        df_rank = df_rank.sort_values(by="tempo_inscricao_meses", ascending=False)

    # Exibição do resumo do segmento
    col_c1, col_c2, col_c3, col_c4 = st.columns(4)
    col_c1.metric("Registros na Visão", f"{len(df_rank):,}")
    col_c2.metric("Total Financeiro na Visão", f"R$ {df_rank['valor_total_divida'].sum():,.2f}")
    col_c3.metric("Score Máximo", f"{df_rank['score_recuperabilidade'].max() if len(df_rank) > 0 else 0:.1f}")
    
    # Botão de exportação segura (exclui protegidos e indeterminados via backend)
    pipeline_export = get_pipeline_inferencia_singleton()
    csv_cobranca_segura = pipeline_export.exportar_ranking_cobranca_csv(df_rank)
    df_elegiveis_export, _ = pipeline_export.filtrar_elegiveis_cobranca(df_rank)
    col_c4.download_button(
        label=f"📥 Exportar Cobrança Segura ({len(df_elegiveis_export)} elegíveis)",
        data=csv_cobranca_segura,
        file_name="sefin_palmas_cobranca_prioritaria.csv",
        mime="text/csv",
        use_container_width=True,
        disabled=(len(df_elegiveis_export) == 0),
        help="Exporta apenas contribuintes verificados como não protegidos pelo IPTU Social."
    )

    # Configuração de Colunas do Dataframe Dinâmico
    cols_display = [
        "id_devedor", "contribuinte", "documento_mascarado", "numero_cda", "tributo",
        "regiao", "bairro_setor", "tempo_inscricao_meses", "valor_total_divida",
        "score_recuperabilidade", "faixa_recuperabilidade", "status_protecao_social", "canal_recomendado"
    ]
    cols_display = [c for c in cols_display if c in df_rank.columns]

    st.dataframe(
        df_rank[cols_display],
        column_config={
            "id_devedor": st.column_config.TextColumn("ID Registro", width="small"),
            "contribuinte": st.column_config.TextColumn("Contribuinte (Anonimizado)", width="medium"),
            "documento_mascarado": st.column_config.TextColumn("CPF/CNPJ", width="small"),
            "numero_cda": st.column_config.TextColumn("Certidão CDA", width="small"),
            "tributo": st.column_config.TextColumn("Tributo", width="small"),
            "regiao": st.column_config.TextColumn("Região", width="medium"),
            "bairro_setor": st.column_config.TextColumn("Setor / Quadra", width="medium"),
            "tempo_inscricao_meses": st.column_config.NumberColumn("Tempo (Meses)", format="%d m"),
            "valor_total_divida": st.column_config.NumberColumn("Valor Total", format="R$ %.2f"),
            "score_recuperabilidade": st.column_config.ProgressColumn(
                "Score IA",
                help="Score de Recuperabilidade calculado pelo modelo (0 a 100)",
                format="%.1f",
                min_value=0,
                max_value=100
            ),
            "faixa_recuperabilidade": st.column_config.TextColumn("Faixa de Risco", width="small"),
            "status_protecao_social": st.column_config.TextColumn("Proteção Social (IPTU)", width="medium"),
            "canal_recomendado": st.column_config.TextColumn("Canal de Cobrança Sugerido", width="large")
        },
        use_container_width=True,
        height=450,
        hide_index=True
    )

    # RAIO-X DETALHADO DO DEVEDOR SELECIONADO
    st.markdown("---")
    st.subheader("🔍 Raio-X Detalhado do Contribuinte Selecionado")
    
    if len(df_rank) > 0:
        lista_devedores = df_rank["id_devedor"].tolist()
        devedor_selecionado_id = st.selectbox(
            "Selecione um contribuinte do ranking para auditoria detalhada:",
            options=lista_devedores,
            format_func=lambda x: f"{x} - {df_rank[df_rank['id_devedor']==x]['contribuinte'].values[0]} (R$ {df_rank[df_rank['id_devedor']==x]['valor_total_divida'].values[0]:,.2f})"
        )

        row_dev = df_rank[df_rank["id_devedor"] == devedor_selecionado_id].iloc[0]

        cx1, cx2, cx3 = st.columns([1.2, 1.2, 1.6])
        
        with cx1:
            st.markdown(f"**Identificação:** `{row_dev['id_devedor']}`")
            st.markdown(f"**Nome:** {row_dev['contribuinte']}")
            st.markdown(f"**Documento:** `{row_dev['documento_mascarado']}`")
            st.markdown(f"**Tipo:** {row_dev.get('tipo_pessoa', 'N/A')}")
            st.markdown(f"**Localização:** {row_dev.get('bairro_setor', 'N/A')} ({row_dev.get('regiao', 'N/A')})")

        with cx2:
            st.markdown(f"**CDA Inscrição:** `{row_dev.get('numero_cda', 'N/A')}`")
            st.markdown(f"**Tributo:** {row_dev.get('tributo', 'N/A')}")
            st.markdown(f"**Exercício Fiscal:** {row_dev.get('ano_inscricao', 'N/A')} ({row_dev.get('tempo_inscricao_meses', 'N/A')} meses em atraso)")
            st.markdown(f"**Valor Principal:** R$ {row_dev.get('valor_principal', 0):,.2f}")
            st.markdown(f"**Juros e Multas:** R$ {row_dev.get('juros_multas', 0):,.2f}")
            st.markdown(f"**Total Consolidado:** :red[**R$ {row_dev['valor_total_divida']:,.2f}**]")

        with cx3:
            faixa = row_dev["faixa_recuperabilidade"]
            badge_class = "badge-alta" if faixa == "Alta" else ("badge-media" if faixa == "Média" else "badge-baixa")
            
            st.markdown(f"### Score: **{row_dev['score_recuperabilidade']:.1f} / 100** <span class='{badge_class}'>{faixa} Recuperabilidade</span>", unsafe_allow_html=True)
            st.progress(row_dev["score_recuperabilidade"] / 100.0)
            
            st.markdown(f"**Canal de Atuação Recomendado:**")
            st.info(f"👉 **{row_dev.get('canal_recomendado', 'Cobrança Administrativa')}**")
            
            st.markdown(f"- Bens penhoráveis identificados: **{row_dev.get('possui_bens', 'Não informado')}**")
            st.markdown(f"- Cadastro de contato atualizado: **{row_dev.get('contato_atualizado', 'Sim')}**")
            st.markdown(f"- Ajuizamento de execução fiscal: **{row_dev.get('execucao_ajuizada', 'Não')}**")
            st.markdown(f"- Status IPTU Social: **{row_dev.get('status_protecao_social', 'PENDENTE_VERIFICACAO')}**")

            # Interpretabilidade Local: Decomposição de Fatores e Caminhos das Árvores
            try:
                scoring_eng = get_pipeline_inferencia_singleton().scoring
                calc_exp = scoring_eng.calcular_score_individual(
                    probabilidade_recuperacao=float(row_dev.get("probabilidade_recuperacao", row_dev["score_recuperabilidade"]/100.0)),
                    tempo_inscricao_meses=float(row_dev.get("tempo_inscricao_meses", 24)),
                    valor_total_divida=float(row_dev["valor_total_divida"]),
                    possui_bens=str(row_dev.get("possui_bens", "Não")),
                    contato_atualizado=str(row_dev.get("contato_atualizado", "Sim")),
                    historico_parcelamentos=int(row_dev.get("historico_parcelamentos", 0)),
                    execucao_ajuizada=str(row_dev.get("execucao_ajuizada", "Não")),
                    faixa_renda=str(row_dev.get("faixa_renda", "2 a 5 SM")),
                    isencao_iptu_social=row_dev.get("isencao_iptu_social", None),
                    dados_protecao=row_dev.to_dict(),
                )
                df_fat = pd.DataFrame([
                    {"Fator": "Modelo IA (50%)", "Pontos": calc_exp.fatores_contribuicao.get("contribuicao_modelo_ia", 0)},
                    {"Fator": "Antiguidade", "Pontos": calc_exp.fatores_contribuicao.get("contribuicao_antiguidade", 0)},
                    {"Fator": "Valor Dívida", "Pontos": calc_exp.fatores_contribuicao.get("contribuicao_valor_divida", 0)},
                    {"Fator": "Garantias/Contato", "Pontos": calc_exp.fatores_contribuicao.get("contribuicao_garantias_contato", 0)},
                    {"Fator": "Renda Setorial", "Pontos": calc_exp.fatores_contribuicao.get("contribuicao_capacidade_renda", 0)},
                ])
                fig_fat = px.bar(
                    df_fat, x="Pontos", y="Fator", orientation="h",
                    title="<b>Interpretabilidade: Contribuição dos Fatores</b>",
                    color="Pontos", color_continuous_scale="Blues"
                )
                fig_fat.update_layout(height=180, margin=dict(l=10, r=10, t=25, b=10), showlegend=False)
                st.plotly_chart(fig_fat, use_container_width=True)

                if active_model is not None and active_model_name == GerenciadorModelos.MODELO_CAMPEAO_DEFAULT:
                    exp_rf = explicar_predicao_local_rf(active_model, row_dev)
                    st.caption(f"🔎 **Explicação do Modelo (Art. 20 LGPD):** {exp_rf['texto_explicacao_leigo']}")
            except Exception:
                pass
    else:
        st.info("Nenhum devedor encontrado com os critérios de filtro selecionados.")

    # SIMULADOR INDIVIDUAL DE CONTRIBUINTE / DÍVIDA ATIVA (INTERPRETABILIDADE EM TEMPO REAL)
    st.markdown("---")
    with st.expander("🧪 Simulador Individual de Contribuinte / Dívida Ativa (Interpretabilidade em Tempo Real)", expanded=False):
        st.caption("Simule o cálculo de score, a salvaguarda do IPTU Social e a explicação local para um contribuinte:")
        sim_col1, sim_col2, sim_col3 = st.columns(3)
        with sim_col1:
            sim_tributo = st.selectbox("Tributo:", ["IPTU", "ISSQN", "ITBI", "Taxas de Licenciamento"], key="sim_trib")
            sim_tempo = st.slider("Idade da Dívida (Meses em Atraso):", 1, 96, 18, key="sim_tmp")
            sim_renda = st.selectbox("Faixa de Renda:", ["Até 2 SM", "2 a 5 SM", "5 a 10 SM", "Acima de 10 SM"], index=1, key="sim_rnd")
        with sim_col2:
            sim_valor = st.number_input("Valor Total da Dívida (R$):", min_value=100.0, max_value=500000.0, value=4800.0, step=500.0, key="sim_vlr")
            sim_bens = st.radio("Possui Bens Penhoráveis?", ["Sim", "Não"], horizontal=True, key="sim_bns")
            sim_contato = st.radio("Contato Cadastral Atualizado?", ["Sim", "Não"], horizontal=True, key="sim_cnt")
        with sim_col3:
            sim_parc = st.slider("Histórico de Parcelamentos Prévios:", 0, 5, 1, key="sim_prc")
            sim_ajz = st.radio("Execução Fiscal Já Ajuizada?", ["Não", "Sim"], horizontal=True, key="sim_ajz")
            sim_social = st.checkbox("Beneficiário do IPTU Social (Declarado)", value=False, key="sim_soc")
            sim_indet = st.checkbox("Elegibilidade Social Pendente / Indeterminada", value=False, key="sim_indet")

        st.markdown("**Grupos Protegidos do IPTU Social (Exclusão Obrigatória — E3):**")
        sc1, sc2, sc3, sc4 = st.columns(4)
        sim_idoso = sc1.checkbox("Idoso", value=False, key="sim_idoso")
        sim_apos = sc2.checkbox("Aposentado", value=False, key="sim_apos")
        sim_pens = sc3.checkbox("Pensionista", value=False, key="sim_pens")
        sim_pcd = sc4.checkbox("PCD Baixa Renda", value=False, key="sim_pcd")

        if st.button("🚀 Calcular Score com Explicabilidade", type="primary", use_container_width=True):
            pipeline_ind = get_pipeline_inferencia_singleton()
            modelo_sim = (
                active_model_name
                if (active_model_name and active_model_name != "Nenhum modelo ativo" and os.path.exists(os.path.join(MODELS_DIR, active_model_name)))
                else GerenciadorModelos.MODELO_CAMPEAO_DEFAULT
            )
            df_sim_ind = pd.DataFrame([{
                "tributo": sim_tributo,
                "tipo_pessoa": "Pessoa Física (PF)",
                "tempo_inscricao_meses": sim_tempo,
                "valor_principal": sim_valor * 0.8,
                "juros_multas": sim_valor * 0.2,
                "valor_total_divida": sim_valor,
                "quantidade_debitos": 1,
                "historico_parcelamentos": sim_parc,
                "execucao_ajuizada": sim_ajz,
                "possui_bens": sim_bens,
                "contato_atualizado": sim_contato,
                "faixa_renda": sim_renda,
                "regiao": "Plano Diretor Sul",
                "isencao_iptu_social": None if sim_indet else sim_social,
                "idoso": sim_idoso,
                "aposentado": sim_apos,
                "pensionista": sim_pens,
                "pcd_baixa_renda": sim_pcd,
            }])
            df_out_sim, _ = pipeline_ind.executar_inferencia(df_sim_ind, modelo_sim)
            res_row = df_out_sim.iloc[0]

            st.divider()
            r_c1, r_c2, r_c3, r_c4, r_c5 = st.columns(5)
            r_c1.metric("Score de Recuperabilidade", f"{res_row['score_recuperabilidade']:.1f} / 100")
            r_c2.metric("Faixa de Risco", res_row["faixa_recuperabilidade"])
            r_c3.metric("Prob. de Recuperação P(recup)", f"{res_row['probabilidade_recuperacao']*100:.1f}%")
            r_c4.metric("Prob. Inadimplência P(inad)", f"{res_row['probabilidade_inadimplencia']*100:.1f}%")
            r_c5.metric("Elegível à Cobrança?", "Não (Protegido/Pendente)" if not res_row["elegivel_acao_preditiva"] else "Sim")

            st.info(f"👉 **Ação Operacional Recomendada SEFIN:** {res_row['canal_recomendado']} — {res_row['motivo_protecao_social']}")
            if active_model is not None and modelo_sim == GerenciadorModelos.MODELO_CAMPEAO_DEFAULT:
                try:
                    exp_sim = explicar_predicao_local_rf(active_model, df_sim_ind.iloc[0])
                    st.caption(f"🔎 **Explicação do Modelo (Art. 20 LGPD):** {exp_sim['texto_explicacao_leigo']}")
                except Exception:
                    pass


# ======================================================================================
# MÓDULO 2: MAPA DE CALOR DE INADIMPLÊNCIA (VISUALIZAÇÃO ESPACIAL DE PALMAS-TO)
# ======================================================================================

with tab_mapa:
    st.subheader("🗺️ Mapa de Concentração e Calor da Inadimplência Tributária")
    st.caption("Distribuição geoespacial das dívidas ativas pelas quadras e regiões administrativas de Palmas-TO.")

    c_map_ctrl1, c_map_ctrl2, c_map_ctrl3 = st.columns([2, 2, 2])
    
    with c_map_ctrl1:
        tipo_camada = st.selectbox(
            "Modo de Visualização Geoespacial:",
            options=["Mapa de Calor (Heatmap Density)", "Agrupamento Hexagonal 3D (HexagonLayer)", "Dispersão Pontual com Score (Scatterplot)"]
        )
    
    with c_map_ctrl2:
        metrica_peso = st.selectbox(
            "Ponderação do Mapa:",
            options=["Volume Financeiro da Dívida (R$)", "Densidade de Contribuintes Devedores"]
        )

    with c_map_ctrl3:
        faixa_mapa = st.multiselect(
            "Filtrar Faixas no Mapa:",
            options=["Alta", "Média", "Baixa"],
            default=["Alta", "Média", "Baixa"]
        )

    # Filtrar dados para o mapa
    df_geo = df_filtered.dropna(subset=["latitude", "longitude"]).copy()
    if faixa_mapa:
        df_geo = df_geo[df_geo["faixa_recuperabilidade"].isin(faixa_mapa)]

    if len(df_geo) > 0:
        # Ponderação do peso para visualização
        if metrica_peso == "Volume Financeiro da Dívida (R$)":
            df_geo["map_weight"] = df_geo["valor_total_divida"] / df_geo["valor_total_divida"].max()
        else:
            df_geo["map_weight"] = 1.0

        # Centro de Palmas-TO (Praça dos Girassóis e Plano Diretor)
        center_lat = float(df_geo["latitude"].median())
        center_lon = float(df_geo["longitude"].median())

        view_state = pdk.ViewState(
            latitude=center_lat,
            longitude=center_lon,
            zoom=11.2,
            pitch=45 if "Hexagonal" in tipo_camada else 0,
            bearing=0
        )

        layers = []

        if "Heatmap" in tipo_camada:
            heat_layer = pdk.Layer(
                "HeatmapLayer",
                data=df_geo,
                get_position=["longitude", "latitude"],
                get_weight="map_weight",
                radius_pixels=40,
                intensity=1.5,
                threshold=0.08
            )
            layers.append(heat_layer)

        elif "Hexagonal" in tipo_camada:
            hex_layer = pdk.Layer(
                "HexagonLayer",
                data=df_geo,
                get_position=["longitude", "latitude"],
                radius=350,
                elevation_scale=50 if metrica_peso.startswith("Volume") else 25,
                elevation_range=[0, 1500],
                extruded=True,
                coverage=0.88,
                get_fill_color=[240, 100, 0, 180]
            )
            layers.append(hex_layer)

        else: # Scatterplot
            # Atribuição de cores RGB com base na faixa
            def get_rgb(faixa):
                if faixa == "Alta": return [22, 163, 74, 200]
                if faixa == "Média": return [217, 119, 6, 200]
                return [220, 38, 38, 200]

            df_geo["color_rgb"] = df_geo["faixa_recuperabilidade"].apply(get_rgb)

            scatter_layer = pdk.Layer(
                "ScatterplotLayer",
                data=df_geo,
                get_position=["longitude", "latitude"],
                get_color="color_rgb",
                get_radius=120,
                pickable=True
            )
            layers.append(scatter_layer)

        deck = pdk.Deck(
            layers=layers,
            initial_view_state=view_state,
            tooltip={"text": "Contribuinte: {contribuinte}\nBairro: {bairro_setor}\nValor: R$ {valor_total_divida}\nScore: {score_recuperabilidade}"} if "Scatterplot" in tipo_camada else True,
            map_style="light"
        )

        st.pydeck_chart(deck, use_container_width=True)

        # Gráficos Analíticos Territoriais Complementares
        st.markdown("#### 📊 Diagnóstico Territorial da Inadimplência em Palmas-TO")
        col_geo1, col_geo2 = st.columns(2)

        with col_geo1:
            # Volume de Dívida por Região Administrativa
            reg_summary = df_geo.groupby("regiao")["valor_total_divida"].sum().reset_index()
            reg_summary = reg_summary.sort_values(by="valor_total_divida", ascending=True)

            fig_reg = px.bar(
                reg_summary,
                x="valor_total_divida",
                y="regiao",
                orientation="h",
                title="<b>Montante Total Devido por Macro-Região de Palmas</b>",
                labels={"valor_total_divida": "Total em Dívida (R$)", "regiao": "Região"},
                color="valor_total_divida",
                color_continuous_scale="Blues"
            )
            fig_reg.update_layout(showlegend=False, margin=dict(l=20, r=20, t=40, b=20), height=320)
            st.plotly_chart(fig_reg, use_container_width=True)

        with col_geo2:
            # Top 7 Bairros / Setores com Maior Inadimplência
            top_bairros = df_geo.groupby("bairro_setor")["valor_total_divida"].sum().reset_index()
            top_bairros = top_bairros.sort_values(by="valor_total_divida", ascending=False).head(7)

            fig_bairros = px.bar(
                top_bairros,
                x="bairro_setor",
                y="valor_total_divida",
                title="<b>Top 7 Bairros / Setores com Maior Passivo Tributário</b>",
                labels={"valor_total_divida": "Total Devido (R$)", "bairro_setor": "Setor/Bairro"},
                color="valor_total_divida",
                color_continuous_scale="Reds"
            )
            fig_bairros.update_layout(showlegend=False, margin=dict(l=20, r=20, t=40, b=20), height=320)
            st.plotly_chart(fig_bairros, use_container_width=True)
            
    else:
        st.warning("Nenhum dado georreferenciado disponível com os filtros aplicados.")


# ======================================================================================
# MÓDULO 3: PROJEÇÃO DE ARRECADAÇÃO POTENCIAL (SIMULADOR FINANCEIRO INTERATIVO)
# ======================================================================================

with tab_simulador:
    st.subheader("💰 Simulador Financeiro de Arrecadação e Recuperação de Ativos")
    st.caption("Projeção dinâmica do montante financeiro recuperável a partir de estratégias operacionais focalizadas nos grupos de maior score.")

    st.markdown(
        """
        O simulador estima a receita recuperável considerando as probabilidades da IA e o esforço de cobrança 
        por faixa de risco, incluindo o impacto de políticas públicas fiscais (como o **Programa REFIS Palmas**).
        """
    )

    col_sim_ctrl1, col_sim_ctrl2 = st.columns(2)

    with col_sim_ctrl1:
        st.markdown("#### 🎯 Parâmetros de Efetividade Operacional por Faixa")
        taxa_alta = st.slider(
            "Efetividade de Cobrança - Faixa ALTA (%):",
            min_value=10, max_value=95, value=75, step=5,
            help="Taxa esperada de conversão com canais digitais amigáveis (WhatsApp, Pix, Notificação DDA)"
        ) / 100.0

        taxa_media = st.slider(
            "Efetividade de Cobrança - Faixa MÉDIA (%):",
            min_value=5, max_value=70, value=35, step=5,
            help="Taxa esperada de conversão com protesto notarial e cobrança administrativa intensiva"
        ) / 100.0

        taxa_baixa = st.slider(
            "Efetividade de Cobrança - Faixa BAIXA (%):",
            min_value=1, max_value=30, value=8, step=1,
            help="Taxa esperada com execução fiscal, bloqueio judicial e leilões de bens"
        ) / 100.0

    with col_sim_ctrl2:
        st.markdown("#### 🏛️ Parâmetros da Política Fiscal (REFIS Palmas)")
        desconto_juros_multas = st.slider(
            "Desconto em Juros e Multas para Liquidação (%):",
            min_value=0, max_value=90, value=40, step=5,
            help="Percentual concedido na campanha de regularização municipal sobre os encargos moratórios"
        ) / 100.0

        adesao_refis_faixa_alta = st.slider(
            "Adesão Esperada à Campanha de Regularização (%):",
            min_value=10, max_value=100, value=65, step=5,
            help="Percentual de devedores que aceitam negociar com o benefício de desconto nos encargos"
        ) / 100.0

    # CÁLCULOS DINÂMICOS DO SIMULADOR
    # Separação por faixas
    df_sim_alta = df_filtered[df_filtered["faixa_recuperabilidade"] == "Alta"]
    df_sim_media = df_filtered[df_filtered["faixa_recuperabilidade"] == "Média"]
    df_sim_baixa = df_filtered[df_filtered["faixa_recuperabilidade"] == "Baixa"]

    # Valores brutos
    v_alta_total = df_sim_alta["valor_total_divida"].sum()
    v_alta_juros = df_sim_alta["juros_multas"].sum() if "juros_multas" in df_sim_alta.columns else v_alta_total * 0.25

    v_media_total = df_sim_media["valor_total_divida"].sum()
    v_media_juros = df_sim_media["juros_multas"].sum() if "juros_multas" in df_sim_media.columns else v_media_total * 0.30

    v_baixa_total = df_sim_baixa["valor_total_divida"].sum()
    v_baixa_juros = df_sim_baixa["juros_multas"].sum() if "juros_multas" in df_sim_baixa.columns else v_baixa_total * 0.35

    # Aplicação dos descontos de juros/multas
    v_alta_liquido = v_alta_total - (v_alta_juros * desconto_juros_multas * adesao_refis_faixa_alta)
    v_media_liquido = v_media_total - (v_media_juros * desconto_juros_multas * (adesao_refis_faixa_alta * 0.7))
    v_baixa_liquido = v_baixa_total - (v_baixa_juros * desconto_juros_multas * (adesao_refis_faixa_alta * 0.4))

    # Projeção Realista
    recup_alta_realista = v_alta_liquido * taxa_alta
    recup_media_realista = v_media_liquido * taxa_media
    recup_baixa_realista = v_baixa_liquido * taxa_baixa
    total_recup_realista = recup_alta_realista + recup_media_realista + recup_baixa_realista

    # Cenário Conservador (-20% de eficiência)
    total_recup_conservador = total_recup_realista * 0.80

    # Cenário Otimista (+25% de eficiência)
    total_recup_otimista = min(total_recup_realista * 1.25, total_divida)

    # Renúncia Fiscal estimada concedida no REFIS
    renuncia_fiscal = (
        (v_alta_juros * desconto_juros_multas * adesao_refis_faixa_alta) +
        (v_media_juros * desconto_juros_multas * (adesao_refis_faixa_alta * 0.7)) +
        (v_baixa_juros * desconto_juros_multas * (adesao_refis_faixa_alta * 0.4))
    )

    st.markdown("---")
    st.markdown("### 📈 Projeção do Montante Recuperável aos Cofres Municipais")

    col_sim_res1, col_sim_res2, col_sim_res3, col_sim_res4 = st.columns(4)
    
    with col_sim_res1:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-top: 4px solid #64748b;">
                <div class="kpi-label">Cenário Conservador</div>
                <div class="kpi-value" style="color: #475569;">R$ {total_recup_conservador:,.2f}</div>
                <div class="kpi-sub" style="color: #64748b;">-20% de aderência</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_sim_res2:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-top: 4px solid #0284c7;">
                <div class="kpi-label">Cenário Realista (Alvo)</div>
                <div class="kpi-value" style="color: #0369a1;">R$ {total_recup_realista:,.2f}</div>
                <div class="kpi-sub" style="color: #0284c7;">Meta operacional Sefin</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_sim_res3:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-top: 4px solid #16a34a;">
                <div class="kpi-label">Cenário Otimista</div>
                <div class="kpi-value" style="color: #15803d;">R$ {total_recup_otimista:,.2f}</div>
                <div class="kpi-sub" style="color: #15803d;">+25% com força-tarefa</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_sim_res4:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-top: 4px solid #f59e0b;">
                <div class="kpi-label">Renúncia Est. (Desconto)</div>
                <div class="kpi-value" style="color: #b45309;">R$ {renuncia_fiscal:,.2f}</div>
                <div class="kpi-sub" style="color: #b45309;">Adesão REFIS Palmas</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Gráficos Financeiros de Visualização
    col_gf1, col_gf2 = st.columns(2)

    with col_gf1:
        # Gráfico de Barras: Comparativo de Potencial por Faixa
        df_faixas_comp = pd.DataFrame({
            "Faixa de Risco": ["Alta Recuperabilidade", "Média Recuperabilidade", "Baixa Recuperabilidade"],
            "Dívida Total (R$)": [v_alta_total, v_media_total, v_baixa_total],
            "Projeção Recuperável (R$)": [recup_alta_realista, recup_media_realista, recup_baixa_realista]
        })

        fig_bar_comp = go.Figure(data=[
            go.Bar(name='Estoque da Dívida (R$)', x=df_faixas_comp["Faixa de Risco"], y=df_faixas_comp["Dívida Total (R$)"], marker_color='#cbd5e1'),
            go.Bar(name='Recuperável Realista (R$)', x=df_faixas_comp["Faixa de Risco"], y=df_faixas_comp["Projeção Recuperável (R$)"], marker_color='#0284c7')
        ])
        fig_bar_comp.update_layout(
            title="<b>Estoque em Dívida Ativa vs. Potencial de Recuperação por Faixa</b>",
            barmode='group',
            margin=dict(l=20, r=20, t=40, b=20),
            height=340,
            yaxis_tickformat="R$ "
        )
        st.plotly_chart(fig_bar_comp, use_container_width=True)

    with col_gf2:
        # Curva de Sensibilidade: Arrecadação vs Desconto REFIS
        descontos_teste = np.linspace(0.0, 0.9, 10)
        arrec_sensibilidade = []
        for d in descontos_teste:
            val = (
                (v_alta_total - (v_alta_juros * d * adesao_refis_faixa_alta)) * taxa_alta +
                (v_media_total - (v_media_juros * d * (adesao_refis_faixa_alta * 0.7))) * taxa_media +
                (v_baixa_total - (v_baixa_juros * d * (adesao_refis_faixa_alta * 0.4))) * taxa_baixa
            )
            arrec_sensibilidade.append(val)

        fig_sens = px.line(
            x=descontos_teste * 100,
            y=arrec_sensibilidade,
            markers=True,
            title="<b>Curva de Sensibilidade: Arrecadação Líquida x Desconto REFIS</b>",
            labels={"x": "% Desconto em Encargos (REFIS)", "y": "Arrecadação Projetada (R$)"}
        )
        fig_sens.update_traces(line_color="#0d9488", line_width=3)
        fig_sens.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=340)
        st.plotly_chart(fig_sens, use_container_width=True)

    st.markdown("---")
    df_sim_export = pd.DataFrame(
        [
            {
                "cenario": "Conservador (-20%)",
                "arrecadacao_projetada_rs": round(float(total_recup_conservador), 2),
                "desconto_juros_multas_pct": round(desconto_juros_multas * 100, 1),
                "adesao_refis_pct": round(adesao_refis_faixa_alta * 100, 1),
                "renuncia_fiscal_estimada_rs": round(float(renuncia_fiscal), 2),
            },
            {
                "cenario": "Realista (Alvo)",
                "arrecadacao_projetada_rs": round(float(total_recup_realista), 2),
                "desconto_juros_multas_pct": round(desconto_juros_multas * 100, 1),
                "adesao_refis_pct": round(adesao_refis_faixa_alta * 100, 1),
                "renuncia_fiscal_estimada_rs": round(float(renuncia_fiscal), 2),
            },
            {
                "cenario": "Otimista (+25%)",
                "arrecadacao_projetada_rs": round(float(total_recup_otimista), 2),
                "desconto_juros_multas_pct": round(desconto_juros_multas * 100, 1),
                "adesao_refis_pct": round(adesao_refis_faixa_alta * 100, 1),
                "renuncia_fiscal_estimada_rs": round(float(renuncia_fiscal), 2),
            },
        ]
    )
    st.download_button(
        label="📥 Exportar Resumo da Simulação REFIS (CSV — RF09)",
        data=df_sim_export.to_csv(index=False, sep=";").encode("utf-8-sig"),
        file_name="sefin_palmas_simulacao_refis.csv",
        mime="text/csv",
        on_click=lambda: registrar_evento_auditoria("EXPORTACAO_SIMULACAO", "Exportação CSV dos cenários REFIS."),
    )


# ======================================================================================
# MÓDULO 4: GOVERNANÇA, FAIRNESS, EXPLICAÇÃO & AUDITORIA (SPRINTS 4 E 5)
# ======================================================================================

with tab_governanca:
    st.subheader("🛡️ Governança de IA, Fairness, Explicabilidade e Conformidade LGPD")
    st.caption("Consolidação da Sprint 4 (Metodologia Preditiva) e Sprint 5 (Model Card, RIA, Fairness, Art. 20 LGPD e IPTU Social).")

    st.markdown(
        """
        O **SITRIB** opera estritamente como **instrumento de apoio à decisão administrativa** da SEFIN Palmas-TO —
        não constitui comprovação de fraude nem de intenção de inadimplir. Toda documentação formal de governança
        encontra-se publicada em [`docs/MODEL_CARD.md`](docs/MODEL_CARD.md) e [`docs/RIA.md`](docs/RIA.md).
        """
    )

    # 1. Metodologia Anti-Leakage (Split Temporal)
    st.markdown("#### ⏳ 1. Metodologia de Partição Temporal (*Anti-Data Leakage*)")
    st.info(
        """
        **Partição Temporal Rigorosa (Sprint 4 — E1):**  
        Os dados sintéticos calibrados (`data/divida_ativa_palmas.csv`, n = 2.500) foram divididos cronologicamente para evitar vazamento temporal:
        - **Treinamento (Exercícios até 2022, n = 1.631):** Ajuste dos algoritmos.
        - **Validação Temporal (Exercício 2023, n = 510):** Reserva de validação temporal (sem tunagem automatizada adicional em `train_models.py`).
        - **Teste Temporal Fora da Amostra (Exercício 2024, n = 359):** Avaliação em base sintética fora da amostra (não validado ainda em ambiente real de produção).
        """
    )

    # 2. Comparativo de Modelos (Baselines vs Random Forest / XGBoost)
    st.markdown("#### 📊 2. Tabela Comparativa de Desempenho no Teste Temporal (E2 & E3)")
    metrics_data = load_metrics_audit()
    
    if metrics_data:
        comp_rows = []
        for model_name, m in metrics_data.items():
            comp_rows.append({
                "Modelo": model_name,
                "Acurácia": f"{m.get('acuracia', 0)*100:.2f}%",
                "Precisão": f"{m.get('precisao', 0)*100:.2f}%",
                "Recall (Sensibilidade)": f"{m.get('recall', 0)*100:.2f}%",
                "F1-Score": f"{m.get('f1_score', 0)*100:.2f}%",
                "ROC-AUC": f"{m.get('roc_auc', 0):.4f}"
            })
        st.table(pd.DataFrame(comp_rows))

        # Matriz de Confusão Interativa
        st.markdown("#### 🎯 Matriz de Confusão no Conjunto de Teste")
        cm_cols = st.columns(len(metrics_data))
        for idx, (model_name, m) in enumerate(metrics_data.items()):
            if "matriz_confusao" in m:
                cm = np.array(m["matriz_confusao"])
                fig_cm = px.imshow(
                    cm,
                    text_auto=True,
                    color_continuous_scale="Blues",
                    labels=dict(x="Predito pela IA", y="Real Histórico", color="Ocorrências"),
                    x=["Não Recuperado", "Recuperado"],
                    y=["Não Recuperado", "Recuperado"],
                    title=f"<b>{model_name}</b>"
                )
                fig_cm.update_layout(height=260, margin=dict(l=10, r=10, t=35, b=10))
                with cm_cols[idx]:
                    st.plotly_chart(fig_cm, use_container_width=True)
    else:
        st.warning("Métricas de auditoria não encontradas em `models/model_metrics.json`. Execute `models/train_models.py` para gerar.")

    # 2.1 Metodologia do Scoring de Recuperabilidade & Pipeline (Eixos 1 e 2 - Hyag)
    st.markdown("#### 🎯 2.1 Metodologia do Score de Recuperabilidade & Pipeline de Inferência (Eixos 1 e 2)")
    st.markdown(
        r"""
        O sistema adota um modelo complementar de **Scoring de Recuperabilidade** matematicamente formulado 
        para converter predições estatísticas e atributos materiais da dívida ativa em faixas operacionais 
        compreensíveis para os analistas tributários da SEFIN Palmas:

        - **Diferenciação Semântica Rigorosa:**
          - $P(\text{inadimplência})$: Probabilidade de persistência no não pagamento do tributo.
          - $P(\text{recuperação}) = 1 - P(\text{inadimplência})$: Propensão estatística de quitação estimada pelo comitê de árvores/modelos preditivos.
          - **Score de Recuperabilidade ($S \in [0, 100]$):** Indicador composto ponderando propensão estatística ($50\%$) e atributos materiais ($50\%$) — antiguidade (Art. 174 CTN), faixa de valor, garantias/bens penhoráveis e renda média setorial (Censo IBGE).
        - **Faixas Operacionais de Priorização Fazendária:**
          - **Alta Recuperabilidade ($S \ge 68.0$):** Canal digital de baixo custo (WhatsApp/E-mail/DDA); alta resposta em até 90 dias.
          - **Média Recuperabilidade ($42.0 \le S < 68.0$):** Notificação postal, protesto cartorário e incentivo de regularização (REFIS Palmas).
          - **Baixa Recuperabilidade ($S < 42.0$):** Débitos antigos, litigiosos ou sem patrimônio localizado; triagem jurídica e averiguação patrimonial.
        - **Proteção Social Obrigatória (IPTU Social):** Contribuintes em vulnerabilidade socioeconômica extrema recebem bloqueio automático de cobrança coercitiva e encaminhamento social.
        """
    )

    # 3. Auditoria de Justiça Algorítmica (Fairness) e Explicabilidade (Sprint 5)
    st.markdown("#### ⚖️ 3. Auditoria de Fairness (Sprint 5 — RIA Seção 2)")
    fairness_audit = load_fairness_audit()
    if fairness_audit:
        f_teste = fairness_audit.get("fairness_teste_2024", {})
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            st.markdown("**Por Faixa de Renda (Teste Temporal 2024, n = 359)**")
            renda_rows = f_teste.get("faixa_renda", {}).get("grupos", [])
            if renda_rows:
                st.dataframe(pd.DataFrame(renda_rows)[
                    ["grupo", "n_registros", "n_positivos_reais", "paridade_demografica", "igualdade_oportunidade_tpr", "acuracia", "roc_auc"]
                ], use_container_width=True, hide_index=True)
        with col_f2:
            st.markdown("**Por Região Administrativa (Teste Temporal 2024, n = 359)**")
            reg_rows = f_teste.get("regiao", {}).get("grupos", [])
            if reg_rows:
                st.dataframe(pd.DataFrame(reg_rows)[
                    ["grupo", "n_registros", "n_positivos_reais", "paridade_demografica", "igualdade_oportunidade_tpr", "acuracia", "roc_auc"]
                ], use_container_width=True, hide_index=True)

        disp_dp = f_teste.get("faixa_renda", {}).get("disparidade_paridade_demografica", {})
        disp_eo = f_teste.get("faixa_renda", {}).get("disparidade_igualdade_oportunidade", {})
        if disp_dp.get("avaliavel") and disp_eo.get("avaliavel"):
            st.warning(
                f"⚠️ **Disparidade Socioeconômica Detectada (Random Forest, Teste 2024):** "
                f"Paridade Demográfica varia de **{disp_dp['valor_menor']:.1%}** ({disp_dp['grupo_menor']}) a "
                f"**{disp_dp['valor_maior']:.1%}** ({disp_dp['grupo_maior']}) (diferença de {disp_dp['diferenca_absoluta']*100:.2f} p.p.). "
                f"Igualdade de Oportunidade (TPR) varia de **{disp_eo['valor_menor']:.1%}** a **{disp_eo['valor_maior']:.1%}** "
                f"(diferença de {disp_eo['diferenca_absoluta']*100:.2f} p.p.). Consulte `docs/RIA.md` para análise completa e plano de mitigação."
            )

        st.markdown("**Importância Global de Atributos (Permutation Importance no Teste 2024)**")
        perm_rows = fairness_audit.get("explicabilidade_global", {}).get("permutation_importance_teste", [])
        if perm_rows:
            df_perm = pd.DataFrame(perm_rows).head(10)
            fig_perm = px.bar(
                df_perm,
                x="importancia_media_permutacao",
                y="atributo",
                orientation="h",
                title="<b>Top 10 Atributos por Permutation Importance (ROC-AUC)</b>",
                color="importancia_media_permutacao",
                color_continuous_scale="Teal",
            )
            fig_perm.update_layout(height=300, yaxis=dict(autorange="reversed"), margin=dict(l=10, r=10, t=35, b=10), showlegend=False)
            st.plotly_chart(fig_perm, use_container_width=True)
    else:
        st.info("Execute `python -m src.auditoria.fairness_explicabilidade` para gerar `docs/auditoria_fairness_resultados.json`.")

    # 4. Conformidade LGPD e Proteção Social
    st.markdown("#### 🔒 4. Conformidade Ética, LGPD e Proteção Formal ao IPTU Social (E3)")
    st.markdown(
        """
        - **Anonimização & Minimização:** Nenhum dado pessoal não anonimizado de munícipes é armazenado ou trafegado na camada web.
        - **Camada Sintética Homologada:** A base individual utilizada para testes e homologação (`data/divida_ativa_palmas.csv`) possui natureza estritamente sintética e calibrada com as estatísticas agregadas de Palmas-TO.
        - **Exclusão Formal (IPTU Social):** Idosos, aposentados, pensionistas e pessoas com deficiência de baixa renda confirmados — bem como registros com elegibilidade indeterminada (fail-closed) — são bloqueados no motor de scoring (`src/scoring/protecao_social.py`), na fila `FilaCobrancaHeap`, no pipeline (`src/pipeline/carregamento_inferencia.py`) e nas exportações CSV.
        - **Documentos de Governança:** Consulte [`docs/MODEL_CARD.md`](docs/MODEL_CARD.md) e [`docs/RIA.md`](docs/RIA.md).
        """
    )

    # 5. Política de Cookies (LGPD) e Termos de Uso
    st.markdown("#### 🍪 5. Política de Cookies (LGPD) e Termos de Uso")
    consent_gov = st.session_state.get("lgpd_consent", {})
    c_ck1, c_ck2, c_ck3 = st.columns([1.5, 1.5, 1.2])
    c_ck1.info(
        f"**Status de Cookies (LGPD):** Necessários: `Ativo` | "
        f"Preferências: `{'Aceito' if consent_gov.get('preferencias') else 'Recusado'}` | "
        f"Estatísticas anônimas: `{'Aceito' if consent_gov.get('estatisticas') else 'Recusado'}`"
    )
    if c_ck2.button("⚙️ Alterar Preferências de Cookies", use_container_width=True, key="gov_btn_cookies"):
        abrir_modal_cookies()
    if c_ck3.button(f"📜 Abrir Termos de Uso (v{TERMOS_VERSAO})", use_container_width=True, key="gov_btn_termos"):
        abrir_modal_termos()

    st.table(pd.DataFrame(COOKIE_POLICY_ROWS))
    st.caption(
        "Não utilizamos cookies de publicidade nem rastreamento entre sites. "
        "Nenhum cookie armazena CPF, nome, endereço ou outro dado pessoal de contribuinte."
    )

    with st.expander("⚙️ Configurar Preferências de Cookies diretamente nesta aba", expanded=False):
        st.toggle("Cookies estritamente necessários", value=True, disabled=True, key="gov_ck_nec")
        gov_pref = st.toggle(
            "Cookies de Preferências",
            value=bool(consent_gov.get("preferencias", False)),
            key="gov_ck_pref",
        )
        gov_stat = st.toggle(
            "Estatísticas Anônimas de Uso",
            value=bool(consent_gov.get("estatisticas", False)),
            key="gov_ck_stat",
        )
        if st.button("💾 Salvar Preferências de Cookies", key="gov_ck_save"):
            _salvar_consentimento_lgpd(gov_pref, gov_stat, origem="aba_governanca")
            st.rerun()

    if consent_gov.get("estatisticas"):
        stats_anon = st.session_state.get("lgpd_stats_anonimas", {})
        st.caption(
            f"📊 **Estatística anônima da sessão (opt-in ativo):** "
            f"{stats_anon.get('acoes_registradas', 0)} interação(ões) auditável(is) registrada(s) nesta sessão."
        )

    with st.expander(f"📜 Ler Termos de Uso Completos (Versão {TERMOS_VERSAO} — Atualizado em {TERMOS_DATA_ATUALIZACAO})", expanded=False):
        for titulo, texto in TERMOS_DE_USO_CLAUSULAS:
            st.markdown(f"**{titulo}.** {texto}")

    # 6. Rastreabilidade da Equipe
    st.markdown("---")
    st.caption(
        """
        **Equipe Executora (Sprints 1 a 5):** Hyago Queiroz, Ludmylla Teixeira, Maiara Xerente, Sofia Barros e Vitória Alves  
        **Coordenação (Eixo II — BIINAR):** Prof. Dr. David Nadler Prata  
        Universidade Federal do Tocantins (UFT) • Bacharelado Interdisciplinar em Inteligência Artificial (BIINAR)
        """
    )


# ======================================================================================
# MÓDULO 5: PROTÓTIPOS COMPLEMENTARES (RF03–RF10 EM DESENVOLVIMENTO)
# ======================================================================================

with tab_prototipos:
    st.subheader("🚧 Módulos Complementares (Protótipo com Dados Sintéticos / Mockados)")
    st.info(
        "📌 **Escopo de Apresentação:** Por hora, o painel opera exclusivamente com **dados sintetizados / mockados** "
        "(sem ingestão ativa de APIs externas). Os módulos abaixo simulam os requisitos funcionais "
        "(`RF03`, `RF04`, `RF07`, `RF08` e `RF10`) para demonstrar o fluxo completo do SITRIB — a versão definitiva para produção encontra-se **Em Desenvolvimento**."
    )

    sub_rf03, sub_rf07, sub_rf08, sub_rf10 = st.tabs([
        "🔍 Cruzamento & Alertas (RF03/RF04)",
        "📄 Notificação Fiscal (RF07)",
        "👤 Portal do Cidadão (RF08)",
        "🧾 Trilha de Auditoria (RF10)",
    ])

    with sub_rf03:
        st.markdown("#### 🔍 Cruzamento Fiscal & Gestão de Alertas de Inconsistência <span class='proto-badge'>Dados Simulados / Em Desenvolvimento</span>", unsafe_allow_html=True)
        st.caption("Simulação de confronto entre faturamento declarado de ISS, emissão de NFS-e e sinais patrimoniais (RF03 e RF04).")

        if "alertas_mock" not in st.session_state:
            st.session_state["alertas_mock"] = [
                {"id_alerta": "ALT-2026-001", "documento": "12.345.678/****-**", "tipologia": "Divergência ISS x NFS-e (+18,4%)", "valor_estimado": 15400.00, "criticidade": "Alta", "status": "Pendente", "justificativa": ""},
                {"id_alerta": "ALT-2026-002", "documento": "***.***.482-**", "tipologia": "Subavaliação de ITBI em transmissão", "valor_estimado": 8900.00, "criticidade": "Média", "status": "Em Apuração", "justificativa": "Aguardando laudo comparativo de quadra."},
                {"id_alerta": "ALT-2026-003", "documento": "98.765.432/****-**", "tipologia": "Divergência cadastral de área edificada", "valor_estimado": 3100.00, "criticidade": "Baixa", "status": "Pendente", "justificativa": ""},
            ]

        df_alertas = pd.DataFrame(st.session_state["alertas_mock"])
        st.dataframe(df_alertas, use_container_width=True, hide_index=True)

        c_a1, c_a2, c_a3 = st.columns([1.2, 1.2, 2.0])
        alerta_sel = c_a1.selectbox("Selecionar Alerta:", [a["id_alerta"] for a in st.session_state["alertas_mock"]])
        novo_status = c_a2.selectbox("Novo Status:", ["Pendente", "Em Apuração", "Procedente", "Descartado"])
        justificativa = c_a3.text_input("Justificativa (obrigatória para Procedente/Descartado):")

        if st.button("💾 Atualizar Status do Alerta", key="btn_update_alerta"):
            if novo_status in {"Procedente", "Descartado"} and not justificativa.strip():
                st.error("Informe uma justificativa textual para encerrar o alerta como Procedente ou Descartado.")
            else:
                for item in st.session_state["alertas_mock"]:
                    if item["id_alerta"] == alerta_sel:
                        item["status"] = novo_status
                        if justificativa.strip():
                            item["justificativa"] = justificativa.strip()
                registrar_evento_auditoria("ATUALIZACAO_ALERTA", f"{alerta_sel} alterado para '{novo_status}'.")
                st.success(f"Alerta {alerta_sel} atualizado para '{novo_status}' (em sessão).")
                st.rerun()

    with sub_rf07:
        st.markdown("#### 📄 Emissão de Minuta de Notificação Fiscal <span class='proto-badge'>Protótipo Simulado / PDF em Desenvolvimento</span>", unsafe_allow_html=True)
        st.caption("Gera prévia simulada de intimação administrativa respeitando rigorosamente a trava de proteção do IPTU Social.")

        if len(df_filtered) > 0:
            opcoes_notif = df_filtered["id_devedor"].head(50).tolist()
            id_notif = st.selectbox("Selecione o registro da base atual:", opcoes_notif, key="sel_notif_rf07")
            reg_n = df_filtered[df_filtered["id_devedor"] == id_notif].iloc[0]
            elegivel_n = bool(reg_n.get("elegivel_acao_preditiva", False))
            status_soc_n = str(reg_n.get("status_protecao_social", "PENDENTE_VERIFICACAO"))

            if not elegivel_n:
                st.warning(
                    f"🛡️ **Emissão Bloqueada pela Salvaguarda Social (Fail-Closed):** "
                    f"O registro `{id_notif}` está com status `{status_soc_n}` e não pode receber notificação preditiva de cobrança."
                )
            else:
                chave_auth = hashlib.sha256(f"{id_notif}-{reg_n.get('numero_cda', '')}".encode()).hexdigest()[:16].upper()
                minuta_txt = (
                    "PREFEITURA MUNICIPAL DE PALMAS - TO\n"
                    "SECRETARIA MUNICIPAL DE FINANCAS (SEFIN) - PROTOTIPO RF07\n"
                    "==========================================================\n"
                    f"Processo Fiscal Simulado: PROC-{id_notif}\n"
                    f"Contribuinte (Anonimizado): {reg_n.get('contribuinte', 'N/A')}\n"
                    f"Documento: {reg_n.get('documento_mascarado', 'N/A')}\n"
                    f"CDA: {reg_n.get('numero_cda', 'N/A')} | Tributo: {reg_n.get('tributo', 'N/A')}\n"
                    f"Valor Consolidado: R$ {reg_n.get('valor_total_divida', 0):,.2f}\n"
                    f"Canal Sugerido: {reg_n.get('canal_recomendado', 'Administrativo')}\n"
                    f"Chave de Autenticacao (Simulada): {chave_auth}\n"
                    "AVISO: Minuta simulada para apresentacao academica. Emissao em PDF oficial com QR Code em desenvolvimento.\n"
                )
                st.code(minuta_txt, language="text")
                st.download_button(
                    "📥 Baixar Minuta Simulada (.txt)",
                    data=minuta_txt.encode("utf-8"),
                    file_name=f"minuta_simulada_{id_notif}.txt",
                    mime="text/plain",
                    on_click=lambda: registrar_evento_auditoria("MINUTA_NOTIFICACAO", f"Minuta simulada gerada para {id_notif}."),
                )
        else:
            st.info("Ajuste os filtros laterais para selecionar um registro.")

    with sub_rf08:
        st.markdown("#### 👤 Portal de Autoconsulta e Regularização do Cidadão <span class='proto-badge'>Protótipo Simulado / Em Desenvolvimento</span>", unsafe_allow_html=True)
        st.caption("Simulação do autoatendimento para consulta de tributos, geração de guia DAM/PIX ilustrativa e pedido de revisão cadastral.")

        if len(df_raw) > 0:
            id_cid = st.selectbox("Simular contribuinte logado no portal:", df_raw["id_devedor"].head(30).tolist(), key="sel_cid_rf08")
            reg_c = df_raw[df_raw["id_devedor"] == id_cid].iloc[0]

            cc1, cc2 = st.columns(2)
            with cc1:
                st.markdown(f"**Contribuinte:** {reg_c.get('contribuinte', 'N/A')} (`{reg_c.get('documento_mascarado', 'N/A')}`)")
                st.markdown(f"**CDA:** `{reg_c.get('numero_cda', 'N/A')}` • **Tributo:** {reg_c.get('tributo', 'N/A')}")
                st.markdown(f"**Valor Atualizado:** R$ {reg_c.get('valor_total_divida', 0):,.2f}")
                if st.button("💳 Gerar Guia DAM + PIX Copia e Cola (Simulado)", key="btn_dam_mock"):
                    pix_sim = f"00020126580014BR.GOV.BCB.PIX0136SEFIN-PALMAS-DEMO-{id_cid}5204000053039865406{reg_c.get('valor_total_divida', 0):.2f}5802BR5912SEFIN PALMAS6006PALMAS6304DEMO"
                    registrar_evento_auditoria("EMISSAO_DAM_SIMULADO", f"Guia DAM/PIX simulada gerada para {id_cid}.")
                    st.success("Guia DAM gerada (ilustrativa — sem validade bancária):")
                    st.code(pix_sim, language="text")

            with cc2:
                with st.form("form_contestacao_mock"):
                    motivo = st.selectbox("Solicitar Revisão / Contestação:", ["Solicitar Isenção IPTU Social", "Divergência de Área / Cadastro", "Comprovante de Pagamento Anterior"])
                    obs_cid = st.text_area("Observações do munícipe:", placeholder="Descreva sua solicitação...")
                    enviar_prot = st.form_submit_button("📨 Abrir Protocolo de Revisão (Simulado)")
                if enviar_prot:
                    proto_num = f"PROT-PMW-{datetime.now().strftime('%H%M%S')}"
                    registrar_evento_auditoria("ABERTURA_PROTOCOLO_CIDADAO", f"{proto_num} ({motivo}) para {id_cid}.")
                    st.success(f"Protocolo **{proto_num}** registrado em sessão! *(Fluxo definitivo em desenvolvimento.)*")

    with sub_rf10:
        st.markdown("#### 🧾 Trilha de Auditoria e Logs LGPD <span class='proto-badge'>Sessão Atual / Banco Imutável em Desenvolvimento</span>", unsafe_allow_html=True)
        st.caption("Registra as ações executadas nesta sessão com usuário, perfil, timestamp ISO-8601 e IP simulado.")
        logs = st.session_state.get("audit_logs", [])
        if logs:
            st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)
        else:
            st.info("Nenhum evento registrado ainda nesta sessão.")


# ======================================================================================
# RODAPÉ INFORMATIVO
# ======================================================================================

st.markdown("<br><hr>", unsafe_allow_html=True)
f_col1, f_col2, f_col3 = st.columns([2.6, 1.2, 1.2])
with f_col1:
    st.markdown(
        f"""
        <div style="color: #64748b; font-size: 0.82rem; padding: 6px 0;">
            SEFIN Palmas — Secretaria Municipal de Finanças de Palmas (TO) & UFT BIINAR &copy; 2026 •
            Termos de Uso <strong>v{TERMOS_VERSAO}</strong> ({TERMOS_DATA_ATUALIZACAO}) • Conformidade LGPD (Lei nº 13.709/2018)
        </div>
        """,
        unsafe_allow_html=True,
    )
with f_col2:
    if st.button("🍪 Gerenciar Cookies (LGPD)", use_container_width=True, key="ftr_btn_cookies"):
        abrir_modal_cookies()
with f_col3:
    if st.button(f"📜 Termos de Uso (v{TERMOS_VERSAO})", use_container_width=True, key="ftr_btn_termos"):
        abrir_modal_termos()
