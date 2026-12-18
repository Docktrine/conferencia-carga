import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import io
import os
import base64
import unicodedata
import re
import math
import time
import hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from streamlit_gsheets import GSheetsConnection
from PIL import Image
import requests

_DIR_APP = os.path.dirname(os.path.abspath(__file__))
_CANDIDATOS_LOGO = ["logo_grano.png", "logo_grano.jpg", "logo_grano.jpeg"]
ARQUIVO_LOGO = next((os.path.join(_DIR_APP, f) for f in _CANDIDATOS_LOGO if os.path.exists(os.path.join(_DIR_APP, f))), None)
_ICON_PAGINA = Image.open(ARQUIVO_LOGO) if ARQUIVO_LOGO else "📦"

st.set_page_config(
    page_title="WMS Grano — Inteligência Logística",
    page_icon=_ICON_PAGINA,
    layout="wide"
)

st.markdown(
    """
    <style>
    div[data-testid="stStatusWidget"] {
        display: none !important;
    }
    /* === LOADER EXECUTIVO GRANO (G + ANEL GIRANDO) === */
    @keyframes giroAnelGrano {
        0% { transform: translate(-50%, -50%) rotate(0deg); }
        100% { transform: translate(-50%, -50%) rotate(360deg); }
    }
    div[data-testid="stAppViewContainer"][aria-busy="true"]::before,
    .stApp[data-test-script-state="running"]::before {
        content: "";
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 58px;
        height: 58px;
        background-color: transparent;
        border-radius: 50%;
        box-shadow: 0 0 0 9999px rgba(201, 197, 186, 0.42);
        z-index: 999990;
        pointer-events: none;
    }
    div[data-testid="stAppViewContainer"][aria-busy="true"]::after,
    .stApp[data-test-script-state="running"]::after {
        content: "";
        position: fixed;
        top: 50%;
        left: 50%;
        width: 68px;
        height: 68px;
        border-radius: 50%;
        border: 3.5px solid rgba(27, 94, 32, 0.18);
        border-top-color: #1B5E20;
        border-right-color: #4CAF50;
        animation: giroAnelGrano 0.75s linear infinite;
        z-index: 999991;
        pointer-events: none;
    }
    
    div[data-testid="InputInstructions"] {
        font-size: 0 !important;
    }
    div[data-testid="InputInstructions"]::after {
        content: "Press Enter";
        font-size: 0.75rem !important;
        color: rgba(28, 36, 30, 0.55);
    }
    div[data-testid="stVerticalBlockBorderWrapper"],
    div[data-testid="stExpander"] {
        border-color: rgba(27, 94, 32, 0.45) !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        border-color: rgba(27, 94, 32, 0.4) !important;
    }
    div[data-baseweb="input"] > div:focus-within,
    div[data-baseweb="select"] > div:focus-within {
        border-color: #1B5E20 !important;
        box-shadow: 0 0 0 1px #1B5E20 !important;
    }

    /* === PAINEL LATERAL ESCURO === */
    section[data-testid="stSidebar"] {
        background-color: #141A16 !important;
        border-right: 2px solid #1B5E20 !important;
    }
    section[data-testid="stSidebar"] * {
        color: #E6E1D6 !important;
    }
    /* Cartão do Usuário Logado */
    section[data-testid="stSidebar"] div[data-testid="stAlert"],
    section[data-testid="stSidebar"] div[data-testid="stAlertContainer"] {
        background-color: #1F2922 !important;
        border: 1px solid rgba(76, 175, 80, 0.45) !important;
        border-radius: 10px !important;
    }
    /* Caixa Alterar Senha (fechada e aberta) */
    section[data-testid="stSidebar"] div[data-testid="stExpander"],
    section[data-testid="stSidebar"] div[data-testid="stExpander"] details,
    section[data-testid="stSidebar"] div[data-testid="stExpander"] summary,
    section[data-testid="stSidebar"] div[data-testid="stExpanderDetails"] {
        background-color: #1F2922 !important;
        border-color: rgba(76, 175, 80, 0.4) !important;
        border-radius: 8px !important;
    }
        /* Campos de senha com fundo off-white claro e letra escura */
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] div[data-baseweb="input"],
    section[data-testid="stSidebar"] div[data-baseweb="input"] > div,
    section[data-testid="stSidebar"] div[data-baseweb="base-input"] {
        background-color: #EAE7E0 !important;
        color: #141A16 !important;
        caret-color: #141A16 !important;
        border-color: #4CAF50 !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="input"] button {
        background-color: #EAE7E0 !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="input"] button svg,
    section[data-testid="stSidebar"] div[data-baseweb="input"] button svg * {
        fill: #141A16 !important;
        stroke: #141A16 !important;
        color: #141A16 !important;
        opacity: 1 !important;
 }

    /* Botões do menu lateral com fundo claro e letra escura */
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"],
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondaryFormSubmit"] {
        background-color: #EAE7E0 !important;
        border: 1px solid #4CAF50 !important;
    }
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] *,
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondaryFormSubmit"] * {
        color: #141A16 !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover,
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondaryFormSubmit"]:hover {
        background-color: #FFFFFF !important;
        border-color: #1B5E20 !important;
    }    
    /* Escurece as caixas de aviso (st.success / st.info / st.warning) e botões secundários */
    [data-testid="stAppViewContainer"] div[role="alert"],
    [data-testid="stAppViewContainer"] div[data-testid="stAlert"],
    [data-testid="stAppViewContainer"] div[data-testid="stAlertContainer"],
    [data-testid="stAppViewContainer"] div[data-testid="stNotification"] {
        background-color: #C7D1C5 !important;
        border: 1px solid rgba(27, 94, 32, 0.6) !important;
        border-radius: 10px !important;
    }
    [data-testid="stAppViewContainer"] div[role="alert"] *,
    [data-testid="stAppViewContainer"] div[data-testid="stAlert"] *,
    [data-testid="stAppViewContainer"] div[data-testid="stAlertContainer"] * {
        color: #141A16 !important;
        font-weight: 500 !important;
    }
    [data-testid="stAppViewContainer"] button[data-testid="stBaseButton-secondary"],
    [data-testid="stAppViewContainer"] button[data-testid="stBaseButton-secondaryFormSubmit"] {
        background-color: #CFC9BC !important;
        color: #141A16 !important;
        border: 1px solid rgba(27, 94, 32, 0.55) !important;
    }
        section[data-testid="stSidebar"] div[data-testid="stAlert"] *,
    section[data-testid="stSidebar"] div[data-testid="stAlertContainer"] * {
        color: #E6E1D6 !important;
    }
    [data-testid="stAppViewContainer"] button[data-testid="stBaseButton-secondary"]:hover,
    [data-testid="stAppViewContainer"] button[data-testid="stBaseButton-secondaryFormSubmit"]:hover {
        background-color: #C2BBA9 !important;
        border-color: #1B5E20 !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)
_SVG_LOGO_GRANO = f'<svg xmlns="{"http://www." + "w3.org/2000/svg"}" viewBox="0 0 100 100"><path fill="none" stroke="#1B5E20" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" d="M68 26 L50 16 L23 31.5 L23 68.5 L50 84 L77 68.5 L77 48 C77 35 65.5 27 52 27 C39 27 31 36.5 31 49.5 C31 61.5 40.5 70 52 70 C61.5 70 68 62.5 68 53 C68 44.5 61.5 39 53 39 C45.5 39 41 44.5 41 51 C41 55.5 44.5 59 49 59 C52.5 59 55 56 55 52.5"/></svg>'
_B64_LOGO_GRANO = base64.b64encode(_SVG_LOGO_GRANO.encode("utf-8")).decode("utf-8")
st.markdown(f'<style>div[data-testid="stAppViewContainer"][aria-busy="true"]::before,.stApp[data-test-script-state="running"]::before{{background-image:url("data:image/svg+xml;base64,{_B64_LOGO_GRANO}") !important;background-repeat:no-repeat !important;background-position:center !important;background-size:54px 54px !important;}}</style>', unsafe_allow_html=True)

conn = st.connection("gsheets", type=GSheetsConnection)
if st.session_state.get("toast_global"):
    st.toast(st.session_state.pop("toast_global"), icon="✅")

FUSO_BR = ZoneInfo("America/Sao_Paulo")

if "upload_key" not in st.session_state:
    st.session_state.upload_key = 0
if "msg_sucesso_carga" not in st.session_state:
    st.session_state.msg_sucesso_carga = ""

def obter_logo_base64():
    if ARQUIVO_LOGO:
        with open(ARQUIVO_LOGO, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        mime = "image/jpeg" if ARQUIVO_LOGO.lower().endswith((".jpg", ".jpeg")) else "image/png"
        return b64, mime
    return None, None

LOGO_B64, LOGO_MIME = obter_logo_base64()

def _calcular_pascoa(ano):
    a = ano % 19
    b = ano // 100
    c = ano % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return datetime(ano, mes, dia).date()

@st.cache_data(ttl=43200, show_spinner=False)
def obter_feriados_sistema():
    feriados = set()
    ano_base = datetime.now().year
    for y in (ano_base - 1, ano_base, ano_base + 1, ano_base + 2):
        for m_f, d_f in ((1, 1), (4, 21), (5, 1), (9, 7), (10, 12), (11, 2), (11, 15), (11, 20), (12, 25)):
            feriados.add(datetime(y, m_f, d_f).date())
        pascoa = _calcular_pascoa(y)
        feriados.add((pd.Timestamp(pascoa) - pd.Timedelta(days=48)).date())
        feriados.add((pd.Timestamp(pascoa) - pd.Timedelta(days=47)).date())
        feriados.add((pd.Timestamp(pascoa) - pd.Timedelta(days=2)).date())
        feriados.add((pd.Timestamp(pascoa) + pd.Timedelta(days=60)).date())
    try:
        df_fer = _ler_planilha_com_cache("feriados")
        if df_fer is not None and not df_fer.empty:
            for col_f in df_fer.columns:
                if "DATA" in limpar_texto(col_f):
                    for v_f in df_fer[col_f].dropna():
                        dt_f = pd.to_datetime(str(v_f).strip(), dayfirst=True, errors="coerce")
                        if pd.notna(dt_f):
                            feriados.add(dt_f.date())
                    break
    except Exception:
        pass
    return feriados

def subtrair_dias_uteis(dt_alvo, qtd_dias, feriados_set):
    if dt_alvo is None or pd.isna(dt_alvo):
        return pd.NaT
    try:
        ts = pd.Timestamp(dt_alvo)
        if pd.isna(ts):
            return pd.NaT
        d = ts.date()
    except Exception:
        return pd.NaT
    dias_corridos_rota = int(round(max(0.0, float(qtd_dias))))
    if dias_corridos_rota > 0:
        d = (pd.Timestamp(d) - pd.Timedelta(days=dias_corridos_rota)).date()
    while d.weekday() >= 5 or d in feriados_set:
        d = (pd.Timestamp(d) - pd.Timedelta(days=1)).date()
    return pd.Timestamp(d)

def contar_dias_uteis_entre(dt_inicio, dt_fim, feriados_set):
    if pd.isna(dt_inicio) or pd.isna(dt_fim):
        return 0
    d1 = dt_inicio.date() if hasattr(dt_inicio, "date") else dt_inicio
    d2 = dt_fim.date() if hasattr(dt_fim, "date") else dt_fim
    if d1 == d2:
        return 0
    import numpy as np
    fer_arr = np.array(sorted(list(feriados_set)), dtype="datetime64[D]") if feriados_set else np.array([], dtype="datetime64[D]")
    s1 = np.datetime64(d1.isoformat(), "D")
    s2 = np.datetime64(d2.isoformat(), "D")
    if d2 > d1:
        return int(np.busday_count(s1, s2, holidays=fer_arr))
    return -int(np.busday_count(s2, s1, holidays=fer_arr))

@st.cache_data(ttl=43200, show_spinner=False)
def obter_mapa_lead_time():
    df_lt = carregar_dados("lead time")
    mapa = {}
    if df_lt is not None and not df_lt.empty:
        col_uf, col_cid, col_dias, col_km, col_fc, col_ft = None, None, None, None, None, None
        for c in df_lt.columns:
            cl = limpar_texto(c)
            if not col_uf and cl in ("ESTADO", "UF"):
                col_uf = c
            elif not col_cid and cl in ("CIDADE", "MUNICIPIO"):
                col_cid = c
            elif not col_dias and ("DIAS" in cl or "LEAD" in cl or "PRAZO" in cl):
                col_dias = c
            elif not col_km and ("KM" in cl or "DIST" in cl):
                col_km = c
            elif not col_fc and "CARRETA" in cl:
                col_fc = c
            elif not col_ft and "TRUCK" in cl:
                col_ft = c
        if col_uf and col_cid and col_dias:
            for _, r in df_lt.iterrows():
                u_k = limpar_texto(r[col_uf])
                c_k = limpar_texto(r[col_cid])
                try:
                    dias_v = float(str(r[col_dias]).strip().replace(",", "."))
                    km_v = converter_moeda_para_float(r[col_km]) if (col_km and str(r[col_km]).strip() not in ("", "NAN", "NONE")) else None
                    fc_v = converter_moeda_para_float(r[col_fc]) if (col_fc and str(r[col_fc]).strip() not in ("", "NAN", "NONE")) else None
                    ft_v = converter_moeda_para_float(r[col_ft]) if (col_ft and str(r[col_ft]).strip() not in ("", "NAN", "NONE")) else None
                    mapa[(u_k, c_k)] = (dias_v, km_v, fc_v, ft_v)
                except Exception:
                    pass
    return mapa

def calcular_dias_rota_efetivos(lt_info):
    if lt_info is None:
        return None, None, None, None, None
    vals = list(lt_info) if isinstance(lt_info, (tuple, list)) else [lt_info]
    while len(vals) < 4:
        vals.append(None)
    lt_dias, km_val, fc_val, ft_val = vals
    if km_val is not None:
        if km_val <= 80:
            dias_rota = 0.0
        elif km_val <= 350:
            dias_rota = 1.0
        else:
            dias_rota = round(max(0.0, lt_dias - 2.0), 1)
    else:
        dias_rota = round(max(0.0, lt_dias - 2.0), 1)
    return lt_dias, dias_rota, km_val, fc_val, ft_val

def limpar_texto(valor):
    if pd.isna(valor):
        return ""
    texto = str(valor).strip().upper()
    texto = unicodedata.normalize("NFKD", texto).encode("ASCII", "ignore").decode("ASCII")
    if texto in ("NAN", "NONE", "<NA>"):
        return ""
    if texto.endswith(".0"):
        texto = texto[:-2]
    return texto

def normalizar_chave_coluna(nome):
    txt = str(nome).strip().lower()
    txt = unicodedata.normalize("NFKD", txt).encode("ASCII", "ignore").decode("ASCII")
    txt = txt.replace("nº", "numero").replace("no ", "numero ").replace("n.", "numero")
    txt = re.sub(r"[^a-z0-9\s]", " ", txt)
    stop_words = {"de", "do", "da", "dos", "das", "o", "a", "os", "as"}
    palavras = [p for p in txt.split() if p not in stop_words]
    return " ".join(palavras)

def interpretar_data_br(valor):
    if pd.isna(valor):
        return None
    s = str(valor).strip()
    if not s or s.upper() in ("NAN", "NONE", "<NA>", "-"):
        return None
    parte_data = s.split()[0]
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(parte_data, fmt).date()
        except ValueError:
            continue
    return None

def formatar_data_br_str(valor):
    dt = interpretar_data_br(valor)
    if dt is not None:
        return dt.strftime("%d/%m/%Y")
    s = str(valor).strip() if pd.notna(valor) else ""
    return "" if s.upper() in ("NAN", "NONE", "<NA>") else s

def formatar_hora_br_str(valor):
    if pd.isna(valor):
        return ""
    s = str(valor).strip()
    if not s or s.upper() in ("NAN", "NONE", "<NA>", "-"):
        return ""
    if " " in s:
        s = s.split()[-1]
    partes = s.split(":")
    if len(partes) >= 2 and partes[0].isdigit() and partes[1].isdigit():
        return f"{int(partes[0]):02d}:{int(partes[1]):02d}"
    return s

def formatar_moeda_br_str(valor):
    if pd.isna(valor):
        return ""
    s = str(valor).strip()
    if not s or s.upper() in ("NAN", "NONE", "<NA>", "-"):
        return ""
    limpo = re.sub(r"[R$\s]", "", s)
    if "," in limpo and "." in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    elif "," in limpo:
        limpo = limpo.replace(",", ".")
    try:
        num = float(limpo)
        return f"{num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except ValueError:
        return s
def converter_moeda_para_float(valor):
    if pd.isna(valor):
        return 0.0
    s = str(valor).strip()
    if not s or s.upper() in ("NAN", "NONE", "<NA>", "-"):
        return 0.0
    limpo = re.sub(r"[R$\s]", "", s)
    if "," in limpo and "." in limpo:
        limpo = limpo.replace(".", "").replace(",", ".")
    elif "," in limpo:
        limpo = limpo.replace(",", ".")
    try:
        return float(limpo)
    except ValueError:
        return 0.0

def eh_pedido_transferencia(valor_pedido):
    if pd.isna(valor_pedido):
        return False
    s = unicodedata.normalize("NFKD", str(valor_pedido)).encode("ASCII", "ignore").decode("utf-8").upper().strip()
    if not s:
        return False
    if "TRANSF" in s:
        return True
    if re.search(r"\bTRF\b", s):
        return True
    return False
    
COLUNAS_TEXTO = ["id_carga", "codigo", "etiqueta", "codigo_bipado", "codigo_vinculado", "lote", "Nº Pedido", "Ordem de Carregamento", "Placa do veículo", "Lacre"]

COLUNAS_PLANEJAMENTO = [
    "Data", "Hora", "Local de Carregamento", "Ordem de Carregamento",
    "Nº Pedido", "Valor Pedido", "Cliente", "Transportadora", "Placa do veículo",
    "Tipo de Veículo", "Valor de Frete", "UF", "Cidade", "CIF/FOB",
    "Veículo compartilhado", "Data da entrega", "Observação", "Status", "Notificação", "Nota Fiscal", "id_carga", "validado"
]

STATUS_PLANEJAMENTO = [
    "⏳ Aguardando Veículo",
    "🚚 Veículo no Pátio",
    "📦 Em Conferência",
    "✅ Carregado / Liberado",
    "⚠️ Atrasado / Ocorrência"
]

TODOS_MODULOS_SISTEMA = [
    "📊 Análise de Pedidos",
    "🚚 Planejamento Logística",
    "📥 Importação de Pedidos",
    "📦 Conferência dos Pedidos",
    "📈 Painel de Acompanhamento",
    "📋 Gestão de Pedidos",
    "✅ Auditoria e Ajustes",
    "👥 Central de Usuários"
]

TODAS_PERMISSOES_CRITICAS = [
    "✂️ Gerar e Editar Cortes",
    "↩️ Estornar Etiquetas e Corrigir Lotes",
    "🗑️ Excluir Cargas e Pedidos",
    "🔔 Lançar Notificações",
    "👁️ Ver Conferência Completa (Supervisão)"
]

COLUNAS_USUARIOS = ["login", "nome", "senha", "perfil", "modulos_liberados", "permissoes", "ativo","foto_b64", "ultimo_acesso"]

def gerar_hash_senha(senha_plana):
    return hashlib.sha256(str(senha_plana).strip().encode("utf-8")).hexdigest()

def tem_permissao(nome_permissao):
    if st.session_state.get("perfil_usuario") == "ADMIN":
        return True
    return nome_permissao in st.session_state.get("permissoes_usuario", list())

def carregar_usuarios_sistema():
    df_u = carregar_dados("usuarios")
    if df_u is None or df_u.empty or "login" not in df_u.columns:
        st.error("⚠️ Falha temporária ao carregar usuários do Google Sheets. Aguarde 5 segundos e tente novamente.")
        st.stop()
    for col in COLUNAS_USUARIOS:
        if col not in df_u.columns:
            df_u[col] = ""
    return df_u
def processar_foto_avatar(arquivo_upload):
    if arquivo_upload is None:
        return ""
    img = Image.open(arquivo_upload).convert("RGB")
    largura, altura = img.size
    lado = min(largura, altura)
    left = (largura - lado) // 2
    top = (altura - lado) // 2
    img = img.crop((left, top, left + lado, top + lado)).resize((64, 64), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=45)
    return "IMG_" + base64.b64encode(buf.getvalue()).decode("utf-8")
@st.cache_data(ttl=600, show_spinner=False)    
def carregar_foto_usuario(login_user):
    login_limpo = limpar_texto(login_user)
    for ext in ["jpg", "jpeg", "png", "webp"]:
        caminho = os.path.join("fotos", f"{login_limpo}.{ext}")
        if os.path.exists(caminho):
            with open(caminho, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    return ""    
def salvar_foto_github(login_user, arquivo_upload):
    if arquivo_upload is None:
        return True, ""
    token = st.secrets.get("GITHUB_TOKEN", "")
    repo = st.secrets.get("GITHUB_REPO", "")
    if not token or not repo:
        return False, "Configure GITHUB_TOKEN e GITHUB_REPO nos Secrets."

    login_limpo = limpar_texto(login_user)
    img = Image.open(arquivo_upload).convert("RGB")
    largura, altura = img.size
    lado = min(largura, altura)
    left = (largura - lado) // 2
    top = (altura - lado) // 2
    img = img.crop((left, top, left + lado, top + lado)).resize((200, 200), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    conteudo_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    api_base = "https://api." + "github.com" + "/repos/" + repo.strip("/") + "/contents/fotos/"
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
    for ext_ant in ("jpg", "jpeg", "webp"):
        url_ant = f"{api_base}{login_limpo}.{ext_ant}"
        r_ant = requests.get(url_ant, headers=headers)
        if r_ant.status_code == 200:
            requests.delete(url_ant, headers=headers, json={"message": f"Remove foto antiga {login_limpo}", "sha": r_ant.json()["sha"]})

    url_png = f"{api_base}{login_limpo}.png"
    r_get = requests.get(url_png, headers=headers)
    payload = {"message": f"Atualiza foto de {login_limpo}", "content": conteudo_b64}
    if r_get.status_code == 200:
        payload["sha"] = r_get.json()["sha"]

    r_put = requests.put(url_png, headers=headers, json=payload)
    if r_put.status_code in (200, 201):
        os.makedirs("fotos", exist_ok=True)
        for ext_ant in ("jpg", "jpeg", "webp"):
            cam_ant = os.path.join("fotos", f"{login_limpo}.{ext_ant}")
            if os.path.exists(cam_ant):
                os.remove(cam_ant)
        with open(os.path.join("fotos", f"{login_limpo}.png"), "wb") as f_loc:
            f_loc.write(buf.getvalue())
        carregar_foto_usuario.clear()
        if "montar_html_usuarios_online" in globals():
            montar_html_usuarios_online.clear()
        return True, ""
    return False, f"Erro GitHub ({r_put.status_code}): {r_put.text}"
        
def encontrar_coluna_correspondente(col_alvo, cols_arquivo):
    alvo_norm = normalizar_chave_coluna(col_alvo)
    for c in cols_arquivo:
        if normalizar_chave_coluna(c) == alvo_norm:
            return c
    if col_alvo == "Nº Pedido":
        for c in cols_arquivo:
            c_norm = normalizar_chave_coluna(c)
            if c_norm in ("pedido", "numero pedido", "num pedido", "id carga", "carga"):
                return c
    if col_alvo == "Placa do veículo":
        for c in cols_arquivo:
            c_norm = normalizar_chave_coluna(c)
            if "placa" in c_norm:
                return c
    return "(Ignorar / Deixar em branco)"

def padronizar_df_maiusculo(df):
    if df.empty:
        return df
    df = df.copy()
    colunas_nao_alterar = {"pedido_real", "bipado", "quantidade", "Status", "senha", "modulos_liberados", "permissoes"}
    for col in df.columns:
        if col in COLUNAS_TEXTO:
            df[col] = df[col].astype(object).apply(limpar_texto)
        elif col not in colunas_nao_alterar:
            df[col] = df[col].astype(object).apply(
                lambda v: "" if (pd.isna(v) or str(v).strip().upper() in ("NAN", "NONE", "<NA>")) else str(v).strip().upper()
            )
    return df
def renderizar_tabela_wms(df_in, chave_unica, **kwargs):
    if df_in is None or df_in.empty:
        return st.dataframe(df_in, **kwargs)
    df_f = df_in.copy()
    cols_disponiveis = [c for c in df_f.columns if str(c).strip() != ""]
    mem_w = st.session_state.setdefault("_memoria_widgets", {})
    k_col, k_txt, k_ms, k_c = f"wms_col_{chave_unica}", f"wms_txt_{chave_unica}", f"wms_ms_{chave_unica}", f"wms_c_{chave_unica}"
    def _salvar_mem(chave_m):
        mem_w[chave_m] = st.session_state.get(chave_m)

    fc1, fc2, _, fc3 = st.columns([1.9, 1.0, 1.3, 1.2], gap="small", vertical_alignment="bottom")
    termo_g = fc1.text_input(
        "🔍 Buscar na tabela:",
        value=str(mem_w.get(k_txt, "")),
        placeholder="Digite pedido, cliente, cidade, NF, placa...",
        key=k_txt,
        on_change=_salvar_mem,
        args=(k_txt,)
    )
    if termo_g.strip():
        t_l = termo_g.strip().lower()
        mask_g = df_f.apply(lambda r: r.astype(str).str.lower().str.contains(t_l, na=False).any(), axis=1)
        df_f = df_f[mask_g]
    fc2.markdown(
        f"<div style='background:linear-gradient(180deg, #FFFFFF 0%, #F4F7F3 100%); color:#1F2922; border:1px solid rgba(27,94,32,0.32); border-left:4px solid #1B5E20; border-radius:10px; height:40px; display:flex; align-items:center; justify-content:space-between; padding:0 14px; font-size:0.78rem; margin-bottom:16px; box-shadow:0 2px 5px rgba(20,26,22,0.05);'>"
        f"<span style='display:inline-flex; align-items:center; gap:6px; font-weight:700; color:#374151;'><span style='width:7px; height:7px; border-radius:50%; background:#2E7D32; display:inline-block;'></span>Registros</span>"
        f"<span style='background:#E8F5E9; color:#143618; border:1px solid rgba(27,94,32,0.22); font-weight:800; padding:2px 9px; border-radius:999px; font-size:0.76rem;'>{len(df_f)} / {len(df_in)}</span>"
        f"</div>",
        unsafe_allow_html=True
    )
    if "plan" in str(chave_unica).lower():
        if fc3.button("🔄 Atualizar Planejamento", key=f"btn_att_{chave_unica}", use_container_width=True):
            limpar_cache_operacional()
            st.toast("Planejamento atualizado!", icon="✅")
            st.rerun()    
    df_f_reset = df_f.reset_index(drop=True)

    cfg_orig = dict(kwargs.get("column_config") or {})
    cfg_auto = {}
    for col_n in df_f_reset.columns:
        cfg_item = cfg_orig.get(col_n)
        titulo_col = cfg_item.get("label") if isinstance(cfg_item, dict) and cfg_item.get("label") else str(col_n)
        max_len_tit = len(str(titulo_col))
        max_len_val = int(df_f_reset[col_n].astype(str).str.len().max()) if not df_f_reset.empty else 0
        larg_px = max(105, min(380, max(max_len_tit + 3, max_len_val) * 8 + 32))
        if isinstance(cfg_item, dict):
            novo_item = dict(cfg_item)
            if novo_item.get("width") in (None, "small", "medium"):
                novo_item["width"] = larg_px
            cfg_auto[col_n] = novo_item
        else:
            cfg_auto[col_n] = st.column_config.Column(str(col_n), width=larg_px)
    kwargs["column_config"] = cfg_auto

    styler = df_f_reset.style.apply(
        lambda row: ["background-color: #EFF4EE; color: #111812;" if row.name % 2 == 1 else "background-color: #FAF8F5; color: #111812;" for _ in row],
        axis=1
    )
    return st.dataframe(styler, **kwargs)

@st.cache_data(ttl=3600, show_spinner=False)
def _ler_planilha_com_cache(aba):
    for tentativa in range(4):
        try:
            df = conn.read(worksheet=aba, ttl=0)
            df = df.dropna(how="all")
            return padronizar_df_maiusculo(df)
        except Exception as e:
            if tentativa < 3:
                espera = 3.0 * (tentativa + 1) if "429" in str(e) or "Quota" in str(e) else 1.5
                time.sleep(espera)
            else:
                raise e

def carregar_dados(aba):
    try:
        return _ler_planilha_com_cache(aba).copy()
    except Exception as e:
        st.warning(f"⏳ O Google Sheets pediu uma pausa rápida ao ler '{aba}'. Aguarde 10 segundos e clique em atualizar.")
        st.stop()

def salvar_dados(df, aba):
    if df is None or df.empty:
        st.warning(f"⚠️ Operação de gravação bloqueada na aba '{aba}' para proteger os dados existentes contra sobrescrita vazia.")
        return
    if aba == "usuarios" and len(df) < 2:
        st.error("🚫 Gravação bloqueada na aba 'usuarios' para impedir perda de cadastros.")
        return
    df_padronizado = padronizar_df_maiusculo(df)
    if df_padronizado.empty:
        return
    for tentativa in range(4):
        try:
            conn.update(worksheet=aba, data=df_padronizado)
            _ler_planilha_com_cache.clear()
            return
        except Exception as e:
            if tentativa < 3:
                espera = 3.0 * (tentativa + 1) if "429" in str(e) or "Quota" in str(e) else 1.5
                time.sleep(espera)
            else:
                raise e

def limpar_cache_operacional():
    _ler_planilha_com_cache.clear()
    if "montar_html_usuarios_online" in globals():
        montar_html_usuarios_online.clear()

def verificar_carga_100_concluida(df_carga_especifica):
    if df_carga_especifica.empty:
        return False
    df_calc = df_carga_especifica.copy()
    df_calc["pedido_real"] = pd.to_numeric(df_calc["pedido_real"], errors="coerce").fillna(0).astype(int)
    df_calc["bipado"] = pd.to_numeric(df_calc["bipado"], errors="coerce").fillna(0).astype(int)
    
    tem_corte = df_calc["produto"].astype(str).str.contains(r"\[CORTADO:", regex=True).any()
    total_ped = df_calc["pedido_real"].sum()
    if total_ped <= 0 and not tem_corte:
        return False
    
    return (df_calc["pedido_real"] == df_calc["bipado"]).all()

def carga_possui_corte(df_carga_especifica):
    if df_carga_especifica.empty or "produto" not in df_carga_especifica.columns:
        return False
    return df_carga_especifica["produto"].astype(str).str.contains(r"\[CORTADO:", regex=True).any()

def extrair_detalhes_corte(df_carga_especifica):
    if df_carga_especifica.empty or "produto" not in df_carga_especifica.columns:
        return "-"
    detalhes = list()
    for _, r in df_carga_especifica.iterrows():
        prod = str(r["produto"])
        if "[CORTADO:" in prod:
            trecho = prod.split("[CORTADO:")[-1].rstrip("]").strip()
            if "| Motivo:" in trecho:
                partes = trecho.split("| Motivo:")
                qtd_parte = partes[0].strip()
                motivo_parte = partes[1].strip()
            else:
                qtd_parte = trecho
                motivo_parte = ""

            try:
                nums = [int(n.strip()) for n in qtd_parte.split("->")]
                if len(nums) == 2:
                    vol_cortado = max(0, nums[0] - nums[1])
                    texto_vol = f"{vol_cortado} volume" if vol_cortado == 1 else f"{vol_cortado} volumes"
                else:
                    texto_vol = qtd_parte
            except Exception:
                texto_vol = qtd_parte

            if motivo_parte:
                detalhes.append(f"SKU {r['codigo']} - {texto_vol} | Motivo: {motivo_parte}")
            else:
                detalhes.append(f"SKU {r['codigo']} - {texto_vol}")
    return " | ".join(detalhes) if detalhes else "-"
def obter_lacre_carga(df_carga_especifica):
    if df_carga_especifica.empty or "lacre" not in df_carga_especifica.columns:
        return ""
    valores = [limpar_texto(v) for v in df_carga_especifica["lacre"] if limpar_texto(v)]
    return valores[0] if valores else ""

def salvar_lacre_carga(id_carga_alvo, numero_lacre):
    df_banco_lacre = carregar_dados("cargas")
    if df_banco_lacre.empty or "id_carga" not in df_banco_lacre.columns:
        return
    if "lacre" not in df_banco_lacre.columns:
        df_banco_lacre["lacre"] = ""
    df_banco_lacre["lacre"] = df_banco_lacre["lacre"].astype(object)
    filtro_l = df_banco_lacre["id_carga"] == id_carga_alvo
    df_banco_lacre.loc[filtro_l, "lacre"] = limpar_texto(numero_lacre)
    salvar_dados(df_banco_lacre, "cargas")

for chave_sessao, valor_padrao in [
    ("usuario_autenticado", False),
    ("login_usuario", ""),
    ("nome_usuario", ""),
    ("perfil_usuario", ""),
    ("modulos_usuario", list()),
    ("permissoes_usuario", list())
]:
    if chave_sessao not in st.session_state:
        st.session_state[chave_sessao] = valor_padrao

if not st.session_state.usuario_autenticado:    
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #C9C5BA !important;
        }
        header[data-testid="stHeader"] {
            display: none !important;
        }
        .block-container, [data-testid="stMainBlockContainer"] {
            padding-top: 1.2rem !important;
            padding-bottom: 0.5rem !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #DCD9D0 !important;
            border: 1px solid rgba(20, 26, 22, 0.14) !important;
            border-radius: 16px !important;
            box-shadow: 0 14px 36px rgba(20, 26, 22, 0.10) !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    col_l1, col_l2, col_l3 = st.columns([2.2, 1.6, 2.2])
    with col_l2:
        with st.container(border=True):
            if LOGO_B64:
                st.markdown(
                    f"""
                    <div style="text-align: center; padding-top: 8px; padding-bottom: 12px;">
                        <img src="data:{LOGO_MIME};base64,{LOGO_B64}" style="width: 100px; height: 100px; border-radius: 16px; object-fit: cover; box-shadow: 0 2px 8px rgba(0,0,0,0.15); margin-bottom: 14px;">
                        <p style="color: #1B5E20; font-weight: 700; font-size: 0.85rem; margin: 2px 0 4px 0;">v2.0 — Inteligência Logística</p>
                        <p style="color: gray; margin-top: 2px; font-size: 0.82rem;">Acesso Restrito — Identifique-se para continuar</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.title("📦 WMS Grano")
                st.caption("Identifique-se para continuar")

            with st.form("form_login_wms"):
                in_login = st.text_input("Usuário", placeholder="Ex: GRANO.LOG")
                in_senha = st.text_input("Senha", type="password", placeholder="Digite sua senha...")
                btn_entrar = st.form_submit_button("Login", type="primary", use_container_width=True)

                if btn_entrar:
                    login_limpo = limpar_texto(in_login)
                    senha_hash = gerar_hash_senha(in_senha)
                    df_users = carregar_usuarios_sistema()
                    user_match = df_users[
                        (df_users["login"].apply(limpar_texto) == login_limpo) &
                        (df_users["senha"].astype(str).str.strip() == senha_hash)
                    ]
                    if user_match.empty:
                        st.error("🚫 Usuário ou senha inválidos.")
                    else:
                        u_row = user_match.iloc[0]
                        if limpar_texto(u_row["ativo"]) != "SIM":
                            st.error("🔒 Este usuário está INATIVO. Procure o administrador.")
                        else:
                            mods = [m.strip() for m in str(u_row["modulos_liberados"]).split("|") if m.strip() in TODOS_MODULOS_SISTEMA]
                            perms = [p.strip() for p in str(u_row["permissoes"]).split("|") if p.strip() in TODAS_PERMISSOES_CRITICAS]
                            if limpar_texto(u_row["perfil"]) == "ADMIN":
                                mods = TODOS_MODULOS_SISTEMA.copy()
                                perms = TODAS_PERMISSOES_CRITICAS.copy()

                            st.session_state.usuario_autenticado = True
                            st.session_state.login_usuario = login_limpo
                            st.session_state.nome_usuario = limpar_texto(u_row["nome"])
                            st.session_state.perfil_usuario = limpar_texto(u_row["perfil"])
                            st.session_state.modulos_usuario = mods
                            st.session_state.permissoes_usuario = perms
                            st.session_state.aba_ativa = "🏠 Início" if len(mods) > 1 else (mods if mods else "")
                            st.session_state.abas_abertas = ["🏠 Início"] if len(mods) > 1 else [st.session_state.aba_ativa]
                            raw_foto = str(u_row.get("foto_b64", "")).strip()
                            if raw_foto.startswith("IMG_"):
                               raw_foto = raw_foto[4:]
                            st.session_state.foto_usuario = "" if raw_foto.lower() in ["", "nan", "none", "null"] else raw_foto
                            st.rerun()
        logo_bau_svg = (
            f'<image href="data:{LOGO_MIME};base64,{LOGO_B64}" x="81" y="54" width="24" height="24" preserveAspectRatio="xMidYMid slice" clip-path="url(#clipLogoBau)"/>'
            if LOGO_B64 else
            '<text x="93" y="69" text-anchor="middle" font-family="sans-serif" font-size="8.5" font-weight="800" fill="#1B5E20">GRANO</text>'
        )
        components.html(
            """
            <style>
            body { margin: 0; padding: 0; background: transparent; overflow: hidden; }
            @keyframes viagemCarretaGrano {
                0%   { transform: translateX(-230px); }
                19%  { transform: translateX(188px); }
                22%  { transform: translateX(188px); }
                28%  { transform: translateX(142px); }
                40%  { transform: translateX(142px); }
                63%  { transform: translateX(632px); }
                66%  { transform: translateX(632px); }
                72%  { transform: translateX(586px); }
                84%  { transform: translateX(586px); }
                100% { transform: translateX(1180px); }
            }
            @keyframes sinalManobraRe {
                0%, 21%, 29%, 65%, 73%, 100% { opacity: 0; }
                22.5%, 27.5%, 66.5%, 71.5% { opacity: 1; }
            }
            @keyframes piscaGiroflex {
                0%, 100% { fill: #F59E0B; opacity: 1; }
                50% { fill: #FEF3C7; opacity: 0.35; }
            }
            @keyframes suspensaoCarreta {
                0%, 100% { transform: translateY(0px); }
                25% { transform: translateY(-1.1px); }
                50% { transform: translateY(0.5px); }
                75% { transform: translateY(-0.9px); }
            }
            @keyframes fumoEscapamento {
                0% { transform: translate(0, 0) scale(0.5); opacity: 0.75; }
                100% { transform: translate(-20px, -12px) scale(1.6); opacity: 0; }
            }
            @keyframes portaSobeCD {
                0%, 27.5%, 40.8%, 100% { transform: scaleY(1); }
                29.5%, 38.8% { transform: scaleY(0.14); }
            }
            @keyframes portaSobeDestino {
                0%, 71.5%, 84.8%, 100% { transform: scaleY(1); }
                73.5%, 82.8% { transform: scaleY(0.14); }
            }
            @keyframes checkEntregaLoja {
                0%, 72%, 85.5%, 100% { transform: scale(0); opacity: 0; }
                75%, 82.5% { transform: scale(1.1); opacity: 1; }
            }
            @keyframes chuvaCaindo {
                0% { transform: translate(16px, -25px); opacity: 0; }
                15% { opacity: 0.45; }
                85% { opacity: 0.45; }
                100% { transform: translate(-24px, 118px); opacity: 0; }
            }
            @keyframes respingoAsfalto {
                0%, 70%, 100% { transform: scale(0.2); opacity: 0; }
                82% { transform: scale(1.1); opacity: 0.45; }
            }
            @keyframes limpadorParabrisa {
                0%, 100% { transform: rotate(0deg); }
                50% { transform: rotate(-38deg); }
            }
            @keyframes nuvemFlutua {
                0% { transform: translateX(-25px); }
                50% { transform: translateX(25px); }
                100% { transform: translateX(-25px); }
            }
            .rota-wrap {
                width: 100%;
                margin: 10px 0 0 0;
                height: 145px;
                position: relative;
                overflow: hidden;
            }
            .asfalto-full {
                position: absolute;
                left: 0;
                right: 0;
                bottom: 15px;
                height: 2px;
                background-color: #141A16;
            }
            .faixa-full {
                position: absolute;
                left: 0;
                right: 0;
                bottom: 6px;
                height: 2px;
                background-image: repeating-linear-gradient(to right, rgba(20, 26, 22, 0.45) 0 10px, transparent 10px 22px);
            }
            .carreta-grupo { animation: viagemCarretaGrano 16s ease-in-out infinite; }
            .carreta-pista { transform: translateY(8px); }
            .carreta-carroceria { animation: suspensaoCarreta 0.45s ease-in-out infinite; }
            .sinal-re-wrap { animation: sinalManobraRe 16s ease-in-out infinite; }
            .giroflex-luz { animation: piscaGiroflex 0.35s ease-in-out infinite; }
            .limpador-anim { transform-box: fill-box; transform-origin: bottom right; animation: limpadorParabrisa 0.7s ease-in-out infinite; }
            .nuvem-1 { animation: nuvemFlutua 18s ease-in-out infinite; }
            .nuvem-2 { animation: nuvemFlutua 24s ease-in-out 4s infinite; }
            .fumo-1 { transform-box: fill-box; transform-origin: center; animation: fumoEscapamento 0.9s ease-out infinite; }
            .fumo-2 { transform-box: fill-box; transform-origin: center; animation: fumoEscapamento 0.9s ease-out 0.45s infinite; }
            .porta-doca-cd { transform-box: fill-box; transform-origin: top center; animation: portaSobeCD 16s ease-in-out infinite; }
            .porta-doca-dest { transform-box: fill-box; transform-origin: top center; animation: portaSobeDestino 16s ease-in-out infinite; }
            .badge-entregue { transform-box: fill-box; transform-origin: center; animation: checkEntregaLoja 16s ease-out infinite; }
            .gota-chuva-1 { animation: chuvaCaindo 0.85s linear infinite; }
            .gota-chuva-2 { animation: chuvaCaindo 0.95s linear 0.25s infinite; }
            .gota-chuva-3 { animation: chuvaCaindo 0.80s linear 0.50s infinite; }
            .gota-chuva-4 { animation: chuvaCaindo 0.90s linear 0.70s infinite; }
            .respingo-1 { transform-box: fill-box; transform-origin: center; animation: respingoAsfalto 0.85s ease-out infinite; }
            .respingo-2 { transform-box: fill-box; transform-origin: center; animation: respingoAsfalto 0.95s ease-out 0.35s infinite; }
            </style>

            <div class="rota-wrap">
                <div class="asfalto-full"></div>
                <div class="faixa-full"></div>

                <svg width="100%" height="145" viewBox="0 0 880 132" preserveAspectRatio="xMidYMax meet" fill="none" xmlns="http://w3.org" style="position:relative; z-index:2; overflow:visible; filter: drop-shadow(0 3px 6px rgba(20, 26, 22, 0.14));">
                    <defs>
                        <linearGradient id="feixeFarol" x1="0%" y1="50%" x2="100%" y2="50%">
                            <stop offset="0%" stop-color="#FFF59D" stop-opacity="0.88"/>
                            <stop offset="55%" stop-color="#C8E6C9" stop-opacity="0.45"/>
                            <stop offset="100%" stop-color="#C8E6C9" stop-opacity="0"/>
                        </linearGradient>
                        <linearGradient id="feixeRe" x1="100%" y1="50%" x2="0%" y2="50%">
                            <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95"/>
                            <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
                        </linearGradient>
                        <linearGradient id="gradNuvem3D" x1="25%" y1="0%" x2="75%" y2="100%">
                            <stop offset="0%" stop-color="#FFFFFF"/>
                            <stop offset="62%" stop-color="#EBF3F8"/>
                            <stop offset="100%" stop-color="#B0C4D4"/>
                        </linearGradient>
                        <linearGradient id="gradParedeGalpao" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stop-color="#FFFFFF"/>
                            <stop offset="65%" stop-color="#F1EFEA"/>
                            <stop offset="100%" stop-color="#DCD8CE"/>
                        </linearGradient>
                        <linearGradient id="gradBlocoLateral" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#E6E2D8"/>
                            <stop offset="100%" stop-color="#C8C3B8"/>
                        </linearGradient>
                        <linearGradient id="gradTelhadoVerde" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stop-color="#2E7D32"/>
                            <stop offset="100%" stop-color="#143618"/>
                        </linearGradient>
                        <linearGradient id="gradPortaDoca" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stop-color="#CFD8DC"/>
                            <stop offset="50%" stop-color="#ECEFF1"/>
                            <stop offset="100%" stop-color="#B0BEC5"/>
                        </linearGradient>
                        <linearGradient id="gradVidroReflexo" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#E0F7FA"/>
                            <stop offset="55%" stop-color="#80DEEA"/>
                            <stop offset="100%" stop-color="#26A69A"/>
                        </linearGradient>
                        <linearGradient id="gradBau3D" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stop-color="#FFFFFF"/>
                            <stop offset="72%" stop-color="#F3F1EC"/>
                            <stop offset="100%" stop-color="#D7D3C8"/>
                        </linearGradient>
                        <linearGradient id="gradCabine3D" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#FFFFFF"/>
                            <stop offset="60%" stop-color="#ECE9E1"/>
                            <stop offset="100%" stop-color="#CFCBC0"/>
                        </linearGradient>
                        <radialGradient id="gradCopaArvore3D" cx="35%" cy="30%" r="70%">
                            <stop offset="0%" stop-color="#A5D6A7"/>
                            <stop offset="55%" stop-color="#43A047"/>
                            <stop offset="100%" stop-color="#1B5E20"/>
                        </radialGradient>
                    </defs>

                    <g class="nuvem-1">
                        <path d="M95 16 H131 C135 16 138 13 138 9.5 C138 6.2 135.5 3.6 132.2 3.3 C130.8 0 127.5 -2 123.6 -2 C120.2 -2 117.2 -0.4 115.6 2.1 C114.4 1.4 113 1 111.5 1 C107.2 1 103.6 4.2 103.1 8.3 C99 8.6 95.8 12 95.8 16 Z" fill="url(#gradNuvem3D)" stroke="#37474F" stroke-width="1.35" stroke-linejoin="round"/>
                        <path d="M106 6.5 C107.5 4 110.5 3.2 113 4.2" stroke="#FFFFFF" stroke-width="1.4" stroke-linecap="round" opacity="0.9"/>
                        <path d="M118 2.5 C120.5 0.2 124.8 0.2 127.5 2.5" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round" opacity="0.95"/>
                    </g>
                    <g class="nuvem-2">
                        <g transform="translate(0, 7)">
                            <path d="M430 15 H474 C479 15 482.5 11.5 482.5 7.2 C482.5 3.3 479.5 0.2 475.6 0 C473.8 -3.8 469.8 -6 465.2 -6 C461.1 -6 457.5 -4.1 455.5 -1.1 C454 -1.9 452.3 -2.4 450.5 -2.4 C445.3 -2.4 441 1.4 440.4 6.4 C435.5 6.8 431.8 10.8 431.8 15 Z" fill="url(#gradNuvem3D)" stroke="#37474F" stroke-width="1.35" stroke-linejoin="round"/>
                            <path d="M444 4 C446 1 449.5 0.2 452.5 1.4" stroke="#FFFFFF" stroke-width="1.4" stroke-linecap="round" opacity="0.9"/>
                            <path d="M458 -1 C461 -3.8 466.5 -3.8 470 -1" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" opacity="0.95"/>
                        </g>
                    </g>
                    <g class="nuvem-1">
                        <g transform="translate(0, 4)">
                            <path d="M745 17 H783 C787.2 17 790.5 13.8 790.5 9.8 C790.5 6.1 787.8 3.2 784.2 2.9 C782.7 -0.6 779.2 -2.8 775 -2.8 C771.3 -2.8 768.1 -1.1 766.3 1.6 C765 0.8 763.5 0.4 761.8 0.4 C757.2 0.4 753.3 3.9 752.8 8.3 C748.4 8.6 745 12.2 745 17 Z" fill="url(#gradNuvem3D)" stroke="#37474F" stroke-width="1.35" stroke-linejoin="round"/>
                            <path d="M768 2 C770.8 -0.6 775.5 -0.6 778.5 2" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round" opacity="0.95"/>
                        </g>
                    </g>
                    <g>
                        <ellipse cx="185" cy="110" rx="92" ry="3.8" fill="#141A16" opacity="0.22"/>
                        <line x1="88" y1="110" x2="88" y2="85" stroke="#3E2723" stroke-width="2.2" stroke-linecap="round"/>
                        <circle cx="83" cy="81" r="7.2" fill="url(#gradCopaArvore3D)" stroke="#143618" stroke-width="1.4"/>
                        <circle cx="93" cy="81" r="7.2" fill="url(#gradCopaArvore3D)" stroke="#143618" stroke-width="1.4"/>
                        <circle cx="88" cy="74" r="8.8" fill="url(#gradCopaArvore3D)" stroke="#143618" stroke-width="1.5"/>
                        <path d="M84 70 C86 68 89 68 91 70" stroke="#E8F5E9" stroke-width="1.3" stroke-linecap="round" opacity="0.8"/>

                        <rect x="103" y="65" width="30" height="45" fill="url(#gradBlocoLateral)" stroke="#141A16" stroke-width="1.7" stroke-linejoin="round"/>
                        <rect x="103" y="65" width="30" height="3.5" fill="#2E7D32"/>
                        <rect x="108" y="72" width="8.5" height="7.5" rx="1.2" fill="url(#gradVidroReflexo)" stroke="#141A16" stroke-width="1.1"/>
                        <rect x="120" y="72" width="8.5" height="7.5" rx="1.2" fill="url(#gradVidroReflexo)" stroke="#141A16" stroke-width="1.1"/>
                        <rect x="113" y="89" width="10" height="21" fill="#37474F" stroke="#141A16" stroke-width="1.3"/>
                        <circle cx="121" cy="100" r="1" fill="#FFD54F"/>

                        <path d="M133 110 V49 L191 25 L249 49 V110 Z" fill="url(#gradParedeGalpao)" stroke="#141A16" stroke-width="1.8" stroke-linejoin="round"/>
                        <polygon points="134,51 191,28 248,51 248,57 191,34 134,57" fill="#1B5E20" opacity="0.16"/>
                        <path d="M125 52 L191 22.5 L257 52" stroke="#141A16" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M125 52 L191 22.5 L257 52" stroke="#2E7D32" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
                        <rect x="178" y="17.5" width="26" height="5" rx="1.5" fill="url(#gradTelhadoVerde)" stroke="#141A16" stroke-width="1.3"/>

                        <rect x="159" y="41.5" width="64" height="13.5" rx="3" fill="url(#gradTelhadoVerde)" stroke="#141A16" stroke-width="1.3"/>
                        <text x="191" y="51" text-anchor="middle" font-family="sans-serif" font-size="8.2" font-weight="800" fill="#FFFFFF" letter-spacing="0.6">CD GRANO</text>

                        <rect x="138" y="102" width="106" height="8" fill="#90A4AE" stroke="#141A16" stroke-width="1.4"/>

                        <rect x="145" y="62" width="27" height="40" rx="1.2" fill="url(#gradPortaDoca)" stroke="#141A16" stroke-width="1.5"/>
                        <line x1="145" y1="69" x2="172" y2="69" stroke="#546E7A" stroke-width="1" opacity="0.6"/>
                        <line x1="145" y1="76" x2="172" y2="76" stroke="#546E7A" stroke-width="1" opacity="0.6"/>
                        <rect x="143" y="102" width="3" height="8" fill="#141A16"/>
                        <rect x="171" y="102" width="3" height="8" fill="#141A16"/>

                        <rect x="178" y="62" width="27" height="40" rx="1.2" fill="#FFF9C4" stroke="#141A16" stroke-width="1.5"/>
                        <rect x="182" y="94" width="7" height="8" fill="#C69254" stroke="#141A16" stroke-width="0.9"/>
                        <rect x="190" y="95" width="7" height="7" fill="#D7A86E" stroke="#141A16" stroke-width="0.9"/>
                        <rect x="185" y="88" width="7" height="6" fill="#A9743A" stroke="#141A16" stroke-width="0.9"/>
                        <g class="porta-doca-cd">
                            <rect x="178" y="62" width="27" height="40" rx="1.2" fill="url(#gradPortaDoca)" stroke="#141A16" stroke-width="1.5"/>
                            <line x1="178" y1="69" x2="205" y2="69" stroke="#546E7A" stroke-width="1" opacity="0.65"/>
                            <line x1="178" y1="76" x2="205" y2="76" stroke="#546E7A" stroke-width="1" opacity="0.65"/>
                            <line x1="178" y1="83" x2="205" y2="83" stroke="#546E7A" stroke-width="1" opacity="0.65"/>
                            <line x1="178" y1="90" x2="205" y2="90" stroke="#546E7A" stroke-width="1" opacity="0.65"/>
                            <rect x="178" y="99" width="27" height="3" fill="#2E7D32"/>
                        </g>
                        <rect x="176" y="102" width="3" height="8" fill="#141A16"/>
                        <rect x="204" y="102" width="3" height="8" fill="#141A16"/>

                        <rect x="211" y="62" width="27" height="40" rx="1.2" fill="url(#gradPortaDoca)" stroke="#141A16" stroke-width="1.5"/>
                        <line x1="211" y1="69" x2="238" y2="69" stroke="#546E7A" stroke-width="1" opacity="0.6"/>
                        <line x1="211" y1="76" x2="238" y2="76" stroke="#546E7A" stroke-width="1" opacity="0.6"/>
                        <rect x="209" y="102" width="3" height="8" fill="#141A16"/>
                        <rect x="237" y="102" width="3" height="8" fill="#141A16"/>

                        <line x1="274" y1="110" x2="274" y2="85" stroke="#3E2723" stroke-width="2.2" stroke-linecap="round"/>
                        <circle cx="269" cy="81" r="7.2" fill="url(#gradCopaArvore3D)" stroke="#143618" stroke-width="1.4"/>
                        <circle cx="279" cy="81" r="7.2" fill="url(#gradCopaArvore3D)" stroke="#143618" stroke-width="1.4"/>
                        <circle cx="274" cy="74" r="8.8" fill="url(#gradCopaArvore3D)" stroke="#143618" stroke-width="1.5"/>
                    </g>
                    <g>
                        <ellipse cx="654" cy="110" rx="78" ry="3.6" fill="#141A16" opacity="0.22"/>

                        <rect x="586" y="72" width="24" height="38" fill="url(#gradBlocoLateral)" stroke="#141A16" stroke-width="1.7" stroke-linejoin="round"/>
                        <rect x="591" y="78" width="14" height="8" rx="1.2" fill="url(#gradVidroReflexo)" stroke="#141A16" stroke-width="1.2"/>
                        <rect x="593" y="92" width="10" height="18" fill="#37474F" stroke="#141A16" stroke-width="1.3"/>

                        <rect x="610" y="52" width="88" height="58" fill="url(#gradParedeGalpao)" stroke="#141A16" stroke-width="1.8" stroke-linejoin="round"/>
                        <rect x="610" y="52" width="88" height="6.5" fill="url(#gradTelhadoVerde)" stroke="#141A16" stroke-width="1.4"/>

                        <rect x="618" y="37.5" width="72" height="14.5" rx="3" fill="url(#gradTelhadoVerde)" stroke="#141A16" stroke-width="1.3"/>
                        <text x="654" y="47.5" text-anchor="middle" font-family="sans-serif" font-size="8.2" font-weight="800" fill="#FFFFFF" letter-spacing="0.6">CD MERCADO</text>

                        <rect x="614" y="102" width="80" height="8" fill="#90A4AE" stroke="#141A16" stroke-width="1.4"/>

                        <rect x="621" y="65" width="30" height="37" rx="1.2" fill="#FFF9C4" stroke="#141A16" stroke-width="1.5"/>
                        <rect x="625" y="94" width="7.5" height="8" fill="#C69254" stroke="#141A16" stroke-width="0.9"/>
                        <rect x="633.5" y="95" width="7.5" height="7" fill="#D7A86E" stroke="#141A16" stroke-width="0.9"/>
                        <rect x="629" y="88" width="7.5" height="6" fill="#A9743A" stroke="#141A16" stroke-width="0.9"/>
                        <g class="porta-doca-dest">
                            <rect x="621" y="65" width="30" height="37" rx="1.2" fill="url(#gradPortaDoca)" stroke="#141A16" stroke-width="1.5"/>
                            <line x1="621" y1="72" x2="651" y2="72" stroke="#546E7A" stroke-width="1" opacity="0.65"/>
                            <line x1="621" y1="79" x2="651" y2="79" stroke="#546E7A" stroke-width="1" opacity="0.65"/>
                            <line x1="621" y1="86" x2="651" y2="86" stroke="#546E7A" stroke-width="1" opacity="0.65"/>
                            <line x1="621" y1="93" x2="651" y2="93" stroke="#546E7A" stroke-width="1" opacity="0.65"/>
                            <rect x="621" y="99" width="30" height="3" fill="#2E7D32"/>
                        </g>
                        <rect x="619" y="102" width="3" height="8" fill="#141A16"/>
                        <rect x="650" y="102" width="3" height="8" fill="#141A16"/>

                        <rect x="658" y="65" width="30" height="37" rx="1.2" fill="url(#gradPortaDoca)" stroke="#141A16" stroke-width="1.5"/>
                        <line x1="658" y1="72" x2="688" y2="72" stroke="#546E7A" stroke-width="1" opacity="0.6"/>
                        <line x1="658" y1="79" x2="688" y2="79" stroke="#546E7A" stroke-width="1" opacity="0.6"/>
                        <rect x="656" y="102" width="3" height="8" fill="#141A16"/>
                        <rect x="687" y="102" width="3" height="8" fill="#141A16"/>

                     <line x1="722" y1="110" x2="722" y2="85" stroke="#3E2723" stroke-width="2.2" stroke-linecap="round"/>
                        <circle cx="717" cy="81" r="7.2" fill="url(#gradCopaArvore3D)" stroke="#143618" stroke-width="1.4"/>
                        <circle cx="727" cy="81" r="7.2" fill="url(#gradCopaArvore3D)" stroke="#143618" stroke-width="1.4"/>
                        <circle cx="722" cy="74" r="8.8" fill="url(#gradCopaArvore3D)" stroke="#143618" stroke-width="1.5"/>

                        <g class="badge-entregue">
                            <circle cx="654" cy="21" r="10.5" fill="url(#gradTelhadoVerde)" stroke="#141A16" stroke-width="1.5"/>
                            <path d="M649.5 21 L653 24.5 L659.5 18" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
                        </g>
                    </g>

                    <g class="carreta-pista"><g class="carreta-grupo">
                        <ellipse cx="115" cy="110" rx="66" ry="3.4" fill="#141A16" opacity="0.26"/>

                        <circle class="fumo-1" cx="144" cy="63" r="2.6" fill="#78909C"/>
                        <circle class="fumo-2" cx="141" cy="60" r="2.1" fill="#90A4AE"/>

                        <g class="carreta-carroceria">
                            <polygon points="178,94 218,85 218,104" fill="url(#feixeFarol)"/>

                            <g class="sinal-re-wrap">
                                <polygon points="50,94 16,86 16,102" fill="url(#feixeRe)"/>
                                <circle cx="50" cy="94" r="2.5" fill="#FFFFFF" stroke="#141A16" stroke-width="0.9"/>
                                <rect class="giroflex-luz" x="155" y="62.5" width="4.5" height="3.8" rx="1" stroke="#141A16" stroke-width="0.9"/>
                            </g>

                            <rect x="50" y="59" width="92" height="39" rx="2.8" fill="url(#gradBau3D)" stroke="#141A16" stroke-width="1.8"/>
                            <rect x="51" y="92.5" width="90" height="4.5" fill="#2E7D32"/>
                            <rect x="135" y="61" width="6.5" height="14" rx="1.2" fill="#43A047" stroke="#141A16" stroke-width="1.3"/>
                            <line x1="136.5" y1="64" x2="140" y2="64" stroke="#E8F5E9" stroke-width="1"/>
                            <line x1="136.5" y1="67" x2="140" y2="67" stroke="#E8F5E9" stroke-width="1"/>

                            <line x1="56" y1="75" x2="80" y2="75" stroke="#1B5E20" stroke-width="2.4" stroke-linecap="round"/>
                            <line x1="112" y1="75" x2="132" y2="75" stroke="#1B5E20" stroke-width="2.4" stroke-linecap="round"/>
                            <line x1="56" y1="80" x2="77" y2="80" stroke="#66BB6A" stroke-width="1.6" stroke-linecap="round"/>
                            <line x1="115" y1="80" x2="132" y2="80" stroke="#66BB6A" stroke-width="1.6" stroke-linecap="round"/>

                            <circle cx="96" cy="76" r="11.8" fill="#E8F5E9" stroke="#1B5E20" stroke-width="1.7"/>
                            <path d="M101.5 72.5 C100.2 70.6 98.2 69.8 95.8 69.8 C91.8 69.8 89 72.6 89 76.2 C89 79.8 91.8 82.5 96 82.5 C99.6 82.5 102 80.3 102 77.2 H96.5" stroke="#1B5E20" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" fill="none"/>

                            <rect x="134" y="98" width="16" height="4" rx="1" fill="#141A16"/>
                            <rect x="122" y="99" width="53" height="4" rx="1" fill="#141A16"/>
                            <rect x="148" y="99.5" width="10" height="3" rx="0.8" fill="#546E7A"/>

                            <path d="M147 99 V65 L144 63" stroke="#37474F" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M150 72 L161 66 V72 Z" fill="url(#gradTelhadoVerde)" stroke="#141A16" stroke-width="1.4" stroke-linejoin="round"/>

                            <path d="M150 72 H165 L177 85 V99 H150 Z" fill="url(#gradCabine3D)" stroke="#141A16" stroke-width="1.8" stroke-linejoin="round"/>
                            <path d="M150 93 H177 V98.5 H150 Z" fill="#2E7D32"/>
                            <path d="M161 74.5 H164.5 L173.5 84.5 H161 Z" fill="url(#gradVidroReflexo)" stroke="#141A16" stroke-width="1.3" stroke-linejoin="round"/>
                            <line class="limpador-anim" x1="173" y1="84" x2="167" y2="77" stroke="#141A16" stroke-width="1.2" stroke-linecap="round"/>
                            <rect x="153" y="75" width="5.5" height="9" rx="0.8" fill="url(#gradVidroReflexo)" stroke="#141A16" stroke-width="1.1"/>
                            <line x1="160" y1="76" x2="158" y2="82" stroke="#141A16" stroke-width="1.4" stroke-linecap="round"/>
                            <line x1="177" y1="89" x2="177" y2="96" stroke="#1B5E20" stroke-width="2.2" stroke-linecap="round"/>
                            <circle cx="177" cy="94" r="2.2" fill="#FFF59D" stroke="#F57F17" stroke-width="0.9"/>
                        </g>
                        <g>
                            <circle cx="66" cy="104.5" r="5.3" fill="#141A16"/>
                            <circle cx="66" cy="104.5" r="2.3" fill="#CFD8DC" stroke="#546E7A" stroke-width="0.7"/>
                            <circle cx="79" cy="104.5" r="5.3" fill="#141A16"/>
                            <circle cx="79" cy="104.5" r="2.3" fill="#CFD8DC" stroke="#546E7A" stroke-width="0.7"/>

                            <circle cx="129" cy="104.5" r="5.3" fill="#141A16"/>
                            <circle cx="129" cy="104.5" r="2.3" fill="#CFD8DC" stroke="#546E7A" stroke-width="0.7"/>
                            <circle cx="142" cy="104.5" r="5.3" fill="#141A16"/>
                            <circle cx="142" cy="104.5" r="2.3" fill="#CFD8DC" stroke="#546E7A" stroke-width="0.7"/>

                            <circle cx="166" cy="104.5" r="5.3" fill="#141A16"/>
                            <circle cx="166" cy="104.5" r="2.3" fill="#CFD8DC" stroke="#546E7A" stroke-width="0.7"/>
                        </g>
                    </g>

                    <g stroke="#29B6F6" stroke-width="1.35" stroke-linecap="round" opacity="0.78">
                        <g class="gota-chuva-1">
                            <line x1="85" y1="0" x2="80.5" y2="12"/><line x1="185" y1="8" x2="180.5" y2="20"/>
                            <line x1="295" y1="2" x2="290.5" y2="14"/><line x1="415" y1="10" x2="410.5" y2="22"/>
                            <line x1="535" y1="4" x2="530.5" y2="16"/><line x1="655" y1="12" x2="650.5" y2="24"/>
                            <line x1="775" y1="3" x2="770.5" y2="15"/>
                        </g>
                        <g class="gota-chuva-2">
                            <line x1="115" y1="5" x2="110.5" y2="17"/><line x1="225" y1="0" x2="220.5" y2="12"/>
                            <line x1="335" y1="9" x2="330.5" y2="21"/><line x1="455" y1="3" x2="450.5" y2="15"/>
                            <line x1="575" y1="11" x2="570.5" y2="23"/><line x1="695" y1="4" x2="690.5" y2="16"/>
                            <line x1="805" y1="8" x2="800.5" y2="20"/>
                        </g>
                        <g class="gota-chuva-3" stroke="#81D4FA">
                            <line x1="145" y1="10" x2="140.5" y2="22"/><line x1="255" y1="4" x2="250.5" y2="16"/>
                            <line x1="375" y1="12" x2="370.5" y2="24"/><line x1="495" y1="2" x2="490.5" y2="14"/>
                            <line x1="615" y1="8" x2="610.5" y2="20"/><line x1="735" y1="5" x2="730.5" y2="17"/>
                        </g>
                        <g class="gota-chuva-4" stroke="#0288D1">
                            <line x1="70" y1="6" x2="65.5" y2="18"/><line x1="165" y1="12" x2="160.5" y2="24"/>
                            <line x1="275" y1="3" x2="270.5" y2="15"/><line x1="395" y1="9" x2="390.5" y2="21"/>
                            <line x1="515" y1="5" x2="510.5" y2="17"/><line x1="635" y1="11" x2="630.5" y2="23"/>
                            <line x1="755" y1="2" x2="750.5" y2="14"/>
                        </g>
                    </g>

                    <g stroke="#29B6F6" stroke-width="1.25" stroke-linecap="round" fill="none" opacity="0.85">
                        <path class="respingo-1" d="M120 110 Q123 105.5 126 110"/>
                        <path class="respingo-2" d="M350 110 Q353 105.5 356 110"/>
                        <path class="respingo-1" d="M510 110 Q513 105.5 516 110"/>
                        <path class="respingo-2" d="M760 110 Q763 105.5 766 110"/>
                    </g>
                </svg>
            </div>
            """,
            height=148
        )
            
    st.stop()

with st.sidebar:
    if LOGO_B64:
        st.markdown(
            f"""
            <div style="text-align: center; padding-top: 2px; padding-bottom: 8px;">
                <img src="data:{LOGO_MIME};base64,{LOGO_B64}" style="width: 82px; height: 82px; border-radius: 16px; object-fit: cover; box-shadow: 0 2px 8px rgba(0,0,0,0.15); margin-bottom: 8px;">
                <h2 style="margin: 0; padding: 0; font-size: 1.25rem; letter-spacing: 0.3px;">WMS Grano</h2>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.title("📦 WMS Grano")

    foto_b64_atual = carregar_foto_usuario(st.session_state.login_usuario)
    nome_exib = st.session_state.nome_usuario
    mapa_perfis_visual = {"ADMIN": "Administrador", "AUXILIAR ADMINISTRATIVO": "Auxiliar Administrativo"}
    perfil_exib = mapa_perfis_visual.get(str(st.session_state.perfil_usuario).upper(), str(st.session_state.perfil_usuario).title())
    iniciais = "".join([p[0] for p in nome_exib.split()[:2]]).upper() if nome_exib else "U"

    if foto_b64_atual:
        avatar_html = f'<img src="data:image/jpeg;base64,{foto_b64_atual}" style="width: 46px; height: 46px; border-radius: 50%; object-fit: cover; border: 2px solid #4CAF50; flex-shrink: 0;">'
    else:
        avatar_html = f'<div style="width: 46px; height: 46px; border-radius: 50%; background-color: #1B5E20; color: #E6E1D6; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.95rem; border: 2px solid #4CAF50; flex-shrink: 0;">{iniciais}</div>'

    st.markdown(
        f"""
        <div style="background-color: #1F2922; border: 1px solid rgba(76, 175, 80, 0.45); border-radius: 10px; padding: 10px 12px; display: flex; align-items: center; gap: 11px; margin-bottom: 12px;">
            {avatar_html}
            <div style="min-width: 0;">
                <div style="font-weight: 700; font-size: 0.85rem; color: #E6E1D6; line-height: 1.25; word-break: break-word;">{nome_exib}</div>
                <div style="font-size: 0.78rem; color: #A5D6A7; margin-top: 3px;">{perfil_exib}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )    

    modulos_disponiveis = st.session_state.modulos_usuario
    if not modulos_disponiveis:
        st.warning("⚠️ Nenhum módulo liberado para seu usuário. Solicite ao administrador.")
        if st.button("🚪 Sair", use_container_width=True):
            st.session_state.usuario_autenticado = False
            st.rerun()
        st.stop()
# === TEMA VISUAL GLOBAL MODERNIZADO (WMS GRANO) ===
    st.markdown(
        """
        <style>
        /* 1. Botões Principais (Pílula Verde-Floresta) */
        .stMain button[kind="primary"],
        .stMain button[kind="primaryFormSubmit"],
        [data-testid="stAppViewContainer"] button[kind="primary"],
        [data-testid="stAppViewContainer"] button[kind="primaryFormSubmit"] {
            background-color: #1F2922 !important;
            border: 1px solid #4CAF50 !important;
            border-radius: 20px !important;
            min-height: 36px !important;
            padding: 4px 20px !important;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.14) !important;
            transition: all 0.18s ease !important;
        }
        .stMain button[kind="primary"] p,
        .stMain button[kind="primaryFormSubmit"] p,
        [data-testid="stAppViewContainer"] button[kind="primary"] p,
        [data-testid="stAppViewContainer"] button[kind="primaryFormSubmit"] p {
            color: #FFFFFF !important;
            font-weight: 600 !important;
            font-size: 0.84rem !important;
        }
        .stMain button[kind="primary"]:hover,
        .stMain button[kind="primaryFormSubmit"]:hover,
        [data-testid="stAppViewContainer"] button[kind="primary"]:hover,
        [data-testid="stAppViewContainer"] button[kind="primaryFormSubmit"]:hover {
            background-color: #1B5E20 !important;
            transform: translateY(-1px) !important;
        }

        /* 2. Cartões de Métricas (KPIs com borda verde à esquerda) */
        [data-testid="stMetric"] {
            background-color: #E4E0D6 !important;
            border: 1px solid rgba(27, 94, 32, 0.28) !important;
            border-left: 4px solid #1B5E20 !important;
            border-radius: 10px !important;
            padding: 12px 16px !important;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05) !important;
        }

        /* 3. Caixas, Containers e Expanders */
        .stMain [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #E4E0D6 !important;
            border: 1px solid rgba(27, 94, 32, 0.28) !important;
            border-radius: 12px !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04) !important;
        }
        .stMain [data-testid="stExpander"] {
            background-color: #FAF8F5 !important;
            border: 1px solid rgba(27, 94, 32, 0.30) !important;
            border-left: 5px solid #1B5E20 !important;
            border-radius: 12px !important;
            box-shadow: 0 3px 10px rgba(20, 26, 22, 0.05) !important;
            margin-bottom: 10px !important;
            overflow: hidden !important;
            transition: all 0.18s ease !important;
        }
        .stMain [data-testid="stExpander"]:hover {
            border-color: rgba(27, 94, 32, 0.65) !important;
            box-shadow: 0 5px 14px rgba(27, 94, 32, 0.10) !important;
        }
        .stMain [data-testid="stExpander"] details > summary {
            background: linear-gradient(90deg, #F3F5F2 0%, #FAF8F5 100%) !important;
            padding: 11px 16px !important;
            transition: background 0.18s ease !important;
        }
        .stMain [data-testid="stExpander"] details > summary:hover {
            background: linear-gradient(90deg, #E5EDE4 0%, #F4F7F3 100%) !important;
        }
        .stMain [data-testid="stExpander"] details > summary p {
            color: #141A16 !important;
            font-weight: 700 !important;
            font-size: 0.88rem !important;
            letter-spacing: 0.01em !important;
        }
        .stMain [data-testid="stExpander"] details > summary svg {
            color: #1B5E20 !important;
            fill: #1B5E20 !important;
        }
        .stMain [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
            background-color: #FAF8F5 !important;
            border-top: 1px solid rgba(27, 94, 32, 0.14) !important;
            padding: 14px 16px !important;
        }

        /* 4. Tabelas e Dataframes (Alto Contraste Corporativo Grano) */
        [data-testid="stDataFrame"] {
            background-color: #FFFFFF !important;
            border: 1.5px solid #2E7D32 !important;
            border-radius: 12px !important;
            overflow: hidden !important;
            box-shadow: 0 4px 12px rgba(27, 94, 32, 0.08) !important;
        }
        [data-testid="stDataFrame"] [data-testid="glideDataEditor"] {
            --gdg-bg-cell: #FFFFFF !important;
            --gdg-bg-cell-medium: #F4F7F3 !important;
            --gdg-bg-header: #1B5E20 !important;
            --gdg-bg-header-has-focus: #144718 !important;
            --gdg-bg-header-hovered: #236B28 !important;
            --gdg-text-header: #FFFFFF !important;
            --gdg-text-dark: #111827 !important;
            --gdg-text-medium: #1F2937 !important;
            --gdg-text-light: #4B5563 !important;
            --gdg-border-color: #D1DDD0 !important;
            --gdg-horizontal-border-color: #DCE6DB !important;
            --gdg-accent-color: #1B5E20 !important;
            --gdg-accent-light: rgba(27, 94, 32, 0.12) !important;
        }
        /* 5. Barras e Caixas de Filtro Sofisticadas (Acabamento Premium Grano) */
        [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) {
            background: #FAF8F5 !important;
            border: 1px solid rgba(27, 94, 32, 0.28) !important;
            border-left: 4px solid #1B5E20 !important;
            border-radius: 10px !important;
            box-shadow: 0 2px 6px rgba(20, 26, 22, 0.04) !important;
            overflow: hidden !important;
            transition: all 0.18s ease !important;
        }
        [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]):hover {
            border-color: rgba(27, 94, 32, 0.55) !important;
            box-shadow: 0 4px 10px rgba(27, 94, 32, 0.08) !important;
        }
        [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) summary,
        [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) [data-testid="stExpanderDetails"] {
            background: transparent !important;
        }
        [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) summary {
            padding: 7px 14px !important;
        }
        [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) [data-testid="stExpanderDetails"] {
            padding: 8px 14px 12px 14px !important;
        }
        [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) summary p {
            color: #143618 !important;
            font-weight: 700 !important;
            font-size: 0.82rem !important;
            letter-spacing: 0.02em !important;
        }
        [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) [data-testid="stCaptionContainer"] {
            margin-bottom: 0px !important;
        }
        [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) [data-testid="stCaptionContainer"] p {
            background: #E8F5E9 !important;
            color: #143618 !important;
            border: 1px solid rgba(27, 94, 32, 0.28) !important;
            border-radius: 8px !important;
            height: 40px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 5px !important;
            padding: 0 12px !important;
            font-size: 0.78rem !important;
            margin: 0px !important;
        }
        .stMain div[data-testid="stSelectbox"] label p,
        .stMain div[data-testid="stMultiSelect"] label p,
        .stMain div[data-testid="stTextInput"] label p {
            color: #1B5E20 !important;
            font-weight: 800 !important;
            font-size: 0.72rem !important;
            text-transform: uppercase !important;
            letter-spacing: 0.05em !important;
            margin-bottom: 4px !important;
            display: inline-flex !important;
            align-items: center !important;
            gap: 5px !important;
        }
        .stMain div[data-testid="stSelectbox"] label p::before,
        .stMain div[data-testid="stMultiSelect"] label p::before,
        .stMain div[data-testid="stTextInput"] label p::before {
            content: "";
            display: inline-block;
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background-color: #2E7D32;
            flex-shrink: 0;
        }
        .stMain div[data-testid="stMultiSelect"] span[data-baseweb="tag"] {
            background-color: #2E7D32 !important;
            color: #FFFFFF !important;
            border-radius: 6px !important;
        }
        .stMain div[data-testid="stMultiSelect"] span[data-baseweb="tag"] span,
        .stMain div[data-testid="stMultiSelect"] span[data-baseweb="tag"] svg {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }
        .stMain div[data-testid="stColumn"]:has(.flag-azul) [data-testid="stExpander"] {
            border-color: rgba(2, 132, 199, 0.35) !important;
            border-left: 5px solid #0284C7 !important;
        }
        .stMain div[data-testid="stColumn"]:has(.flag-azul) [data-testid="stExpander"] details > summary {
            background: linear-gradient(90deg, #F0F9FF 0%, #FAF8F5 100%) !important;
        }
        .stMain div[data-testid="stColumn"]:has(.flag-azul) [data-testid="stExpander"] details > summary svg {
            color: #0284C7 !important;
            fill: #0284C7 !important;
        }
        .stMain div[data-testid="stColumn"]:has(.flag-verm) [data-testid="stExpander"] {
            border-color: rgba(220, 38, 38, 0.35) !important;
            border-left: 5px solid #DC2626 !important;
        }
        .stMain div[data-testid="stColumn"]:has(.flag-verm) [data-testid="stExpander"] details > summary {
            background: linear-gradient(90deg, #FEF2F2 0%, #FAF8F5 100%) !important;
        }
        .stMain div[data-testid="stColumn"]:has(.flag-verm) [data-testid="stExpander"] details > summary svg {
            color: #DC2626 !important;
            fill: #DC2626 !important;
        }
        .stMain [data-testid="stExpander"]:has(.exp-laranja) {
            border-color: rgba(217, 119, 6, 0.35) !important;
            border-left: 5px solid #D97706 !important;
        }
        .stMain [data-testid="stExpander"]:has(.exp-laranja) details > summary {
            background: linear-gradient(90deg, #FFFBEB 0%, #FAF8F5 100%) !important;
        }
        .stMain [data-testid="stExpander"]:has(.exp-laranja) details > summary svg {
            color: #D97706 !important;
            fill: #D97706 !important;
        }
        .stMain [data-testid="stExpander"]:has(.exp-azul) {
            border-color: rgba(2, 132, 199, 0.35) !important;
            border-left: 5px solid #0284C7 !important;
        }
        .stMain [data-testid="stExpander"]:has(.exp-azul) details > summary {
            background: linear-gradient(90deg, #F0F9FF 0%, #FAF8F5 100%) !important;
        }
        .stMain [data-testid="stExpander"]:has(.exp-azul) details > summary svg {
            color: #0284C7 !important;
            fill: #0284C7 !important;
        }
        div[data-testid="stElementContainer"]:has(.filtro-expedicao-azul) + div [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) {
            border-color: rgba(2, 132, 199, 0.35) !important;
            border-left: 5px solid #0284C7 !important;
        }
        div[data-testid="stElementContainer"]:has(.filtro-expedicao-azul) + div [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) summary p {
            color: #0C4A6E !important;
        }
        div[data-testid="stElementContainer"]:has(.filtro-expedicao-azul) + div [data-testid="stExpander"]:has(input[aria-label^="Coluna:"]) summary svg {
            color: #0284C7 !important;
            fill: #0284C7 !important;
        }
        /* === FAIXA / PÍLULA VISUAL HARMÔNICA PARA TODAS AS ABAS INTERNAS === */
        [data-testid="stAppViewContainer"] [data-baseweb="tab-list"] {
            background: linear-gradient(180deg, #E4ECE3 0%, #D5E2D4 100%) !important;
            border: 1.5px solid rgba(27, 94, 32, 0.38) !important;
            border-radius: 12px !important;
            padding: 5px 6px !important;
            gap: 6px !important;
            width: fit-content !important;
            max-width: 100% !important;
            box-shadow: 0 2px 8px rgba(20, 26, 22, 0.08) !important;
            margin-bottom: 12px !important;
        }
        [data-testid="stAppViewContainer"] [data-baseweb="tab-list"] button[role="tab"],
        [data-testid="stAppViewContainer"] [data-baseweb="tab-list"] [data-baseweb="tab"] {
            border-radius: 8px !important;
            padding: 6px 14px !important;
            font-weight: 700 !important;
            font-size: 0.84rem !important;
            color: #1F2922 !important;
            background-color: transparent !important;
            border: none !important;
            transition: all 0.18s ease !important;
        }
        [data-testid="stAppViewContainer"] [data-baseweb="tab-list"] button[role="tab"]:hover,
        [data-testid="stAppViewContainer"] [data-baseweb="tab-list"] [data-baseweb="tab"]:hover {
            background-color: #C8E6C9 !important;
            color: #143618 !important;
        }
        [data-testid="stAppViewContainer"] [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"],
        [data-testid="stAppViewContainer"] [data-baseweb="tab-list"] [data-baseweb="tab"][aria-selected="true"] {
            background: linear-gradient(135deg, #143618 0%, #1B5E20 100%) !important;
            color: #FFFFFF !important;
            box-shadow: 0 2px 6px rgba(20, 54, 24, 0.25) !important;
        }
        [data-testid="stAppViewContainer"] [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] p,
        [data-testid="stAppViewContainer"] [data-baseweb="tab-list"] [data-baseweb="tab"][aria-selected="true"] p {
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }
        [data-testid="stAppViewContainer"] [data-baseweb="tab-highlight"],
        [data-testid="stAppViewContainer"] [data-baseweb="tab-border"] {
            display: none !important;
        }
        
        </style>
        """,
        unsafe_allow_html=True
    ) 

    st.markdown("<div style='font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em; color: #81C784; font-weight: 700; margin-top: 22px; margin-bottom: 10px;'>MÓDULOS DO SISTEMA</div>", unsafe_allow_html=True)
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] div.stButton > button {
            background-color: transparent !important;
            border: 1px solid transparent !important;
            color: #E6E1D6 !important;
            justify-content: flex-start !important;
            padding: 8px 12px !important;
            border-radius: 8px !important;
            box-shadow: none !important;
        }
        section[data-testid="stSidebar"] div.stButton > button p,
        section[data-testid="stSidebar"] div.stButton > button span {
            color: #E6E1D6 !important;
        }
        section[data-testid="stSidebar"] div.stButton > button > div {
            justify-content: flex-start !important;
            width: 100% !important;
        }
        section[data-testid="stSidebar"] div.stButton > button:hover {
            background-color: rgba(76, 175, 80, 0.14) !important;
            border-color: rgba(76, 175, 80, 0.35) !important;
        }
        section[data-testid="stSidebar"] div.stButton > button:hover p {
            color: #FFFFFF !important;
        }
        section[data-testid="stSidebar"] div.stButton > button[kind="primary"],
        section[data-testid="stSidebar"] div.stButton > button[data-testid="stBaseButton-primary"] {
            background-color: #243329 !important;
            border: 1px solid rgba(76, 175, 80, 0.65) !important;
            border-left: 4px solid #4CAF50 !important;
            font-weight: 600 !important;
        }
        section[data-testid="stSidebar"] div.stButton > button[kind="primary"] p,
        section[data-testid="stSidebar"] div.stButton > button[data-testid="stBaseButton-primary"] p {
            color: #FFFFFF !important;
            font-weight: 600 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    usar_inicio = (st.session_state.perfil_usuario != "CONFERENTE")
    menu_lateral_itens = (["🏠 Início"] + modulos_disponiveis) if usar_inicio else modulos_disponiveis

    if "aba_ativa" not in st.session_state or st.session_state.aba_ativa not in menu_lateral_itens:
        st.session_state.aba_ativa = "🏠 Início" if usar_inicio else next(iter(modulos_disponiveis))

    for mod_item in menu_lateral_itens:
        eh_ativo = (st.session_state.aba_ativa == mod_item)
        if st.button(mod_item, key=f"nav_{mod_item}", use_container_width=True, type="primary" if eh_ativo else "secondary"):
            st.session_state.aba_ativa = mod_item
            st.rerun()

    aba = st.session_state.aba_ativa

    st.divider()
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] [data-testid="stExpander"] {
            background-color: #1F2922;
            border: 1px solid rgba(76, 175, 80, 0.45);
            border-radius: 10px;
        }
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
            background-color: #161E18;
            border: 1px dashed rgba(76, 175, 80, 0.55);
            border-radius: 8px;
            padding: 8px;
            min-height: unset;
        }
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] {
            display: none;
        }
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {
            width: 100%;
            background-color: #243329;
            color: #E6E1D6;
            border: 1px solid rgba(76, 175, 80, 0.5);
        }
        section[data-testid="stSidebar"] input {
            background-color: #161E18 !important;
            color: #E6E1D6 !important;
            border: 1px solid rgba(76, 175, 80, 0.4) !important;
        }
        section[data-testid="stSidebar"] [data-testid="stForm"] {
            border: none !important;
            padding: 0 !important;
        }
        section[data-testid="stSidebar"] [data-testid="stTextInputRootElement"] button {
         background-color: #1F2922 !important;
         border-left: 1px solid rgba(76, 175, 80, 0.45) !important;
         height: 100% !important;
         align-self: stretch !important;
         border-radius: 0 7px 7px 0 !important;
     }       
        </style>
        """,
        unsafe_allow_html=True
    )

    with st.expander("👤 Meu Perfil e Senha"):
        st.markdown("<div style='font-size: 0.82rem; font-weight: 600; color: #A5D6A7; margin-bottom: 4px;'>📸 Foto de Perfil</div>", unsafe_allow_html=True)
        minha_nova_foto = st.file_uploader("Trocar foto", type=["png", "jpg", "jpeg", "webp"], key="up_minha_foto", label_visibility="collapsed")
        if st.button("💾 Salvar Minha Foto", use_container_width=True, disabled=(minha_nova_foto is None)):
            with st.spinner("Atualizando foto..."):
                ok_f, msg_f = salvar_foto_github(st.session_state.login_usuario, minha_nova_foto)
                if ok_f:
                    st.success("✅ Foto atualizada!")
                    st.rerun()
                else:
                    st.error(f"Erro ao salvar foto: {msg_f}")

        st.markdown("<hr style='margin: 10px 0; border-color: rgba(76, 175, 80, 0.25);'>", unsafe_allow_html=True)
        st.markdown("<div style='font-size: 0.82rem; font-weight: 600; color: #A5D6A7; margin-bottom: 4px;'>🔑 Alterar Senha</div>", unsafe_allow_html=True)

        with st.form("form_trocar_propria_senha", clear_on_submit=True):
            s_atual = st.text_input("Senha Atual:", type="password")
            s_nova = st.text_input("Nova Senha:", type="password")
            s_conf = st.text_input("Confirmar Nova Senha:", type="password")
            if st.form_submit_button("💾 Atualizar Senha", use_container_width=True):
                df_u_alt = carregar_usuarios_sistema()
                idx_u = df_u_alt.index[df_u_alt["login"].apply(limpar_texto) == st.session_state.login_usuario]
                if not idx_u.empty:
                    i_u = idx_u[0]
                    if str(df_u_alt.at[i_u, "senha"]).strip() != gerar_hash_senha(s_atual):
                        st.error("Senha atual incorreta.")
                    elif len(s_nova.strip()) < 4:
                        st.error("A nova senha deve ter pelo menos 4 caracteres.")
                    elif s_nova != s_conf:
                        st.error("A confirmação não confere.")
                    else:
                        df_u_alt.at[i_u, "senha"] = gerar_hash_senha(s_nova)
                        salvar_dados(df_u_alt[COLUNAS_USUARIOS], "usuarios")
                        st.success("✅ Senha alterada com sucesso!")
    if st.button("🚪 Sair / Trocar Usuário", use_container_width=True):
        df_u_out = carregar_usuarios_sistema()
        mask_out = df_u_out["login"].apply(limpar_texto) == st.session_state.login_usuario
        if mask_out.any():
            df_u_out.loc[mask_out, "ultimo_acesso"] = ""
            salvar_dados(df_u_out[COLUNAS_USUARIOS], "usuarios")
            limpar_cache_operacional()
        st.session_state.usuario_autenticado = False
        st.rerun()
    st.markdown("<div style='text-align:center; color:#8A928C; font-size:0.72rem; margin-top:14px; line-height:1.35;'><strong>WMS Grano v2.0</strong><br>Inteligência Logística</div>", unsafe_allow_html=True)
    agora_ping = datetime.now()
    ultimo_ping_sessao = st.session_state.get("ultimo_ping_ts")
    if ultimo_ping_sessao is None or (agora_ping - ultimo_ping_sessao).total_seconds() >= 600:
        try:
            _ler_planilha_com_cache.clear()
            df_u_ping = carregar_dados("usuarios")
            if df_u_ping is not None and len(df_u_ping) >= 2 and "login" in df_u_ping.columns:
                if "ultimo_acesso" not in df_u_ping.columns:
                    df_u_ping["ultimo_acesso"] = ""
                df_u_ping["ultimo_acesso"] = df_u_ping["ultimo_acesso"].astype(object)
                mask_ping = df_u_ping["login"].apply(limpar_texto) == st.session_state.login_usuario
                if mask_ping.any():
                    df_u_ping.loc[mask_ping, "ultimo_acesso"] = agora_ping.strftime("%Y-%m-%d %H:%M:%S")
                    conn.update(worksheet="usuarios", data=padronizar_df_maiusculo(df_u_ping))
                    _ler_planilha_com_cache.clear()
        except Exception:
            pass
        st.session_state.ultimo_ping_ts = agora_ping
    
@st.cache_data(ttl=60, show_spinner=False)
def montar_html_usuarios_online():
    df_u_on = _ler_planilha_com_cache("usuarios")
    agora_ref = datetime.now()
    html_res = ""
    qtd_on = 0
    if not df_u_on.empty and "ultimo_acesso" in df_u_on.columns:
        for _, r_on in df_u_on.iterrows():
            ts_str = str(r_on.get("ultimo_acesso", "")).strip()
            if ts_str and ts_str.lower() not in ("nan", "none", "null"):
                try:
                    dt_acesso = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
                    if (agora_ref - dt_acesso).total_seconds() <= 600:
                        qtd_on += 1
                        l_on = limpar_texto(r_on.get("login", ""))
                        n_on = str(r_on.get("nome", l_on)).strip()
                        p_on = str(r_on.get("perfil", "")).strip()
                        ini_on = "".join(p[:1] for p in n_on.split()[:2]).upper() if n_on else "U"
                        foto_on = carregar_foto_usuario(l_on)
                        ml_style = "margin-left: -10px;" if qtd_on > 1 else ""
                        if foto_on:
                            bolinha = f'<img src="data:image/png;base64,{foto_on}" title="{n_on} ({p_on}) - Online" style="width: 36px; height: 36px; border-radius: 50%; object-fit: cover; border: 2px solid #4CAF50; background-color: #1F2922; {ml_style}">'
                        else:
                            bolinha = f'<div title="{n_on} ({p_on}) - Online" style="width: 36px; height: 36px; border-radius: 50%; background-color: #1B5E20; color: #E6E1D6; display: inline-flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.8rem; border: 2px solid #4CAF50; {ml_style}">{ini_on}</div>'
                        html_res += bolinha
                except Exception:
                    pass
    return qtd_on, html_res

qtd_online, avatares_online_html = montar_html_usuarios_online()
if qtd_online > 0:
    st.markdown(
        f"""
        <div style="position: fixed; top: 12px; right: 210px; z-index: 999999; display: flex; align-items: center;">
            <div style="display: flex; align-items: center;">{avatares_online_html}</div>
        </div>
        """,
        unsafe_allow_html=True
    )
# === BARRA DE GUIAS FIXA COM "🏠 INÍCIO" SEMPRE EM 1º LUGAR E "✕" EM CADA ABA ===
if "abas_abertas" not in st.session_state or not st.session_state.abas_abertas:
    st.session_state.abas_abertas = ["🏠 Início"] if usar_inicio else [aba]

if usar_inicio:
    outras_abas = [m for m in st.session_state.abas_abertas if m != "🏠 Início" and m in menu_lateral_itens]
    if aba != "🏠 Início" and aba in menu_lateral_itens and aba not in outras_abas:
        if len(outras_abas) >= 4:
            outras_abas.pop(0)
        outras_abas.append(aba)
    abas_nav = ["🏠 Início"] + outras_abas
else:
    abas_nav = [aba]

st.session_state.abas_abertas = abas_nav

mapa_rotulos_guia = {m: ("🏠 Início" if m == "🏠 Início" else f"{m}\u00A0\u00A0✕") for m in abas_nav}
mapa_reverso_guia = {v: k for k, v in mapa_rotulos_guia.items()}

def _ao_mudar_guia():
    sel_rotulo = st.session_state.get("barra_guias_topo")
    agora_ms = time.time()
    def _destino():
        orig = st.session_state.get("_aba_origem_antes_x")
        if orig and orig in st.session_state.abas_abertas and (agora_ms - st.session_state.get("_ts_origem_x", 0)) < 1.5:
            return orig
        return st.session_state.abas_abertas[-1] if st.session_state.abas_abertas else "🏠 Início"

    mod_escolhido = mapa_reverso_guia.get(sel_rotulo) if sel_rotulo else st.session_state.aba_ativa
    if mod_escolhido and mod_escolhido in st.session_state.abas_abertas:
        if (not sel_rotulo or mod_escolhido == st.session_state.aba_ativa) and mod_escolhido != "🏠 Início":
            st.session_state.abas_abertas.remove(mod_escolhido)
            st.session_state.aba_ativa = _destino()
        elif sel_rotulo:
            st.session_state["_aba_origem_antes_x"] = st.session_state.aba_ativa
            st.session_state["_ts_origem_x"] = agora_ms
            st.session_state.aba_ativa = mod_escolhido

st.markdown(
    """
    <style>
    div[data-testid="stDecoration"] {
        display: none !important;
    }
    header[data-testid="stHeader"] {
        background-color: #141A16 !important;
        border-bottom: none !important;
        height: 2.95rem !important;
        left: 0 !important;
        width: 100vw !important;
        z-index: 999995 !important;
        pointer-events: none !important;
    }
    section[data-testid="stSidebar"][aria-expanded="true"] {
        top: 2.95rem !important;
        height: calc(100vh - 2.95rem) !important;
    }
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div {
        border-right: none !important;
    }        
    header[data-testid="stHeader"] *,
    header[data-testid="stHeader"] button {
        pointer-events: auto !important;
        color: #E8EDE9 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

if usar_inicio or len(abas_nav) > 1:
    st.markdown(
        """
        <style>

        div[data-testid="stMainBlockContainer"] div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-nav_guia_"]) {
            position: fixed !important;
            top: 15px !important;
            left: 21.5rem !important;
            width: max-content !important;
            max-width: calc(100vw - 34rem) !important;
            height: 32px !important;
            display: flex !important;
            align-items: center !important;
            gap: 0px !important;
            z-index: 999998 !important;
            background: transparent !important;
            flex-wrap: nowrap !important;
        }
        section[data-testid="stSidebar"][aria-expanded="false"] ~ div div[data-testid="stMainBlockContainer"] div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-nav_guia_"]) {
            left: 4.5rem !important;
            max-width: calc(100vw - 18rem) !important;
        }
        div[data-testid="stMainBlockContainer"] div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-nav_guia_"]) > div[data-testid="stColumn"] {
            width: auto !important;
            min-width: unset !important;
            flex: 0 0 auto !important;
            height: 32px !important;
            padding: 0 !important;
            margin: 0 !important;
            display: flex !important;
            align-items: center !important;
        }
        div[class*="st-key-nav_guia_"],
        div[class*="st-key-x_guia_"] {
            margin: 0 !important;
            padding: 0 !important;
            height: 32px !important;
            display: flex !important;
            align-items: center !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button,
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button,
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button:hover,
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button:hover,
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button[kind="primary"],
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button[kind="primary"],
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button[kind="primary"]:hover,
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button[kind="primary"]:hover {
            background-color: transparent !important;
            border: none !important;
            outline: none !important;
            box-shadow: none !important;
            height: 32px !important;
            min-height: 32px !important;
            max-height: 32px !important;
            margin: 0 !important;
            padding-top: 0 !important;
            padding-bottom: 0 !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            width: auto !important;
            min-width: unset !important;
            transform: none !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button > div,
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button > div {
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            height: 100% !important;
            margin: 0 !important;
            padding: 0 0 10px 0 !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button {
            padding-left: 14px !important;
            padding-right: 6px !important;
            white-space: nowrap !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_inicio"] button {
            padding-left: 14px !important;
            padding-right: 14px !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button {
            padding-left: 2px !important;
            padding-right: 10px !important;
        }
        /* Container da aba (espaçamento entre guias) */
        div[data-testid="stMainBlockContainer"] div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-nav_guia_"]) > div[data-testid="stColumn"]:has(div[class*="st-key-nav_guia_"]:not([class*="inicio"])) {
            margin-left: 4px !important;
            border-radius: 10px 0 0 0 !important;
            border-top: 2.5px solid transparent !important;
            transition: background-color 0.15s ease !important;
        }
        div[data-testid="stMainBlockContainer"] div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-nav_guia_"]) > div[data-testid="stColumn"]:has(div[class*="st-key-x_guia_"]) {
            border-radius: 0 10px 0 0 !important;
            border-top: 2.5px solid transparent !important;
            transition: background-color 0.15s ease !important;
        }
        div[data-testid="stMainBlockContainer"] div[data-testid="stHorizontalBlock"]:has(div[class*="st-key-nav_guia_"]) > div[data-testid="stColumn"]:has(div[class*="st-key-nav_guia_inicio"]) {
            border-radius: 10px 10px 0 0 !important;
            border-top: 2.5px solid transparent !important;
            transition: background-color 0.15s ease !important;
        }
        /* Hover unificado sem sobreposição */
        div[data-testid="stColumn"]:has(div[class*="st-key-nav_guia_"]):hover,
        div[data-testid="stColumn"]:has(div[class*="st-key-nav_guia_"]):hover + div[data-testid="stColumn"],
        div[data-testid="stColumn"]:has(+ div[data-testid="stColumn"]:has(div[class*="st-key-x_guia_"]):hover),
        div[data-testid="stColumn"]:has(div[class*="st-key-x_guia_"]):hover {
            background-color: rgba(255, 255, 255, 0.12) !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button:hover,
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button:hover,
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button:focus,
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button:focus {
            background-color: transparent !important;
            background: transparent !important;
        }
        /* Aba Ativa */
        div[data-testid="stColumn"]:has(div[class*="st-key-nav_guia_"] button[kind="primary"]),
        div[data-testid="stColumn"]:has(div[class*="st-key-x_guia_"] button[kind="primary"]),
        div[data-testid="stColumn"]:has(div[class*="st-key-nav_guia_"] button[kind="primary"]):hover,
        div[data-testid="stColumn"]:has(div[class*="st-key-x_guia_"] button[kind="primary"]):hover {
            background-color: #A5D6A7 !important;
            border-top: 2.5px solid #1B5E20 !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button p,
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button p {
            font-size: 0.77rem !important;
            font-weight: 600 !important;
            color: #DCE3DD !important;
            line-height: 1 !important;
            padding: 0 !important;
            margin: 0 !important;
            display: inline-flex !important;
            align-items: center !important;
            white-space: nowrap !important;
            overflow: visible !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-nav_guia_"] button[kind="primary"] p,
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button[kind="primary"] p {
            font-weight: 700 !important;
            color: #143618 !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button p {
            justify-content: center !important;
            width: 18px !important;
            height: 18px !important;
            border-radius: 5px !important;
            font-size: 0.75rem !important;
            margin-top: 7px !important;
        }
        [data-testid="stAppViewContainer"] div[class*="st-key-x_guia_"] button:hover p {
            background-color: rgba(183, 28, 28, 0.18) !important;
            color: #B71C1C !important;
        }
        </style>

        """,
        unsafe_allow_html=True
    )
    cols_guias = st.columns(1 + (len(abas_nav) - 1) * 2)
    idx_col_g = 0
    for idx_g, mod_g in enumerate(abas_nav):
        eh_ativa_g = (st.session_state.aba_ativa == mod_g)
        tipo_btn_g = "primary" if eh_ativa_g else "secondary"
        if mod_g == "🏠 Início":
            if cols_guias[idx_col_g].button("🏠 Início", key="nav_guia_inicio", type=tipo_btn_g):
                st.session_state.aba_ativa = "🏠 Início"
                st.rerun()
            idx_col_g += 1
        else:
            if cols_guias[idx_col_g].button(mod_g, key=f"nav_guia_{idx_g}", type=tipo_btn_g):
                st.session_state.aba_ativa = mod_g
                st.rerun()
            if cols_guias[idx_col_g + 1].button("✕", key=f"x_guia_{idx_g}", type=tipo_btn_g):
                st.session_state.abas_abertas.remove(mod_g)
                if st.session_state.aba_ativa == mod_g:
                    st.session_state.aba_ativa = st.session_state.abas_abertas[-1] if st.session_state.abas_abertas else "🏠 Início"
                st.rerun()
            idx_col_g += 2
    
aba = st.session_state.aba_ativa

if st.session_state.get("perfil_usuario") == "COORDENADOR":
    def salvar_dados(df, aba):
        st.warning("🔒 Perfil de Coordenador: apenas consulta e visualização liberadas para esta ação.")
        st.stop()
PREFIXOS_MEMORIA_ABA = ("filtro_", "kpi_", "sel_", "in_", "q_lt_", "adm_")
mem_global = st.session_state.setdefault("_memoria_widgets", {})

for _k_w, _v_w in list(st.session_state.items()):
    if _k_w.startswith(PREFIXOS_MEMORIA_ABA):
        mem_global[_k_w] = _v_w

for _k_m, _v_m in mem_global.items():
    if _k_m.startswith(PREFIXOS_MEMORIA_ABA) and _k_m not in st.session_state:
        st.session_state[_k_m] = _v_m

if aba == "🏠 Início":

    st.markdown("<style>[data-stale='true'] { display: none !important; }</style>", unsafe_allow_html=True)    
    hoje_str_ini = datetime.now(FUSO_BR).strftime("%d/%m/%Y")
    primeiro_nome_ini = st.session_state.nome_usuario.split().pop(0).title() if st.session_state.nome_usuario else "Equipe"

    CIDADES_CLIMA_INI = {
        "Sapucaia do Sul/RS": (-29.8278, -51.1456),
        "Canoas/RS": (-29.9178, -51.1836),
        "Esteio/RS": (-29.8525, -51.1844),
        "São Leopoldo/RS": (-29.7604, -51.1480),
        "Novo Hamburgo/RS": (-29.6875, -51.1328),
        "Porto Alegre/RS": (-30.0346, -51.2177),
        "Gravataí/RS": (-29.9444, -50.9919),
    }

    @st.cache_data(ttl=1800, show_spinner=False)
    def obter_clima_inicio(lat_c, lon_c):
        import urllib.request
        import json
        host_api = "https://api." + "open-meteo.com" + "/v1/forecast"
        url_w = (
            f"{host_api}?latitude={lat_c}&longitude={lon_c}"
            "&current=temperature_2m,weather_code"
            "&daily=weather_code,temperature_2m_max,temperature_2m_min"
            "&timezone=America%2FSao_Paulo&forecast_days=5"
        )
        req = urllib.request.Request(url_w, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _icone_clima_ini(c):
        if c == 0:
            return "☀️", "Céu limpo"
        elif c in (1, 2):
            return "🌤️", "Poucas nuvens"
        elif c == 3:
            return "⛅", "Nublado"
        elif c in (45, 48):
            return "🌫️", "Neblina"
        elif c in (51, 53, 55, 61, 63, 65, 80, 81, 82):
            return "🌧️", "Chuva"
        elif c in (95, 96, 99):
            return "⛈️", "Trovoada"
        return "🌤️", "Estável"
        
    st.markdown(
        """
        <style>
        /* Sobe a barra de abas para perto da linha do topo e deixa o seletor da cidade discreto */
        .stMainBlockContainer, [data-testid="stMainBlockContainer"], .block-container {
             padding-top: 3.1rem !important;
        }
        div[data-testid="stSelectbox"]:has(input[aria-label="Cidade:"]) div[data-baseweb="select"] > div {
            min-height: 28px !important;
            height: 28px !important;
            font-size: 0.76rem !important;
            background-color: rgba(255, 255, 255, 0.45) !important;
            border: 1px solid rgba(27, 94, 32, 0.25) !important;
            border-radius: 16px !important;
            padding-top: 0px !important;
            padding-bottom: 0px !important;
        }
        /* Remove bordas de grade internas do mini-calendário */
        .mini-cal-grano, .mini-cal-grano tr, .mini-cal-grano th, .mini-cal-grano td {
            border: none !important;
            background: transparent !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    c_topo_esq, c_topo_clima, c_topo_cal = st.columns([1.25, 1.65, 1.15], vertical_alignment="center")

    with c_topo_esq:
        import textwrap
        dt_hoje_saz = datetime.now(FUSO_BR).date()
        ano_saz = dt_hoje_saz.year
        try:
            pascoa_saz = _calcular_pascoa(ano_saz)
        except Exception:
            a_p, b_p, c_p = ano_saz % 19, ano_saz // 100, ano_saz % 100
            d_p, e_p = b_p // 4, b_p % 4
            f_p = (b_p + 8) // 25
            g_p = (b_p - f_p + 1) // 3
            h_p = (19 * a_p + b_p - d_p - g_p + 15) % 30
            i_p, k_p = c_p // 4, c_p % 4
            l_p = (32 + 2 * e_p + 2 * i_p - h_p - k_p) % 7
            m_p = (a_p + 11 * h_p + 22 * l_p) // 451
            mes_p = (h_p + l_p - 7 * m_p + 114) // 31
            dia_p = ((h_p + l_p - 7 * m_p + 114) % 31) + 1
            pascoa_saz = datetime(ano_saz, mes_p, dia_p).date()

        carnaval_ini = (pd.Timestamp(pascoa_saz) - pd.Timedelta(days=48)).date()
        carnaval_fim = (pd.Timestamp(pascoa_saz) - pd.Timedelta(days=44)).date()
        pascoa_ini = (pd.Timestamp(pascoa_saz) - pd.Timedelta(days=6)).date()
        pascoa_fim = pascoa_saz

        def _segundo_domingo(ano_ref, mes_ref):
            d1 = datetime(ano_ref, mes_ref, 1).date()
            offset_dom = (6 - d1.weekday()) % 7
            return (pd.Timestamp(d1) + pd.Timedelta(days=offset_dom + 7)).date()

        dom_maes = _segundo_domingo(ano_saz, 5)
        maes_ini = (pd.Timestamp(dom_maes) - pd.Timedelta(days=6)).date()
        dom_pais = _segundo_domingo(ano_saz, 8)
        pais_ini = (pd.Timestamp(dom_pais) - pd.Timedelta(days=6)).date()

        tema_arvore = "PADRAO"
        if (dt_hoje_saz.month == 12 and dt_hoje_saz.day >= 27) or (dt_hoje_saz.month == 1 and dt_hoje_saz.day <= 5):
            tema_arvore = "ANO_NOVO"
        elif carnaval_ini <= dt_hoje_saz <= carnaval_fim:
            tema_arvore = "CARNAVAL"
        elif pascoa_ini <= dt_hoje_saz <= pascoa_fim:
            tema_arvore = "PASCOA"
        elif maes_ini <= dt_hoje_saz <= dom_maes:
            tema_arvore = "MAES"
        elif dt_hoje_saz.month == 6:
            tema_arvore = "JUNINA"
        elif pais_ini <= dt_hoje_saz <= dom_pais:
            tema_arvore = "PAIS"
        elif dt_hoje_saz.month == 9 and 1 <= dt_hoje_saz.day <= 13:
            tema_arvore = "ANIV_GRANO"            
        elif dt_hoje_saz.month == 9 and 14 <= dt_hoje_saz.day <= 20:
            tema_arvore = "FARROUPILHA"
        elif dt_hoje_saz.month == 9 and 21 <= dt_hoje_saz.day <= 27:
            tema_arvore = "DIA_ARVORE"
        elif dt_hoje_saz.month == 10 and 5 <= dt_hoje_saz.day <= 12:
            tema_arvore = "CRIANCAS"
        elif dt_hoje_saz.month == 10 and 13 <= dt_hoje_saz.day <= 31:
            tema_arvore = "OUTUBRO_ROSA"
        elif dt_hoje_saz.month == 11:
            tema_arvore = "NOVEMBRO_AZUL"
        elif dt_hoje_saz.month == 12 and 1 <= dt_hoje_saz.day <= 26:
            tema_arvore = "NATAL"

        css_natal_ini = ""
        enfeites_copa_natal = ""
        presentes_base_natal = ""

        if tema_arvore == "NATAL":
            css_natal_ini = """
@keyframes piscaNatal1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3px #FFD54F); } 50% { opacity: 0.25; filter: none; } }
@keyframes piscaNatal2 { 0%, 100% { opacity: 0.25; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3px #FF8A80); } }
@keyframes brilhoEstrela { 0%, 100% { transform: scale(1); filter: drop-shadow(0 0 4px rgba(255, 213, 79, 0.85)); } 50% { transform: scale(1.12); filter: drop-shadow(0 0 7px rgba(255, 238, 88, 1)); } }
.luz-natal-1 { animation: piscaNatal1 1.6s ease-in-out infinite; }
.luz-natal-2 { animation: piscaNatal2 1.6s ease-in-out infinite; }
.estrela-natal-topo { transform-box: fill-box; transform-origin: center; animation: brilhoEstrela 2.2s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M18 39 Q 43 49 69 37" stroke="#141A16" stroke-width="0.9" fill="none" opacity="0.55"/>
<path d="M22 25 Q 44 33 64 23" stroke="#141A16" stroke-width="0.9" fill="none" opacity="0.55"/>
<circle cx="24" cy="48" r="3.4" fill="url(#gradBolaVermelha)" stroke="#7F0000" stroke-width="0.8"/>
<circle cx="22.8" cy="46.8" r="1" fill="#FFFFFF" opacity="0.85"/>
<circle cx="43" cy="51" r="3.6" fill="url(#gradBolaDourada)" stroke="#8D6E00" stroke-width="0.8"/>
<circle cx="41.8" cy="49.8" r="1" fill="#FFFFFF" opacity="0.85"/>
<circle cx="62" cy="47" r="3.3" fill="url(#gradBolaVermelha)" stroke="#7F0000" stroke-width="0.8"/>
<circle cx="60.8" cy="45.8" r="1" fill="#FFFFFF" opacity="0.85"/>
<circle cx="31" cy="34" r="3.2" fill="url(#gradBolaDourada)" stroke="#8D6E00" stroke-width="0.8"/>
<circle cx="29.8" cy="32.8" r="0.9" fill="#FFFFFF" opacity="0.85"/>
<circle cx="55" cy="33" r="3.2" fill="url(#gradBolaPerola)" stroke="#9E9E9E" stroke-width="0.8"/>
<circle cx="53.8" cy="31.8" r="0.9" fill="#FFFFFF" opacity="0.9"/>
<circle cx="44" cy="21" r="3.1" fill="url(#gradBolaVermelha)" stroke="#7F0000" stroke-width="0.8"/>
<circle cx="42.8" cy="19.8" r="0.9" fill="#FFFFFF" opacity="0.85"/>
<circle class="luz-natal-1" cx="20" cy="40" r="1.7" fill="#FFEB3B"/>
<circle class="luz-natal-2" cx="33" cy="43" r="1.7" fill="#FF5252"/>
<circle class="luz-natal-1" cx="52" cy="42" r="1.7" fill="#40C4FF"/>
<circle class="luz-natal-2" cx="66" cy="38" r="1.7" fill="#FFEB3B"/>
<circle class="luz-natal-2" cx="27" cy="26" r="1.6" fill="#FF5252"/>
<circle class="luz-natal-1" cx="44" cy="28" r="1.6" fill="#FFEB3B"/>
<circle class="luz-natal-2" cx="59" cy="24" r="1.6" fill="#69F0AE"/>
<g class="estrela-natal-topo">
    <polygon points="48,1 50.1,5.6 55,6.2 51.4,9.6 52.3,14.5 48,12.1 43.7,14.5 44.6,9.6 41,6.2 45.9,5.6" fill="url(#gradBolaDourada)" stroke="#8D6E00" stroke-width="1" stroke-linejoin="round"/>
    <circle cx="46.8" cy="6.2" r="1.1" fill="#FFFFFF" opacity="0.9"/>
</g>
"""
            presentes_base_natal = """
<g>
    <rect x="21" y="77.5" width="11" height="10" rx="1.2" fill="url(#gradPresenteVermelho)" stroke="#141A16" stroke-width="1.2"/>
    <rect x="20" y="75.5" width="13" height="2.6" rx="0.8" fill="#E53935" stroke="#141A16" stroke-width="1.1"/>
    <rect x="25.3" y="75.5" width="2.4" height="12" fill="#FFD54F"/>
    <path d="M26.5 75.5 C24 72.5 22 73.5 24.5 75.5 M26.5 75.5 C29 72.5 31 73.5 28.5 75.5" stroke="#FBC02D" stroke-width="1.3" fill="none" stroke-linecap="round"/>
    <rect x="52.5" y="75.5" width="13" height="12" rx="1.2" fill="url(#gradPresenteVerde)" stroke="#141A16" stroke-width="1.2"/>
    <rect x="51.5" y="73.3" width="15" height="2.8" rx="0.8" fill="#43A047" stroke="#141A16" stroke-width="1.1"/>
    <rect x="57.7" y="73.3" width="2.6" height="14.2" fill="#FFD54F"/>
    <path d="M59 73.3 C56.2 70 54 71.2 56.8 73.3 M59 73.3 C61.8 70 64 71.2 61.2 73.3" stroke="#FBC02D" stroke-width="1.4" fill="none" stroke-linecap="round"/>
    <rect x="61.5" y="80.5" width="9.5" height="7" rx="1" fill="url(#gradBolaDourada)" stroke="#141A16" stroke-width="1.1"/>
    <rect x="65.2" y="80.5" width="2" height="7" fill="#D32F2F"/>
    <path d="M66.2 80.5 C64.2 78.3 63 79.2 65 80.5 M66.2 80.5 C68.2 78.3 69.4 79.2 67.4 80.5" stroke="#D32F2F" stroke-width="1.2" fill="none" stroke-linecap="round"/>
</g>
"""
        elif tema_arvore == "ANO_NOVO":
            css_natal_ini = """
@keyframes piscaAN1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3px #FFD54F); } 50% { opacity: 0.25; filter: none; } }
@keyframes piscaAN2 { 0%, 100% { opacity: 0.25; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3px #FFFFFF); } }
@keyframes brilhaEstrelaAN { 0%, 100% { transform: scale(1); filter: drop-shadow(0 0 4px rgba(255, 213, 79, 0.9)); } 50% { transform: scale(1.15); filter: drop-shadow(0 0 7px rgba(255, 255, 255, 1)); } }
@keyframes brindeTacaEsq { 0%, 100% { transform: rotate(0deg); } 50% { transform: rotate(10deg); } }
@keyframes brindeTacaDir { 0%, 100% { transform: rotate(0deg); } 50% { transform: rotate(-10deg); } }
.luz-an-1 { animation: piscaAN1 1.6s ease-in-out infinite; }
.luz-an-2 { animation: piscaAN2 1.6s ease-in-out infinite; }
.estrela-an-topo { transform-box: fill-box; transform-origin: center; animation: brilhaEstrelaAN 2s ease-in-out infinite; }
.taca-an-esq { transform-box: fill-box; transform-origin: bottom center; animation: brindeTacaEsq 1.8s ease-in-out infinite; }
.taca-an-dir { transform-box: fill-box; transform-origin: bottom center; animation: brindeTacaDir 1.8s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M16 42 Q 44 51 71 40" stroke="#FBC02D" stroke-width="0.9" fill="none" opacity="0.65"/>
<path d="M22 27 Q 44 34 64 26" stroke="#FFFFFF" stroke-width="0.8" fill="none" opacity="0.6"/>
<circle class="luz-an-1" cx="21" cy="43" r="1.8" fill="#FFD54F"/>
<circle class="luz-an-2" cx="32" cy="46" r="1.7" fill="#FFFFFF"/>
<circle class="luz-an-1" cx="44" cy="47" r="1.9" fill="#FFEB3B"/>
<circle class="luz-an-2" cx="56" cy="45" r="1.7" fill="#FFFFFF"/>
<circle class="luz-an-1" cx="67" cy="41" r="1.8" fill="#FFD54F"/>
<circle class="luz-an-2" cx="27" cy="28" r="1.6" fill="#FFFFFF"/>
<circle class="luz-an-1" cx="44" cy="30" r="1.7" fill="#FFD54F"/>
<circle class="luz-an-2" cx="59" cy="27" r="1.6" fill="#FFFFFF"/>
<polygon points="34,19 35.1,21.3 37.6,21.6 35.8,23.3 36.2,25.8 34,24.6 31.8,25.8 32.2,23.3 30.4,21.6 32.9,21.3" fill="url(#gradBolaDourada)" stroke="#8D6E00" stroke-width="0.6"/>
<polygon points="53,18 54,20.1 56.3,20.4 54.6,21.9 55,24.2 53,23.1 51,24.2 51.4,21.9 49.7,20.4 52,20.1" fill="url(#gradBolaPerola)" stroke="#757575" stroke-width="0.6"/>
<g class="estrela-an-topo">
<polygon points="48,1 50.1,5.6 55,6.2 51.4,9.6 52.3,14.5 48,12.1 43.7,14.5 44.6,9.6 41,6.2 45.9,5.6" fill="url(#gradBolaPerola)" stroke="#757575" stroke-width="1" stroke-linejoin="round"/>
<circle cx="46.8" cy="6.2" r="1.1" fill="#FFFFFF" opacity="0.95"/>
</g>
"""
            presentes_base_natal = """
<g>
<g transform="rotate(-18 25 76)">
<rect x="22.5" y="70" width="5.5" height="10" rx="1.2" fill="url(#gradPresenteVerde)" stroke="#141A16" stroke-width="1.1"/>
<rect x="24" y="65.5" width="2.5" height="4.8" fill="#2E7D32" stroke="#141A16" stroke-width="1"/>
<rect x="23.5" y="64.5" width="3.5" height="1.6" rx="0.5" fill="#FFD54F" stroke="#141A16" stroke-width="0.8"/>
<rect x="23" y="73.5" width="4.5" height="2.4" fill="url(#gradBolaDourada)"/>
</g>
<path d="M20.5 79.5 H31.5 L30 87.5 H22 Z" fill="url(#gradBolaPerola)" stroke="#141A16" stroke-width="1.2" stroke-linejoin="round"/>
<line x1="20.5" y1="81.5" x2="31.5" y2="81.5" stroke="#757575" stroke-width="1"/>
<g class="taca-an-esq">
<path d="M54 74.5 H59.2 L58.2 81 H55 Z" fill="#FFF59D" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<line x1="56.6" y1="81" x2="56.6" y2="87.5" stroke="#141A16" stroke-width="1.2"/>
<line x1="54.5" y1="87.5" x2="58.8" y2="87.5" stroke="#141A16" stroke-width="1.2" stroke-linecap="round"/>
</g>
<g class="taca-an-dir">
<path d="M62.5 74.5 H67.7 L66.7 81 H63.5 Z" fill="#FFF59D" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<line x1="65.1" y1="81" x2="65.1" y2="87.5" stroke="#141A16" stroke-width="1.2"/>
<line x1="63" y1="87.5" x2="67.3" y2="87.5" stroke="#141A16" stroke-width="1.2" stroke-linecap="round"/>
</g>
<circle cx="60.8" cy="72.5" r="1.1" fill="#FFD54F"/>
</g>
"""

        elif tema_arvore == "CARNAVAL":
            css_natal_ini = """
@keyframes confetePisca1 { 0%, 100% { opacity: 1; transform: translateY(0px) rotate(0deg); } 50% { opacity: 0.35; transform: translateY(2.5px) rotate(22deg); } }
@keyframes confetePisca2 { 0%, 100% { opacity: 0.35; transform: translateY(2.5px) rotate(-18deg); } 50% { opacity: 1; transform: translateY(0px) rotate(12deg); } }
@keyframes giraFrevo { 0%, 100% { transform: rotate(-14deg); } 50% { transform: rotate(14deg); } }
@keyframes balancaPluma { 0%, 100% { transform: rotate(-5deg); } 50% { transform: rotate(5deg); } }
.conf-1 { transform-box: fill-box; transform-origin: center; animation: confetePisca1 1.4s ease-in-out infinite; }
.conf-2 { transform-box: fill-box; transform-origin: center; animation: confetePisca2 1.6s ease-in-out infinite; }
.frevo-topo { transform-box: fill-box; transform-origin: bottom center; animation: giraFrevo 1.4s ease-in-out infinite; }
.pluma-carn { transform-box: fill-box; transform-origin: bottom center; animation: balancaPluma 1.8s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M14 43 C23 36, 30 50, 40 43 C50 36, 57 50, 71 41" stroke="#141A16" stroke-width="2.6" fill="none" stroke-linecap="round" opacity="0.35"/>
<path d="M14 42 C23 35, 30 49, 40 42 C50 35, 57 49, 71 40" stroke="#FFD54F" stroke-width="2" fill="none" stroke-linecap="round"/>
<path d="M19 28 C28 22, 35 34, 44 28 C53 22, 60 33, 67 26" stroke="#141A16" stroke-width="2.2" fill="none" stroke-linecap="round" opacity="0.35"/>
<path d="M19 27 C28 21, 35 33, 44 27 C53 21, 60 32, 67 25" stroke="#FF4081" stroke-width="1.7" fill="none" stroke-linecap="round"/>
<rect class="conf-1" x="20" y="48" width="4.6" height="2.5" rx="0.7" transform="rotate(-25 20 48)" fill="#E53935" stroke="#141A16" stroke-width="0.6"/>
<rect class="conf-2" x="31" y="50" width="4.6" height="2.5" rx="0.7" transform="rotate(22 31 50)" fill="#1E88E5" stroke="#141A16" stroke-width="0.6"/>
<rect class="conf-1" x="45" y="49" width="4.6" height="2.5" rx="0.7" transform="rotate(-16 45 49)" fill="#FDD835" stroke="#141A16" stroke-width="0.6"/>
<rect class="conf-2" x="58" y="48" width="4.6" height="2.5" rx="0.7" transform="rotate(28 58 48)" fill="#8E24AA" stroke="#141A16" stroke-width="0.6"/>
<rect class="conf-1" x="66" y="43" width="4.2" height="2.3" rx="0.7" transform="rotate(-30 66 43)" fill="#00ACC1" stroke="#141A16" stroke-width="0.6"/>
<rect class="conf-2" x="25" y="34" width="4.4" height="2.4" rx="0.7" transform="rotate(18 25 34)" fill="#00ACC1" stroke="#141A16" stroke-width="0.6"/>
<rect class="conf-1" x="39" y="35" width="4.4" height="2.4" rx="0.7" transform="rotate(-22 39 35)" fill="#FF4081" stroke="#141A16" stroke-width="0.6"/>
<rect class="conf-2" x="53" y="34" width="4.4" height="2.4" rx="0.7" transform="rotate(15 53 34)" fill="#FFD54F" stroke="#141A16" stroke-width="0.6"/>
<rect class="conf-1" x="34" y="20" width="4" height="2.2" rx="0.6" transform="rotate(-18 34 20)" fill="#FFEB3B" stroke="#141A16" stroke-width="0.5"/>
<rect class="conf-2" x="51" y="19" width="4" height="2.2" rx="0.6" transform="rotate(24 51 19)" fill="#40C4FF" stroke="#141A16" stroke-width="0.5"/>
<circle class="conf-1" cx="29" cy="41" r="1.7" fill="#FFEB3B" stroke="#141A16" stroke-width="0.5"/>
<circle class="conf-2" cx="48" cy="39" r="1.7" fill="#FF80AB" stroke="#141A16" stroke-width="0.5"/>
<circle class="conf-1" cx="62" y="35" r="1.7" fill="#40C4FF" stroke="#141A16" stroke-width="0.5"/>
<g class="frevo-topo">
<path d="M48 9.5 V15.5 C48 17.5 45.8 17.5 45.8 15.5" stroke="#141A16" stroke-width="1.5" fill="none" stroke-linecap="round"/>
<path d="M33 9.5 C35 -0.5 61 -0.5 63 9.5 Z" fill="#FDD835" stroke="#141A16" stroke-width="1.2" stroke-linejoin="round"/>
<path d="M33 9.5 C35 1 41.2 0.2 43.2 9.5 Z" fill="#E53935" stroke="#141A16" stroke-width="0.9"/>
<path d="M52.8 9.5 C54.8 0.2 61 1 63 9.5 Z" fill="#1E88E5" stroke="#141A16" stroke-width="0.9"/>
<path d="M43.2 9.5 C44.5 0 51.5 0 52.8 9.5 Z" fill="#43A047" stroke="#141A16" stroke-width="0.9"/>
<circle cx="48" cy="0.8" r="1.4" fill="#FFFFFF" stroke="#141A16" stroke-width="0.8"/>
</g>
"""
            presentes_base_natal = """
<g>
<g>
<rect x="20" y="76" width="12.5" height="11.5" rx="1.5" fill="url(#gradBolaAzul)" stroke="#141A16" stroke-width="1.2"/>
<polygon points="20,76 26.2,87.5 32.5,76" fill="url(#gradBolaDourada)" stroke="#141A16" stroke-width="0.9" stroke-linejoin="round"/>
<rect x="19" y="74.5" width="14.5" height="2.2" rx="0.8" fill="#E53935" stroke="#141A16" stroke-width="1"/>
<rect x="19" y="85.5" width="14.5" height="2.2" rx="0.8" fill="#E53935" stroke="#141A16" stroke-width="1"/>
<line x1="22" y1="71" x2="29" y2="74.5" stroke="#5D4037" stroke-width="1.4" stroke-linecap="round"/>
<circle cx="21.5" cy="70.8" r="1.3" fill="#FFF9C4" stroke="#141A16" stroke-width="0.7"/>
</g>
<g>
<g class="pluma-carn">
<path d="M60 76 C57 68 61 65 62 74" fill="#FF4081" stroke="#141A16" stroke-width="0.9"/>
<path d="M62 75 C61 66 65 66 64 75" fill="#FFD54F" stroke="#141A16" stroke-width="0.9"/>
<path d="M64 76 C65 68 69 68 66 76" fill="#00E5FF" stroke="#141A16" stroke-width="0.9"/>
</g>
<path d="M54 79.5 C54.5 75.5 60 75.5 63 77.8 C66 75.5 71.5 75.5 72 79.5 C72 84.2 67.2 85.8 63 83.2 C58.8 85.8 54 84.2 54 79.5 Z" fill="url(#gradBolaRoxa)" stroke="#141A16" stroke-width="1.2" stroke-linejoin="round"/>
<path d="M55 79.5 Q63 77.5 71 79.5" stroke="#FFD54F" stroke-width="1" fill="none"/>
<ellipse cx="59.2" cy="80.5" rx="2" ry="1.3" fill="#FFFFFF" stroke="#141A16" stroke-width="0.8"/>
<ellipse cx="66.8" cy="80.5" rx="2" ry="1.3" fill="#FFFFFF" stroke="#141A16" stroke-width="0.8"/>
<line x1="72" y1="80.5" x2="73.8" y2="87.5" stroke="#FFD54F" stroke-width="1.4" stroke-linecap="round"/>
</g>
</g>
"""

        elif tema_arvore == "ANIV_GRANO":
            css_natal_ini = """
@keyframes piscaGrano1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3px #FFD54F); } 50% { opacity: 0.3; filter: none; } }
@keyframes piscaGrano2 { 0%, 100% { opacity: 0.3; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3px #69F0AE); } }
@keyframes chamaVelaGrano { 0%, 100% { transform: scale(1) rotate(-4deg); } 50% { transform: scale(1.22) rotate(4deg); } }
@keyframes flutuaBalaoGrano { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-2.5px); } }
@keyframes balancaChapeu { 0%, 100% { transform: rotate(8deg); } 50% { transform: rotate(15deg); } }
.luz-gr-1 { animation: piscaGrano1 1.5s ease-in-out infinite; }
.luz-gr-2 { animation: piscaGrano2 1.5s ease-in-out infinite; }
.chama-grano { transform-box: fill-box; transform-origin: bottom center; animation: chamaVelaGrano 0.9s ease-in-out infinite; }
.baloes-grano { transform-box: fill-box; transform-origin: bottom center; animation: flutuaBalaoGrano 2.4s ease-in-out infinite; }
.chapeu-grano { transform-box: fill-box; transform-origin: bottom center; animation: balancaChapeu 2.2s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M15 41 Q 44 51 71 39" stroke="#141A16" stroke-width="1.1" fill="none"/>
<polygon points="19,42.5 23,43.8 20.5,47.5" fill="#FDD835" stroke="#141A16" stroke-width="0.7"/>
<polygon points="27,44.8 31.5,45.8 29,49.8" fill="#2E7D32" stroke="#141A16" stroke-width="0.7"/>
<polygon points="36,46.3 40.5,46.8 38.2,51" fill="#FFFFFF" stroke="#141A16" stroke-width="0.7"/>
<polygon points="45,46.8 49.5,46.3 47.5,50.8" fill="#FDD835" stroke="#141A16" stroke-width="0.7"/>
<polygon points="54,45.6 58.5,44.5 56.8,49" fill="#2E7D32" stroke="#141A16" stroke-width="0.7"/>
<polygon points="62.5,43.3 66.8,41.6 65.5,46" fill="#FFFFFF" stroke="#141A16" stroke-width="0.7"/>
<path d="M22 27 Q 44 35 65 25" stroke="#141A16" stroke-width="1" fill="none"/>
<polygon points="26,28.5 30,29.8 27.6,33.3" fill="#2E7D32" stroke="#141A16" stroke-width="0.6"/>
<polygon points="35,30.8 39.2,31.4 37,35" fill="#FDD835" stroke="#141A16" stroke-width="0.6"/>
<polygon points="44.5,31.4 48.8,30.8 46.8,34.6" fill="#FFFFFF" stroke="#141A16" stroke-width="0.6"/>
<polygon points="53.8,29.8 57.8,28.5 56.2,32.3" fill="#2E7D32" stroke="#141A16" stroke-width="0.6"/>
<circle class="luz-gr-1" cx="25" cy="38" r="1.6" fill="#FFD54F"/>
<circle class="luz-gr-2" cx="44" cy="39" r="1.6" fill="#69F0AE"/>
<circle class="luz-gr-1" cx="61" cy="36" r="1.6" fill="#FFD54F"/>
<circle class="luz-gr-2" cx="35" cy="21" r="1.5" fill="#FFFFFF"/>
<circle class="luz-gr-1" cx="53" cy="20" r="1.5" fill="#FFD54F"/>
<g class="chapeu-grano">
<polygon points="48,0.5 39.5,14.5 56.5,14.5" fill="url(#gradPresenteVerde)" stroke="#141A16" stroke-width="1.2" stroke-linejoin="round"/>
<line x1="43.5" y1="8" x2="52.5" y2="8" stroke="#FFD54F" stroke-width="1.8"/>
<line x1="41" y1="12" x2="55" y2="12" stroke="#FFFFFF" stroke-width="1.4"/>
<circle cx="48" cy="0.5" r="2.3" fill="#FFD54F" stroke="#141A16" stroke-width="0.9"/>
</g>
"""
            presentes_base_natal = """
<g>
<g class="baloes-grano">
<path d="M21 66 Q22.5 72 24 77" stroke="#141A16" stroke-width="0.8" fill="none"/>
<path d="M27.5 64 Q26 71 25 77" stroke="#141A16" stroke-width="0.8" fill="none"/>
<ellipse cx="20.5" cy="61.5" rx="3.4" ry="4.3" fill="url(#gradPresenteVerde)" stroke="#141A16" stroke-width="1"/>
<ellipse cx="27.5" cy="59.5" rx="3.5" ry="4.5" fill="url(#gradBolaDourada)" stroke="#141A16" stroke-width="1"/>
<circle cx="19.5" cy="60" r="0.8" fill="#FFFFFF" opacity="0.8"/>
<circle cx="26.5" cy="58" r="0.8" fill="#FFFFFF" opacity="0.8"/>
</g>
<g>
<rect x="19.5" y="77.5" width="11.5" height="10" rx="1.2" fill="url(#gradPresenteVerde)" stroke="#141A16" stroke-width="1.2"/>
<rect x="18.5" y="75.5" width="13.5" height="2.6" rx="0.8" fill="#2E7D32" stroke="#141A16" stroke-width="1.1"/>
<rect x="24" y="75.5" width="2.5" height="12" fill="#FFD54F"/>
<path d="M25.2 75.5 C22.5 72.5 21 75.5 25.2 75.5 C29.5 75.5 28 72.5 25.2 75.5 Z" fill="#FFD54F" stroke="#141A16" stroke-width="0.9"/>
</g>
<g>
<rect x="52.5" y="81.5" width="17" height="6" rx="1" fill="#FFF9C4" stroke="#141A16" stroke-width="1.2"/>
<path d="M52.5 81.5 H69.5 V83.5 Q67.5 85 65.5 83.5 Q63.5 85 61.5 83.5 Q59.5 85 57.5 83.5 Q55.5 85 52.5 83.5 Z" fill="#2E7D32"/>
<rect x="55.5" y="76.5" width="11" height="5" rx="0.9" fill="#FFFFFF" stroke="#141A16" stroke-width="1.1"/>
<path d="M55.5 76.5 H66.5 V78.3 Q64.5 79.5 62.5 78.3 Q60.5 79.5 58.5 78.3 Q57 79.5 55.5 78.3 Z" fill="#FFD54F"/>
<rect x="60" y="71.5" width="2" height="5" rx="0.5" fill="#FFFFFF" stroke="#141A16" stroke-width="0.9"/>
<path class="chama-grano" d="M61 66.5 C59.2 69.2 59.5 71.2 61 71.2 C62.5 71.2 62.8 69.2 61 66.5 Z" fill="#FF8F00" stroke="#141A16" stroke-width="0.7"/>
</g>
</g>
"""
            
        elif tema_arvore == "PASCOA":
            css_natal_ini = """
@keyframes piscaPasc1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3px #CE93D8); } 50% { opacity: 0.3; filter: none; } }
@keyframes piscaPasc2 { 0%, 100% { opacity: 0.3; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3px #FFF59D); } }
@keyframes espiadaCoelho { 0%, 100% { transform: translateY(3.5px); } 50% { transform: translateY(-2.5px); } }
@keyframes mexeOrelha { 0%, 100% { transform: rotate(-5deg); } 50% { transform: rotate(5deg); } }
.luz-pasc-1 { animation: piscaPasc1 1.6s ease-in-out infinite; }
.luz-pasc-2 { animation: piscaPasc2 1.6s ease-in-out infinite; }
.coelho-pasc { animation: espiadaCoelho 2.6s ease-in-out infinite; }
.orelha-pasc { transform-box: fill-box; transform-origin: bottom center; animation: mexeOrelha 1.7s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M15 41 Q 44 50 71 39" stroke="#F48FB1" stroke-width="1.4" fill="none" stroke-linecap="round"/>
<path d="M21 26 Q 44 33 65 25" stroke="#CE93D8" stroke-width="1.3" fill="none" stroke-linecap="round"/>
<g>
<line x1="25" y1="43" x2="25" y2="46" stroke="#141A16" stroke-width="0.8"/>
<ellipse cx="25" cy="49.5" rx="3.4" ry="4.5" fill="url(#gradBolaRoxa)" stroke="#141A16" stroke-width="0.9"/>
<path d="M22 49.5 L23.5 48.2 L25 49.5 L26.5 48.2 L28 49.5" stroke="#FFD54F" stroke-width="1" fill="none"/>
</g>
<g>
<line x1="44" y1="45" x2="44" y2="48" stroke="#141A16" stroke-width="0.8"/>
<ellipse cx="44" cy="51.5" rx="3.5" ry="4.6" fill="url(#gradBolaRosa)" stroke="#141A16" stroke-width="0.9"/>
<path d="M40.8 51.5 Q44 53.2 47.2 51.5" stroke="#FFFFFF" stroke-width="1.2" fill="none"/>
</g>
<g>
<line x1="63" y1="41" x2="63" y2="44" stroke="#141A16" stroke-width="0.8"/>
<ellipse cx="63" cy="47.5" rx="3.4" ry="4.5" fill="url(#gradBolaDourada)" stroke="#141A16" stroke-width="0.9"/>
<path d="M60 47.5 L61.5 46.2 L63 47.5 L64.5 46.2 L66 47.5" stroke="#8E24AA" stroke-width="1" fill="none"/>
</g>
<g>
<ellipse cx="33" cy="32" rx="3.1" ry="4.1" fill="url(#gradBolaAzul)" stroke="#141A16" stroke-width="0.9"/>
<path d="M30.2 32 Q33 33.5 35.8 32" stroke="#FFF59D" stroke-width="1.1" fill="none"/>
</g>
<g>
<ellipse cx="55" cy="31" rx="3.1" ry="4.1" fill="url(#gradBolaRoxa)" stroke="#141A16" stroke-width="0.9"/>
<path d="M52.2 31 Q55 32.5 57.8 31" stroke="#F48FB1" stroke-width="1.1" fill="none"/>
</g>
<circle class="luz-pasc-1" cx="19" cy="42" r="1.8" fill="#FFF59D"/>
<circle class="luz-pasc-2" cx="35" cy="46" r="1.8" fill="#E1BEE7"/>
<circle class="luz-pasc-1" cx="53" cy="45" r="1.8" fill="#FFF59D"/>
<circle class="luz-pasc-2" cx="68" cy="39" r="1.8" fill="#F48FB1"/>
<circle class="luz-pasc-1" cx="44" cy="21" r="1.8" fill="#FFD54F"/>
<g transform="translate(48, 7) rotate(22)">
<path d="M-2.8 -3.5 L2.8 -3.5 L1 8 C0.6 9.2 -0.6 9.2 -1 8 Z" fill="#FF7043" stroke="#141A16" stroke-width="1"/>
<path d="M-1.8 0 H1.8 M-1.2 3.5 H1.2" stroke="#E64A19" stroke-width="0.8"/>
<path d="M0 -3.5 C-2.5 -8 -4.5 -6.5 -1.2 -3.5 M0 -3.5 C0 -9 2 -9 0.6 -3.5 M0 -3.5 C2.5 -8 4.5 -6.5 1.2 -3.5" stroke="#43A047" stroke-width="1.4" fill="none" stroke-linecap="round"/>
</g>
"""
            presentes_base_natal = """
<g>
<g class="coelho-pasc">
<g class="orelha-pasc">
<ellipse cx="22.8" cy="65.5" rx="2.1" ry="6" transform="rotate(-10 22.8 65.5)" fill="#FFFFFF" stroke="#141A16" stroke-width="1.1"/>
<ellipse cx="22.8" cy="65.5" rx="1" ry="3.8" transform="rotate(-10 22.8 65.5)" fill="#F48FB1"/>
<ellipse cx="29.2" cy="65.5" rx="2.1" ry="6" transform="rotate(10 29.2 65.5)" fill="#FFFFFF" stroke="#141A16" stroke-width="1.1"/>
<ellipse cx="29.2" cy="65.5" rx="1" ry="3.8" transform="rotate(10 29.2 65.5)" fill="#F48FB1"/>
</g>
<circle cx="26" cy="73.8" r="5.5" fill="#FFFFFF" stroke="#141A16" stroke-width="1.2"/>
<circle cx="24" cy="72.8" r="1" fill="#141A16"/>
<circle cx="28" cy="72.8" r="1" fill="#141A16"/>
<polygon points="25.1,74.5 26.9,74.5 26,75.6" fill="#EC407A"/>
<path d="M24.6 76.4 Q26 77.5 27.4 76.4" stroke="#141A16" stroke-width="0.9" fill="none"/>
</g>
<g>
<ellipse cx="21" cy="81.2" rx="4.6" ry="6.2" fill="url(#gradBolaRoxa)" stroke="#141A16" stroke-width="1.2"/>
<path d="M16.8 81.2 L19 79.5 L21 81.2 L23 79.5 L25.2 81.2" stroke="#FFD54F" stroke-width="1.4" fill="none"/>
<ellipse cx="30" cy="81.6" rx="4.4" ry="5.8" fill="url(#gradBolaRosa)" stroke="#141A16" stroke-width="1.2"/>
<path d="M26 81.6 Q30 83.4 34 81.6" stroke="#FFFFFF" stroke-width="1.5" fill="none"/>
<ellipse cx="25.5" cy="83.2" rx="3.8" ry="4.6" fill="url(#gradBolaDourada)" stroke="#141A16" stroke-width="1.2"/>
</g>
<g>
<path d="M51 79.5 H70.5 L68 87.5 H53.5 Z" fill="url(#gradTronco)" stroke="#141A16" stroke-width="1.2" stroke-linejoin="round"/>
<line x1="51.5" y1="82.5" x2="70" y2="82.5" stroke="#3E2723" stroke-width="0.9"/>
<line x1="52.5" y1="85" x2="69" y2="85" stroke="#3E2723" stroke-width="0.9"/>
<ellipse cx="56" cy="77.5" rx="3" ry="4" fill="url(#gradBolaRosa)" stroke="#141A16" stroke-width="1"/>
<ellipse cx="61" cy="76.5" rx="3.2" ry="4.3" fill="url(#gradBolaDourada)" stroke="#141A16" stroke-width="1"/>
<ellipse cx="66" cy="77.5" rx="3" ry="4" fill="url(#gradBolaAzul)" stroke="#141A16" stroke-width="1"/>
<path d="M60.8 81 C58.5 79 57.5 81.5 60.8 81 C64 81.5 63 79 60.8 81 Z" fill="#EC407A" stroke="#141A16" stroke-width="0.8"/>
</g>
</g>
"""

        elif tema_arvore == "MAES":
            css_natal_ini = """
@keyframes bateCoracaoMaes { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.13); } }
@keyframes piscaMaes1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3px #FF80AB); } 50% { opacity: 0.35; filter: none; } }
@keyframes piscaMaes2 { 0%, 100% { opacity: 0.35; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3px #FFF59D); } }
.coracao-topo-maes { transform-box: fill-box; transform-origin: center; animation: bateCoracaoMaes 1.5s ease-in-out infinite; }
.flor-maes-1 { animation: piscaMaes1 1.7s ease-in-out infinite; }
.flor-maes-2 { animation: piscaMaes2 1.7s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M16 42 Q 44 50 70 40" stroke="#F48FB1" stroke-width="1.2" fill="none" opacity="0.75"/>
<g>
<circle cx="23" cy="46" r="1.8" fill="#FF80AB"/><circle cx="26.5" cy="46" r="1.8" fill="#FF80AB"/>
<circle cx="24.8" cy="44" r="1.8" fill="#FF80AB"/><circle cx="24.8" cy="48" r="1.8" fill="#FF80AB"/>
<circle cx="24.8" cy="46" r="1.4" fill="#FFD54F"/>
</g>
<g>
<circle cx="60" cy="44" r="1.8" fill="#F48FB1"/><circle cx="63.5" cy="44" r="1.8" fill="#F48FB1"/>
<circle cx="61.8" cy="42" r="1.8" fill="#F48FB1"/><circle cx="61.8" cy="46" r="1.8" fill="#F48FB1"/>
<circle cx="61.8" cy="44" r="1.4" fill="#FFD54F"/>
</g>
<g>
<circle cx="31" cy="29" r="1.6" fill="#FFFFFF"/><circle cx="34" cy="29" r="1.6" fill="#FFFFFF"/>
<circle cx="32.5" cy="27.3" r="1.6" fill="#FFFFFF"/><circle cx="32.5" cy="30.7" r="1.6" fill="#FFFFFF"/>
<circle cx="32.5" cy="29" r="1.3" fill="#FF4081"/>
</g>
<g>
<circle cx="53" cy="28" r="1.6" fill="#FF80AB"/><circle cx="56" cy="28" r="1.6" fill="#FF80AB"/>
<circle cx="54.5" cy="26.3" r="1.6" fill="#FF80AB"/><circle cx="54.5" cy="29.7" r="1.6" fill="#FF80AB"/>
<circle cx="54.5" cy="28" r="1.3" fill="#FFD54F"/>
</g>
<path d="M44 46.5 C44 44.5 41.2 44.5 41.2 46.8 C41.2 49 44 51 44 51 C44 51 46.8 49 46.8 46.8 C46.8 44.5 44 44.5 44 46.5 Z" fill="#E91E63" stroke="#141A16" stroke-width="0.7"/>
<path d="M44 19.5 C44 17.8 41.6 17.8 41.6 19.8 C41.6 21.7 44 23.4 44 23.4 C44 23.4 46.4 21.7 46.4 19.8 C46.4 17.8 44 17.8 44 19.5 Z" fill="#FF4081" stroke="#141A16" stroke-width="0.7"/>
<circle class="flor-maes-1" cx="19" cy="37" r="1.6" fill="#FFF59D"/>
<circle class="flor-maes-2" cx="35" cy="43" r="1.6" fill="#F8BBD0"/>
<circle class="flor-maes-1" cx="52" cy="42" r="1.6" fill="#FFF59D"/>
<circle class="flor-maes-2" cx="67" cy="36" r="1.6" fill="#F8BBD0"/>
<g class="coracao-topo-maes">
<path d="M48 5.2 C48 1.5 42 1.5 42 6.2 C42 10.5 48 14.5 48 14.5 C48 14.5 54 10.5 54 6.2 C54 1.5 48 1.5 48 5.2 Z" fill="url(#gradBolaRosa)" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<circle cx="45.2" cy="5.2" r="1.1" fill="#FFFFFF" opacity="0.85"/>
</g>
"""
            presentes_base_natal = """
<g>
<g>
<polygon points="18,75 31,75 27.5,87.5 21.5,87.5" fill="#F8BBD0" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<circle cx="21" cy="73.5" r="2.6" fill="#E91E63" stroke="#141A16" stroke-width="0.9"/>
<circle cx="24.5" cy="72" r="2.8" fill="#FF4081" stroke="#141A16" stroke-width="0.9"/>
<circle cx="28" cy="73.5" r="2.6" fill="#F06292" stroke="#141A16" stroke-width="0.9"/>
<circle cx="24.5" cy="72" r="1" fill="#FFD54F"/>
<path d="M24.5 80 C22.5 78.2 21.5 80.5 24.5 80 C27.5 80.5 26.5 78.2 24.5 80 Z" fill="#FFD54F" stroke="#141A16" stroke-width="0.7"/>
</g>
<g>
<rect x="54.5" y="77.5" width="13.5" height="10" rx="1.2" fill="url(#gradBolaRosa)" stroke="#141A16" stroke-width="1.2"/>
<rect x="53.5" y="75.5" width="15.5" height="2.6" rx="0.8" fill="#AD1457" stroke="#141A16" stroke-width="1.1"/>
<rect x="60" y="75.5" width="2.5" height="12" fill="#FFD54F"/>
<path d="M61.2 75.5 C58.5 72.2 57 75.5 61.2 75.5 C65.5 75.5 64 72.2 61.2 75.5 Z" fill="#FFD54F" stroke="#141A16" stroke-width="0.9"/>
</g>
</g>
"""

        elif tema_arvore == "JUNINA":
            css_natal_ini = """
@keyframes chamaFogueira { 0%, 100% { transform: scale(1) skewX(-3deg); } 50% { transform: scale(1.16) skewX(3deg); } }
@keyframes faiscaFogueira { 0% { transform: translateY(0px); opacity: 1; } 100% { transform: translateY(-9px); opacity: 0; } }
@keyframes piscaJun1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3.5px #FFEB3B); } 50% { opacity: 0.25; filter: none; } }
@keyframes piscaJun2 { 0%, 100% { opacity: 0.25; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3.5px #FF6D00); } }
.fogo-junina { transform-box: fill-box; transform-origin: bottom center; animation: chamaFogueira 0.85s ease-in-out infinite; }
.faisca-jun { animation: faiscaFogueira 1.4s ease-out infinite; }
.luz-jun-1 { animation: piscaJun1 1.3s ease-in-out infinite; }
.luz-jun-2 { animation: piscaJun2 1.3s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M19 26 Q 44 35 67 24" stroke="#141A16" stroke-width="1.2" fill="none"/>
<rect x="23" y="27.2" width="2" height="1.6" fill="#141A16"/>
<circle class="luz-jun-1" cx="24" cy="30.6" r="2.2" fill="#FFEB3B" stroke="#141A16" stroke-width="0.6"/>
<rect x="31" y="29.8" width="2" height="1.6" fill="#141A16"/>
<circle class="luz-jun-2" cx="32" cy="33.2" r="2.2" fill="#FF5252" stroke="#141A16" stroke-width="0.6"/>
<rect x="39.5" y="31.2" width="2" height="1.6" fill="#141A16"/>
<circle class="luz-jun-1" cx="40.5" cy="34.6" r="2.2" fill="#FFF59D" stroke="#141A16" stroke-width="0.6"/>
<rect x="48" y="31" width="2" height="1.6" fill="#141A16"/>
<circle class="luz-jun-2" cx="49" cy="34.4" r="2.2" fill="#40C4FF" stroke="#141A16" stroke-width="0.6"/>
<rect x="56.5" y="29.4" width="2" height="1.6" fill="#141A16"/>
<circle class="luz-jun-1" cx="57.5" cy="32.8" r="2.2" fill="#FF6D00" stroke="#141A16" stroke-width="0.6"/>
<rect x="63.5" y="26.5" width="2" height="1.6" fill="#141A16"/>
<circle class="luz-jun-2" cx="64.5" cy="29.9" r="2.2" fill="#FFEB3B" stroke="#141A16" stroke-width="0.6"/>
<path d="M14 43 Q 44 53 72 41" stroke="#141A16" stroke-width="1.2" fill="none"/>
<polygon points="16.5,44.2 22,45.8 18.8,50.5" fill="#E53935" stroke="#141A16" stroke-width="0.8"/>
<polygon points="25.5,46.8 31.2,48 28.2,52.8" fill="#FDD835" stroke="#141A16" stroke-width="0.8"/>
<polygon points="35,48.5 40.8,49 37.8,53.8" fill="#1E88E5" stroke="#141A16" stroke-width="0.8"/>
<polygon points="44.8,49 50.5,48.4 47.8,53.2" fill="#43A047" stroke="#141A16" stroke-width="0.8"/>
<polygon points="54.2,47.6 59.8,46.2 57.5,51" fill="#FF6D00" stroke="#141A16" stroke-width="0.8"/>
<polygon points="63,45 68.5,43 66.8,48" fill="#E53935" stroke="#141A16" stroke-width="0.8"/>
<g transform="rotate(-10 48 11)">
<ellipse cx="48" cy="13.2" rx="15.5" ry="3.8" fill="#FBC02D" stroke="#141A16" stroke-width="1.1"/>
<line x1="33" y1="12.5" x2="31" y2="11.8" stroke="#141A16" stroke-width="0.9"/>
<line x1="33.5" y1="14.2" x2="31.2" y2="15" stroke="#141A16" stroke-width="0.9"/>
<line x1="63" y1="12.5" x2="65" y2="11.8" stroke="#141A16" stroke-width="0.9"/>
<line x1="62.5" y1="14.2" x2="64.8" y2="15" stroke="#141A16" stroke-width="0.9"/>
<path d="M40 12.8 L42 4.2 Q48 2.8 54 4.2 L56 12.8 Z" fill="#FDD835" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<path d="M40.5 11.2 Q48 12.6 55.5 11.2" stroke="#E53935" stroke-width="1.8" fill="none"/>
<rect x="48.5" y="5.5" width="3.6" height="3.2" rx="0.4" transform="rotate(10 48.5 5.5)" fill="#E53935" stroke="#141A16" stroke-width="0.6"/>
<line x1="50.3" y1="5.5" x2="50.3" y2="8.7" stroke="#FFFFFF" stroke-width="0.6"/>
<line x1="48.5" y1="7.1" x2="52.1" y2="7.1" stroke="#FFFFFF" stroke-width="0.6"/>
</g>
"""
            presentes_base_natal = """
<g>
<g>
<rect x="18" y="83" width="14" height="3.2" rx="1.2" transform="rotate(-18 25 84.5)" fill="#5D4037" stroke="#141A16" stroke-width="1"/>
<rect x="18" y="83" width="14" height="3.2" rx="1.2" transform="rotate(18 25 84.5)" fill="#4E342E" stroke="#141A16" stroke-width="1"/>
<g class="fogo-junina">
<path d="M25 69 C19.5 75.5 19.5 82.5 25 82.5 C30.5 82.5 30.5 75.5 25 69 Z" fill="#FF6D00" stroke="#141A16" stroke-width="1"/>
<path d="M25 73.5 C22 77.5 22 82 25 82 C28 82 28 77.5 25 73.5 Z" fill="#FFD54F"/>
</g>
<circle class="faisca-jun" cx="22.5" cy="67.5" r="1" fill="#FF8F00"/>
<circle class="faisca-jun" cx="27.5" cy="66" r="0.9" fill="#FFD54F"/>
</g>
<g>
<polygon points="54,78 68,78 66,87.5 56,87.5" fill="#E53935" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<line x1="58.5" y1="78" x2="59.2" y2="87.5" stroke="#FFFFFF" stroke-width="1.5"/>
<line x1="63.5" y1="78" x2="62.8" y2="87.5" stroke="#FFFFFF" stroke-width="1.5"/>
<circle cx="56.5" cy="76.5" r="2.6" fill="#FFF9C4" stroke="#141A16" stroke-width="0.9"/>
<circle cx="61" cy="75.5" r="2.8" fill="#FFFFFF" stroke="#141A16" stroke-width="0.9"/>
<circle cx="65.5" cy="76.5" r="2.6" fill="#FFF9C4" stroke="#141A16" stroke-width="0.9"/>
<circle cx="59" cy="77.5" r="2.2" fill="#FFF59D"/>
<circle cx="63.2" cy="77.5" r="2.2" fill="#FFFFFF"/>
</g>
</g>
"""

        elif tema_arvore == "PAIS":
            css_natal_ini = """
@keyframes brilhoTrofeu { 0%, 100% { transform: scale(1); filter: drop-shadow(0 0 3px rgba(255, 213, 79, 0.8)); } 50% { transform: scale(1.1); filter: drop-shadow(0 0 6px rgba(255, 213, 79, 1)); } }
@keyframes piscaPais1 { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
@keyframes piscaPais2 { 0%, 100% { opacity: 0.35; } 50% { opacity: 1; } }
@keyframes vaporCaneca { 0% { transform: translateY(0px); opacity: 0.9; } 100% { transform: translateY(-5px); opacity: 0; } }
.trofeu-pais { transform-box: fill-box; transform-origin: bottom center; animation: brilhoTrofeu 2.2s ease-in-out infinite; }
.luz-pais-1 { animation: piscaPais1 1.7s ease-in-out infinite; }
.luz-pais-2 { animation: piscaPais2 1.7s ease-in-out infinite; }
.vapor-pais { animation: vaporCaneca 1.8s ease-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M16 42 Q 44 50 70 40" stroke="#1565C0" stroke-width="1.2" fill="none" opacity="0.7"/>
<g>
<polygon points="24,43 26.5,43 25.8,45 27.3,51.5 25.2,54 23.2,51.5 24.7,45" fill="#1565C0" stroke="#141A16" stroke-width="0.8" stroke-linejoin="round"/>
<line x1="24.2" y1="47.5" x2="26.5" y2="49" stroke="#FFD54F" stroke-width="1"/>
</g>
<g>
<polygon points="43,45 45.5,45 44.8,47 46.3,53.5 44.2,56 42.2,53.5 43.7,47" fill="#C62828" stroke="#141A16" stroke-width="0.8" stroke-linejoin="round"/>
<line x1="43.2" y1="49.5" x2="45.5" y2="51" stroke="#FFFFFF" stroke-width="1"/>
</g>
<g>
<polygon points="62,41 64.5,41 63.8,43 65.3,49.5 63.2,52 61.2,49.5 62.7,43" fill="#F9A825" stroke="#141A16" stroke-width="0.8" stroke-linejoin="round"/>
<line x1="62.2" y1="45.5" x2="64.5" y2="47" stroke="#1565C0" stroke-width="1"/>
</g>
<polygon points="32,26 33.2,28.5 36,28.9 34,30.8 34.5,33.5 32,32.2 29.5,33.5 30,30.8 28,28.9 30.8,28.5" fill="url(#gradBolaDourada)" stroke="#141A16" stroke-width="0.7"/>
<polygon points="55,25 56.2,27.5 59,27.9 57,29.8 57.5,32.5 55,31.2 52.5,32.5 53,29.8 51,27.9 53.8,27.5" fill="url(#gradBolaDourada)" stroke="#141A16" stroke-width="0.7"/>
<circle class="luz-pais-1" cx="19" cy="36" r="1.7" fill="#90CAF9"/>
<circle class="luz-pais-2" cx="35" cy="43" r="1.7" fill="#FFD54F"/>
<circle class="luz-pais-1" cx="53" cy="42" r="1.7" fill="#90CAF9"/>
<circle class="luz-pais-2" cx="68" cy="35" r="1.7" fill="#FFD54F"/>
<circle class="luz-pais-1" cx="44" cy="20" r="1.7" fill="#FFF59D"/>
<g class="trofeu-pais">
<path d="M43 4.5 H53 L51.5 10.5 C51 12.2 45 12.2 44.5 10.5 Z" fill="url(#gradBolaDourada)" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<path d="M43 5.5 C40.5 5.5 40.5 9 43.5 9" stroke="#141A16" stroke-width="1.1" fill="none"/>
<path d="M53 5.5 C55.5 5.5 55.5 9 52.5 9" stroke="#141A16" stroke-width="1.1" fill="none"/>
<rect x="46.8" y="11.8" width="2.4" height="2.4" fill="#FBC02D" stroke="#141A16" stroke-width="0.9"/>
<rect x="44.2" y="14.2" width="7.6" height="2" rx="0.6" fill="#3E2723" stroke="#141A16" stroke-width="0.9"/>
</g>
"""
            presentes_base_natal = """
<g>
<g>
<path d="M28 77.5 H30.5 C31.8 77.5 31.8 84 30.5 84 H28" stroke="#141A16" stroke-width="1.2" fill="none"/>
<rect x="20" y="75.5" width="8.5" height="12" rx="1.2" fill="url(#gradBolaAzul)" stroke="#141A16" stroke-width="1.2"/>
<path d="M19.5 75.5 C19.5 73.2 22.5 73 24.2 74 C26 73 29 73.2 29 75.5 Z" fill="#FFFFFF" stroke="#141A16" stroke-width="0.9"/>
<polygon points="24.2,79 25,80.6 26.8,80.8 25.5,82 25.8,83.8 24.2,82.9 22.6,83.8 22.9,82 21.6,80.8 23.4,80.6" fill="#FFD54F"/>
<path class="vapor-pais" d="M22.5 71 Q21.5 69 22.5 67" stroke="#FFFFFF" stroke-width="1.1" fill="none" stroke-linecap="round"/>
<path class="vapor-pais" d="M25.8 71 Q26.8 69 25.8 67" stroke="#FFFFFF" stroke-width="1.1" fill="none" stroke-linecap="round"/>
</g>
<g>
<rect x="54.5" y="77.5" width="13.5" height="10" rx="1.2" fill="url(#gradBolaAzul)" stroke="#141A16" stroke-width="1.2"/>
<rect x="53.5" y="75.5" width="15.5" height="2.6" rx="0.8" fill="#0D47A1" stroke="#141A16" stroke-width="1.1"/>
<rect x="60" y="75.5" width="2.5" height="12" fill="#FFD54F"/>
<polygon points="57.5,73.5 61.2,75.5 57.5,77.2" fill="#FFD54F" stroke="#141A16" stroke-width="0.8"/>
<polygon points="65,73.5 61.2,75.5 65,77.2" fill="#FFD54F" stroke="#141A16" stroke-width="0.8"/>
<circle cx="61.2" cy="75.5" r="1.2" fill="#FFF9C4" stroke="#141A16" stroke-width="0.7"/>
</g>
</g>
"""

        elif tema_arvore == "FARROUPILHA":
            css_natal_ini = """
@keyframes piscaRS1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3px #FFEB3B); } 50% { opacity: 0.3; filter: none; } }
@keyframes piscaRS2 { 0%, 100% { opacity: 0.3; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3px #FF5252); } }
@keyframes fumacaMate { 0% { transform: translateY(0px); opacity: 0.9; } 100% { transform: translateY(-6px); opacity: 0; } }
@keyframes tremulaBandeiraRS { 0%, 100% { transform: skewY(0deg); } 50% { transform: skewY(-4deg); } }
.luz-rs-1 { animation: piscaRS1 1.5s ease-in-out infinite; }
.luz-rs-2 { animation: piscaRS2 1.5s ease-in-out infinite; }
.fumaca-chimarrao { animation: fumacaMate 1.9s ease-out infinite; }
.bandeira-rs { transform-box: fill-box; transform-origin: left center; animation: tremulaBandeiraRS 1.8s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M15 41 Q 44 50 71 39" stroke="#2E7D32" stroke-width="1.6" fill="none" stroke-linecap="round"/>
<path d="M15 42.8 Q 44 51.8 71 40.8" stroke="#D32F2F" stroke-width="1.6" fill="none" stroke-linecap="round"/>
<path d="M15 44.6 Q 44 53.6 71 42.6" stroke="#FBC02D" stroke-width="1.6" fill="none" stroke-linecap="round"/>
<path d="M21 26 Q 44 33 65 25" stroke="#D32F2F" stroke-width="1.4" fill="none" stroke-linecap="round"/>
<path d="M21 27.6 Q 44 34.6 65 26.6" stroke="#FBC02D" stroke-width="1.4" fill="none" stroke-linecap="round"/>
<g>
<polygon points="39.5,53 48.5,53 44,61" fill="#D32F2F" stroke="#141A16" stroke-width="1" stroke-linejoin="round"/>
<polygon points="41.5,55 46.5,55 44,59" fill="#B71C1C"/>
<circle cx="44" cy="53.5" r="1.6" fill="#FFD54F" stroke="#141A16" stroke-width="0.7"/>
</g>
<circle class="luz-rs-1" cx="21" cy="46.5" r="2" fill="#2E7D32" stroke="#141A16" stroke-width="0.5"/>
<circle class="luz-rs-2" cx="31" cy="49.5" r="2" fill="#D32F2F" stroke="#141A16" stroke-width="0.5"/>
<circle class="luz-rs-1" cx="56.5" cy="48.5" r="2" fill="#FFD54F" stroke="#141A16" stroke-width="0.5"/>
<circle class="luz-rs-2" cx="66" cy="45" r="2" fill="#2E7D32" stroke="#141A16" stroke-width="0.5"/>
<circle class="luz-rs-2" cx="28" cy="30.5" r="1.9" fill="#D32F2F" stroke="#141A16" stroke-width="0.5"/>
<circle class="luz-rs-1" cx="44" cy="32.5" r="2" fill="#FFD54F" stroke="#141A16" stroke-width="0.5"/>
<circle class="luz-rs-2" cx="59" cy="29.5" r="1.9" fill="#2E7D32" stroke="#141A16" stroke-width="0.5"/>
<polygon points="34,19 35.1,21.2 37.5,21.5 35.7,23.2 36.1,25.6 34,24.4 31.9,25.6 32.3,23.2 30.5,21.5 32.9,21.2" fill="#FFD54F" stroke="#141A16" stroke-width="0.6"/>
<polygon points="53,18 54.1,20.2 56.5,20.5 54.7,22.2 55.1,24.6 53,23.4 50.9,24.6 51.3,22.2 49.5,20.5 51.9,20.2" fill="#D32F2F" stroke="#141A16" stroke-width="0.6"/>
<g transform="rotate(-7 48 11)">
<ellipse cx="48" cy="12.8" rx="15" ry="2.8" fill="#3E2723" stroke="#141A16" stroke-width="1.1"/>
<path d="M40.5 12.5 L41.5 5.2 Q48 4.2 54.5 5.2 L55.5 12.5 Z" fill="#4E342E" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<path d="M40.8 11 Q48 12.2 55.2 11" stroke="#D32F2F" stroke-width="1.6" fill="none"/>
<path d="M41 14.5 Q48 19 55 14.5" stroke="#141A16" stroke-width="0.9" fill="none"/>
</g>
"""
            presentes_base_natal = """
<g>
<g>
<rect x="16" y="74.5" width="5.2" height="13" rx="1" fill="#B0BEC5" stroke="#141A16" stroke-width="1.1"/>
<rect x="16.5" y="72.5" width="4.2" height="2" rx="0.5" fill="#D32F2F" stroke="#141A16" stroke-width="0.8"/>
<path d="M16 77 H14.5 V83 H16" stroke="#141A16" stroke-width="1" fill="none"/>
<path d="M24.5 76.5 H31.5 C33.5 79.5 33 84.5 30.5 86.2 L31.2 87.5 H24.8 L25.5 86.2 C23 84.5 22.5 79.5 24.5 76.5 Z" fill="#6D4C41" stroke="#141A16" stroke-width="1.2" stroke-linejoin="round"/>
<ellipse cx="28" cy="76.5" rx="3.8" ry="1.4" fill="#43A047" stroke="#141A16" stroke-width="0.9"/>
<line x1="29.2" y1="76.2" x2="33.5" y2="69" stroke="#CFD8DC" stroke-width="1.6" stroke-linecap="round"/>
<circle cx="33.5" cy="69" r="1" fill="#FFD54F" stroke="#141A16" stroke-width="0.5"/>
<path class="fumaca-chimarrao" d="M26.2 73.5 Q25 71.5 26.2 69.5" stroke="#FFFFFF" stroke-width="1.1" fill="none" stroke-linecap="round"/>
</g>
<g>
<line x1="54.5" y1="71.5" x2="54.5" y2="87.5" stroke="#3E2723" stroke-width="1.5" stroke-linecap="round"/>
<circle cx="54.5" cy="71.2" r="1.2" fill="#FFD54F" stroke="#141A16" stroke-width="0.6"/>
<g class="bandeira-rs">
<rect x="55" y="72.5" width="15" height="9.8" rx="0.6" fill="#D32F2F" stroke="#141A16" stroke-width="1.1"/>
<polygon points="55,72.5 64.5,72.5 55,79.5" fill="#2E7D32"/>
<polygon points="60.5,82.3 70,82.3 70,75.3" fill="#FDD835"/>
<ellipse cx="62.5" cy="77.4" rx="1.5" ry="2" fill="#FFFFFF" stroke="#141A16" stroke-width="0.5"/>
<rect x="55" y="72.5" width="15" height="9.8" rx="0.6" fill="none" stroke="#141A16" stroke-width="1.1"/>
</g>
</g>
</g>
"""

        elif tema_arvore == "DIA_ARVORE":
            css_natal_ini = """
@keyframes vagaLume1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3px #FFF59D); } 50% { opacity: 0.25; filter: none; } }
@keyframes vagaLume2 { 0%, 100% { opacity: 0.25; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3px #B9F6CA); } }
@keyframes bateAsaEsq { 0%, 100% { transform: scaleX(1); } 50% { transform: scaleX(0.32); } }
@keyframes bateAsaDir { 0%, 100% { transform: scaleX(1); } 50% { transform: scaleX(0.32); } }
@keyframes flutuaBorb1 { 0%, 100% { transform: translate(0px, 0px) rotate(-10deg); } 50% { transform: translate(1.5px, -2.5px) rotate(-4deg); } }
@keyframes flutuaBorb2 { 0%, 100% { transform: translate(0px, 0px) rotate(12deg); } 50% { transform: translate(-1.5px, -2.5px) rotate(6deg); } }
@keyframes gotaRegador { 0% { transform: translateY(0px); opacity: 1; } 100% { transform: translateY(5px); opacity: 0; } }
.vagalume-1 { animation: vagaLume1 1.6s ease-in-out infinite; }
.vagalume-2 { animation: vagaLume2 1.6s ease-in-out infinite; }
.asa-esq { transform-box: fill-box; transform-origin: right center; animation: bateAsaEsq 0.55s ease-in-out infinite; }
.asa-dir { transform-box: fill-box; transform-origin: left center; animation: bateAsaDir 0.55s ease-in-out infinite; }
.borb-1 { transform-box: fill-box; transform-origin: center; animation: flutuaBorb1 2.2s ease-in-out infinite; }
.borb-2 { transform-box: fill-box; transform-origin: center; animation: flutuaBorb2 2.4s ease-in-out infinite; }
.gota-arv { animation: gotaRegador 1.2s ease-in infinite; }
"""
            enfeites_copa_natal = """
<g>
<circle cx="24" cy="45" r="3" fill="#E53935" stroke="#141A16" stroke-width="0.9"/>
<path d="M24 42 Q26.5 40 27.5 41.8" stroke="#43A047" stroke-width="1.4" fill="none" stroke-linecap="round"/>
<circle cx="23" cy="44" r="0.8" fill="#FFCDD2"/>
</g>
<g>
<circle cx="63" cy="43" r="3" fill="#E53935" stroke="#141A16" stroke-width="0.9"/>
<path d="M63 40 Q65.5 38 66.5 39.8" stroke="#43A047" stroke-width="1.4" fill="none" stroke-linecap="round"/>
<circle cx="62" cy="42" r="0.8" fill="#FFCDD2"/>
</g>
<g>
<circle cx="33" cy="28" r="2.7" fill="#E53935" stroke="#141A16" stroke-width="0.9"/>
<path d="M33 25.3 Q35.2 23.5 36.2 25" stroke="#43A047" stroke-width="1.3" fill="none" stroke-linecap="round"/>
</g>
<g>
<circle cx="55" cy="27" r="2.7" fill="#E53935" stroke="#141A16" stroke-width="0.9"/>
<path d="M55 24.3 Q57.2 22.5 58.2 24" stroke="#43A047" stroke-width="1.3" fill="none" stroke-linecap="round"/>
</g>
<g>
<circle cx="34" cy="46" r="1.6" fill="#FFFFFF"/><circle cx="37" cy="46" r="1.6" fill="#FFFFFF"/>
<circle cx="35.5" cy="44.4" r="1.6" fill="#FFFFFF"/><circle cx="35.5" cy="47.6" r="1.6" fill="#FFFFFF"/>
<circle cx="35.5" cy="46" r="1.3" fill="#FFD54F"/>
</g>
<g>
<circle cx="50" cy="45" r="1.6" fill="#FFF9C4"/><circle cx="53" cy="45" r="1.6" fill="#FFF9C4"/>
<circle cx="51.5" cy="43.4" r="1.6" fill="#FFF9C4"/><circle cx="51.5" cy="46.6" r="1.6" fill="#FFF9C4"/>
<circle cx="51.5" cy="45" r="1.3" fill="#FF8F00"/>
</g>
<circle class="vagalume-1" cx="19" cy="36" r="1.8" fill="#FFF59D"/>
<circle class="vagalume-2" cx="44" cy="36" r="1.8" fill="#B9F6CA"/>
<circle class="vagalume-1" cx="68" cy="34" r="1.8" fill="#FFF59D"/>
<g class="borb-1">
<g class="asa-esq">
<path d="M47 9.5 C42 4.5 38.5 7.5 41.5 11.2 C39 12.8 41.5 15.8 47 12.5 Z" fill="#FF8F00" stroke="#141A16" stroke-width="0.9" stroke-linejoin="round"/>
<circle cx="42.5" cy="8.5" r="1" fill="#FFF59D"/>
</g>
<g class="asa-dir">
<path d="M48.5 9.5 C53.5 4.5 57 7.5 54 11.2 C56.5 12.8 54 15.8 48.5 12.5 Z" fill="#FF8F00" stroke="#141A16" stroke-width="0.9" stroke-linejoin="round"/>
<circle cx="53" cy="8.5" r="1" fill="#FFF59D"/>
</g>
<line x1="47.7" y1="7.5" x2="47.7" y2="14" stroke="#141A16" stroke-width="1.3" stroke-linecap="round"/>
<path d="M47.3 7.5 Q45.8 5.2 44.8 5.5 M48.1 7.5 Q49.6 5.2 50.6 5.5" stroke="#141A16" stroke-width="0.7" fill="none"/>
</g>
<g class="borb-2">
<g class="asa-esq">
<path d="M67 16 C63 12 60.2 14.5 62.6 17.4 C60.6 18.8 62.6 21.2 67 18.5 Z" fill="#29B6F6" stroke="#141A16" stroke-width="0.85" stroke-linejoin="round"/>
</g>
<g class="asa-dir">
<path d="M68.2 16 C72.2 12 75 14.5 72.6 17.4 C74.6 18.8 72.6 21.2 68.2 18.5 Z" fill="#29B6F6" stroke="#141A16" stroke-width="0.85" stroke-linejoin="round"/>
</g>
<line x1="67.6" y1="14.5" x2="67.6" y2="19.8" stroke="#141A16" stroke-width="1.2" stroke-linecap="round"/>
<path d="M67.2 14.5 Q66 12.6 65.2 12.9 M68 14.5 Q69.2 12.6 70 12.9" stroke="#141A16" stroke-width="0.65" fill="none"/>
</g>
<g class="borb-2">
<g class="asa-esq">
<path d="M18 19 C14.5 15.5 12 17.8 14.2 20.3 C12.4 21.5 14.2 23.6 18 21.2 Z" fill="#FDD835" stroke="#141A16" stroke-width="0.85" stroke-linejoin="round"/>
</g>
<g class="asa-dir">
<path d="M19.1 19 C22.6 15.5 25.1 17.8 22.9 20.3 C24.7 21.5 22.9 23.6 19.1 21.2 Z" fill="#FDD835" stroke="#141A16" stroke-width="0.85" stroke-linejoin="round"/>
</g>
<line x1="18.5" y1="17.6" x2="18.5" y2="22.4" stroke="#141A16" stroke-width="1.1" stroke-linecap="round"/>
<path d="M18.2 17.6 Q17.1 16 16.4 16.2 M18.9 17.6 Q20 16 20.7 16.2" stroke="#141A16" stroke-width="0.6" fill="none"/>
</g>
"""
            presentes_base_natal = """
<g>
<g>
<polygon points="18.5,79.5 29.5,79.5 28,87.5 20,87.5" fill="#D84315" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<rect x="17.5" y="77.8" width="13" height="2.2" rx="0.6" fill="#BF360C" stroke="#141A16" stroke-width="1"/>
<line x1="24" y1="77.8" x2="24" y2="71" stroke="#2E7D32" stroke-width="1.5" stroke-linecap="round"/>
<ellipse cx="20.8" cy="72.5" rx="3.2" ry="1.8" transform="rotate(-25 20.8 72.5)" fill="#66BB6A" stroke="#141A16" stroke-width="0.9"/>
<ellipse cx="27.2" cy="72.5" rx="3.2" ry="1.8" transform="rotate(25 27.2 72.5)" fill="#43A047" stroke="#141A16" stroke-width="0.9"/>
</g>
<g>
<rect x="57.5" y="79" width="10.5" height="8.5" rx="1.4" fill="url(#gradBolaAzul)" stroke="#141A16" stroke-width="1.2"/>
<path d="M68 80 H70.5 C72 80 72 86 70.5 86 H68" stroke="#141A16" stroke-width="1.2" fill="none"/>
<line x1="57.5" y1="83.5" x2="52.5" y2="78.5" stroke="#1E88E5" stroke-width="2" stroke-linecap="round"/>
<ellipse cx="52" cy="78" rx="1.5" ry="2.2" transform="rotate(-35 52 78)" fill="#90CAF9" stroke="#141A16" stroke-width="0.8"/>
<circle class="gota-arv" cx="49.5" cy="80.5" r="1.1" fill="#40C4FF"/>
<circle class="gota-arv" cx="48" cy="83.5" r="1.1" fill="#40C4FF"/>
</g>
</g>
"""

        elif tema_arvore == "CRIANCAS":
            css_natal_ini = """
@keyframes balancoInfantil { 0%, 100% { transform: rotate(-7deg); } 50% { transform: rotate(7deg); } }
@keyframes giraCatavento { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
@keyframes voaPipa { 0%, 100% { transform: translate(0px, 0px) rotate(14deg); } 50% { transform: translate(1.8px, -2.5px) rotate(20deg); } }
@keyframes piscaCr1 { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
@keyframes piscaCr2 { 0%, 100% { opacity: 0.35; } 50% { opacity: 1; } }
.balanco-criancas { transform-box: fill-box; transform-origin: top center; animation: balancoInfantil 2.2s ease-in-out infinite; }
.catavento-cr { transform-box: fill-box; transform-origin: center; animation: giraCatavento 4s linear infinite; }
.pipa-cr { transform-box: fill-box; transform-origin: center; animation: voaPipa 2.1s ease-in-out infinite; }
.luz-cr-1 { animation: piscaCr1 1.5s ease-in-out infinite; }
.luz-cr-2 { animation: piscaCr2 1.5s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<polygon points="24,42 25.3,44.7 28.3,45.1 26.1,47.2 26.6,50.2 24,48.8 21.4,50.2 21.9,47.2 19.7,45.1 22.7,44.7" fill="#FFEB3B" stroke="#141A16" stroke-width="0.7"/>
<polygon points="62,40 63.3,42.7 66.3,43.1 64.1,45.2 64.6,48.2 62,46.8 59.4,48.2 59.9,45.2 57.7,43.1 60.7,42.7" fill="#40C4FF" stroke="#141A16" stroke-width="0.7"/>
<polygon points="33,27 34.1,29.3 36.6,29.7 34.8,31.4 35.2,33.9 33,32.7 30.8,33.9 31.2,31.4 29.4,29.7 31.9,29.3" fill="#FF4081" stroke="#141A16" stroke-width="0.7"/>
<polygon points="55,26 56.1,28.3 58.6,28.7 56.8,30.4 57.2,32.9 55,31.7 52.8,32.9 53.2,30.4 51.4,28.7 53.9,28.3" fill="#69F0AE" stroke="#141A16" stroke-width="0.7"/>
<circle class="luz-cr-1" cx="19" cy="36" r="1.7" fill="#FF5252"/>
<circle class="luz-cr-2" cx="44" cy="39" r="1.7" fill="#FFEB3B"/>
<circle class="luz-cr-1" cx="68" cy="35" r="1.7" fill="#FF4081"/>
<g>
<line x1="39" y1="8.5" x2="39" y2="16.5" stroke="#5D4037" stroke-width="1.4" stroke-linecap="round"/>
<g class="catavento-cr">
<polygon points="39,8.5 39,2.2 43.2,5.3" fill="#E53935" stroke="#141A16" stroke-width="0.7" stroke-linejoin="round"/>
<polygon points="39,8.5 45.3,8.5 42.2,12.7" fill="#FDD835" stroke="#141A16" stroke-width="0.7" stroke-linejoin="round"/>
<polygon points="39,8.5 39,14.8 34.8,11.7" fill="#1E88E5" stroke="#141A16" stroke-width="0.7" stroke-linejoin="round"/>
<polygon points="39,8.5 32.7,8.5 35.8,4.3" fill="#43A047" stroke="#141A16" stroke-width="0.7" stroke-linejoin="round"/>
<circle cx="39" cy="8.5" r="1.2" fill="#FFFFFF" stroke="#141A16" stroke-width="0.7"/>
</g>
</g>
<g>
<path d="M56 36 Q65 25 73 12" stroke="#141A16" stroke-width="0.75" fill="none" stroke-dasharray="1.6,1.1"/>
<g class="pipa-cr">
<polygon points="73,3 78.2,9 73,16.5 67.8,9" fill="#FFEB3B" stroke="#141A16" stroke-width="0.95" stroke-linejoin="round"/>
<polygon points="73,3 78.2,9 73,9" fill="#E53935"/>
<polygon points="73,9 67.8,9 73,16.5" fill="#1E88E5"/>
<line x1="67.8" y1="9" x2="78.2" y2="9" stroke="#141A16" stroke-width="0.75"/>
<line x1="73" y1="3" x2="73" y2="16.5" stroke="#141A16" stroke-width="0.75"/>
<path d="M73 16.5 Q75.8 19.8 72.5 23 Q70.2 25.8 73.5 28.5" stroke="#141A16" stroke-width="0.75" fill="none"/>
<line x1="72.4" y1="19.5" x2="75.4" y2="20.2" stroke="#E53935" stroke-width="1.4"/>
<line x1="70.8" y1="23" x2="73.8" y2="23.4" stroke="#43A047" stroke-width="1.4"/>
<line x1="71.4" y1="26.2" x2="74.4" y2="26.6" stroke="#FF4081" stroke-width="1.4"/>
</g>
</g>
"""
            presentes_base_natal = """
<g>
<g class="balanco-criancas">
<line x1="20" y1="53" x2="20" y2="78" stroke="#5D4037" stroke-width="1"/>
<line x1="27" y1="53" x2="27" y2="78" stroke="#5D4037" stroke-width="1"/>
<rect x="18" y="77.5" width="11" height="2.4" rx="0.8" fill="#E53935" stroke="#141A16" stroke-width="0.9"/>
</g>
<g>
<rect x="52" y="79" width="9.5" height="8.5" rx="1" fill="url(#gradPresenteVermelho)" stroke="#141A16" stroke-width="1.1"/>
<rect x="51.2" y="77.4" width="11" height="2" rx="0.6" fill="#C62828" stroke="#141A16" stroke-width="0.9"/>
<rect x="55.8" y="77.4" width="1.9" height="10" fill="#FFD54F"/>
<path d="M56.7 77.4 C54.7 75 53.6 77.4 56.7 77.4 C59.8 77.4 58.7 75 56.7 77.4 Z" fill="#FFD54F" stroke="#141A16" stroke-width="0.75"/>
<rect x="61.5" y="77" width="10.5" height="10.5" rx="1.1" fill="url(#gradBolaAzul)" stroke="#141A16" stroke-width="1.15"/>
<rect x="60.6" y="75.2" width="12.3" height="2.3" rx="0.7" fill="#1565C0" stroke="#141A16" stroke-width="1"/>
<rect x="65.7" y="75.2" width="2.1" height="12.2" fill="#FFFFFF"/>
<path d="M66.7 75.2 C64.4 72.4 63.1 75.2 66.7 75.2 C70.3 75.2 69 72.4 66.7 75.2 Z" fill="#FFFFFF" stroke="#141A16" stroke-width="0.8"/>
</g>
</g>
"""

        elif tema_arvore == "OUTUBRO_ROSA":
            css_natal_ini = """
@keyframes pulsaLacoRosa { 0%, 100% { transform: scale(1); filter: drop-shadow(0 0 3px rgba(255, 128, 171, 0.8)); } 50% { transform: scale(1.1); filter: drop-shadow(0 0 6px rgba(255, 64, 129, 1)); } }
@keyframes piscaRosa1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3px #FF80AB); } 50% { opacity: 0.3; filter: none; } }
@keyframes piscaRosa2 { 0%, 100% { opacity: 0.3; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3px #FFF59D); } }
.laco-topo-rosa { transform-box: fill-box; transform-origin: center; animation: pulsaLacoRosa 2s ease-in-out infinite; }
.luz-rosa-1 { animation: piscaRosa1 1.6s ease-in-out infinite; }
.luz-rosa-2 { animation: piscaRosa2 1.6s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M16 42 Q 44 50 70 40" stroke="#F48FB1" stroke-width="1.3" fill="none"/>
<path d="M21 27 Q 44 34 65 25" stroke="#FF80AB" stroke-width="1.1" fill="none"/>
<g transform="translate(24, 45)">
<circle cx="0" cy="0" r="3.4" fill="#141A16"/>
<circle cx="0" cy="-1.7" r="1.5" fill="#FF80AB"/><circle cx="1.6" cy="-0.5" r="1.5" fill="#FF80AB"/>
<circle cx="1" cy="1.4" r="1.5" fill="#FF80AB"/><circle cx="-1" cy="1.4" r="1.5" fill="#FF80AB"/>
<circle cx="-1.6" cy="-0.5" r="1.5" fill="#FF80AB"/><circle cx="0" cy="0" r="1.1" fill="#FFF59D"/>
</g>
<g transform="translate(62, 43)">
<circle cx="0" cy="0" r="3.4" fill="#141A16"/>
<circle cx="0" cy="-1.7" r="1.5" fill="#F48FB1"/><circle cx="1.6" cy="-0.5" r="1.5" fill="#F48FB1"/>
<circle cx="1" cy="1.4" r="1.5" fill="#F48FB1"/><circle cx="-1" cy="1.4" r="1.5" fill="#F48FB1"/>
<circle cx="-1.6" cy="-0.5" r="1.5" fill="#F48FB1"/><circle cx="0" cy="0" r="1.1" fill="#FFF59D"/>
</g>
<g transform="translate(32, 29)">
<circle cx="0" cy="0" r="3.1" fill="#141A16"/>
<circle cx="0" cy="-1.5" r="1.35" fill="#FFFFFF"/><circle cx="1.4" cy="-0.4" r="1.35" fill="#FFFFFF"/>
<circle cx="0.9" cy="1.2" r="1.35" fill="#FFFFFF"/><circle cx="-0.9" cy="1.2" r="1.35" fill="#FFFFFF"/>
<circle cx="-1.4" cy="-0.4" r="1.35" fill="#FFFFFF"/><circle cx="0" cy="0" r="1" fill="#FF4081"/>
</g>
<g transform="translate(55, 28)">
<circle cx="0" cy="0" r="3.1" fill="#141A16"/>
<circle cx="0" cy="-1.5" r="1.35" fill="#FF80AB"/><circle cx="1.4" cy="-0.4" r="1.35" fill="#FF80AB"/>
<circle cx="0.9" cy="1.2" r="1.35" fill="#FF80AB"/><circle cx="-0.9" cy="1.2" r="1.35" fill="#FF80AB"/>
<circle cx="-1.4" cy="-0.4" r="1.35" fill="#FF80AB"/><circle cx="0" cy="0" r="1" fill="#FFF59D"/>
</g>
<path d="M44 45.5 C44 43.6 41.3 43.6 41.3 45.9 C41.3 48 44 49.8 44 49.8 C44 49.8 46.7 48 46.7 45.9 C46.7 43.6 44 43.6 44 45.5 Z" fill="#FF4081" stroke="#141A16" stroke-width="0.7"/>
<circle class="luz-rosa-1" cx="19" cy="36" r="1.7" fill="#F8BBD0" stroke="#141A16" stroke-width="0.4"/>
<circle class="luz-rosa-2" cx="35" cy="44" r="1.7" fill="#FFF59D" stroke="#141A16" stroke-width="0.4"/>
<circle class="luz-rosa-1" cx="53" cy="43" r="1.7" fill="#FF80AB" stroke="#141A16" stroke-width="0.4"/>
<circle class="luz-rosa-2" cx="68" cy="35" r="1.7" fill="#FFF59D" stroke="#141A16" stroke-width="0.4"/>
<circle class="luz-rosa-1" cx="44" cy="20" r="1.7" fill="#FF80AB"/>
<g class="laco-topo-rosa">
<path d="M44.5 16.5 L50.8 7.5 C52.2 5.2 51.2 2.5 48.5 2.5 C45.8 2.5 44.8 5.2 46.2 7.5 L52.5 16.5" fill="none" stroke="#141A16" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M44.5 16.5 L50.8 7.5 C52.2 5.2 51.2 2.5 48.5 2.5 C45.8 2.5 44.8 5.2 46.2 7.5 L52.5 16.5" fill="none" stroke="#FF4081" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>
</g>
"""
            presentes_base_natal = """
<g>
<g>
<polygon points="18.5,79.5 29.5,79.5 28,87.5 20,87.5" fill="#F8BBD0" stroke="#141A16" stroke-width="1.1" stroke-linejoin="round"/>
<circle cx="21.5" cy="77.5" r="2.3" fill="#E91E63" stroke="#141A16" stroke-width="0.8"/>
<circle cx="24" cy="76" r="2.5" fill="#FF4081" stroke="#141A16" stroke-width="0.8"/>
<circle cx="26.5" cy="77.5" r="2.3" fill="#F06292" stroke="#141A16" stroke-width="0.8"/>
<circle cx="24" cy="83.5" r="1.4" fill="#E91E63"/>
</g>
<g>
<rect x="54.5" y="77.5" width="13.5" height="10" rx="1.2" fill="url(#gradBolaRosa)" stroke="#141A16" stroke-width="1.2"/>
<rect x="53.5" y="75.5" width="15.5" height="2.6" rx="0.8" fill="#AD1457" stroke="#141A16" stroke-width="1.1"/>
<rect x="60" y="75.5" width="2.5" height="12" fill="#FFFFFF"/>
<path d="M61.2 75.5 C58.5 72.2 57 75.5 61.2 75.5 C65.5 75.5 64 72.2 61.2 75.5 Z" fill="#FFFFFF" stroke="#141A16" stroke-width="0.9"/>
</g>
</g>
"""

        elif tema_arvore == "NOVEMBRO_AZUL":
            css_natal_ini = """
@keyframes pulsaLacoAzul { 0%, 100% { transform: scale(1); filter: drop-shadow(0 0 3px rgba(64, 196, 255, 0.8)); } 50% { transform: scale(1.1); filter: drop-shadow(0 0 6px rgba(30, 136, 229, 1)); } }
@keyframes piscaAzul1 { 0%, 100% { opacity: 1; filter: drop-shadow(0 0 3px #40C4FF); } 50% { opacity: 0.3; filter: none; } }
@keyframes piscaAzul2 { 0%, 100% { opacity: 0.3; filter: none; } 50% { opacity: 1; filter: drop-shadow(0 0 3px #FFF59D); } }
.laco-topo-azul { transform-box: fill-box; transform-origin: center; animation: pulsaLacoAzul 2s ease-in-out infinite; }
.luz-azul-1 { animation: piscaAzul1 1.6s ease-in-out infinite; }
.luz-azul-2 { animation: piscaAzul2 1.6s ease-in-out infinite; }
"""
            enfeites_copa_natal = """
<path d="M16 42 Q 44 50 70 40" stroke="#64B5F6" stroke-width="1.4" fill="none"/>
<path d="M21 27 Q 44 34 65 25" stroke="#40C4FF" stroke-width="1.2" fill="none"/>
<polygon points="24,42 25.2,44.4 27.8,44.8 25.9,46.6 26.3,49.2 24,48 21.7,49.2 22.1,46.6 20.2,44.8 22.8,44.4" fill="#40C4FF" stroke="#141A16" stroke-width="0.7"/>
<polygon points="62,40 63.2,42.4 65.8,42.8 63.9,44.6 64.3,47.2 62,46 59.7,47.2 60.1,44.6 58.2,42.8 60.8,42.4" fill="#1E88E5" stroke="#141A16" stroke-width="0.7"/>
<polygon points="32,26 33.1,28.2 35.5,28.5 33.7,30.2 34.1,32.6 32,31.4 29.9,32.6 30.3,30.2 28.5,28.5 30.9,28.2" fill="#FFD54F" stroke="#141A16" stroke-width="0.7"/>
<polygon points="55,25 56.1,27.2 58.5,27.5 56.7,29.2 57.1,31.6 55,30.4 52.9,31.6 53.3,29.2 51.5,27.5 53.9,27.2" fill="#90CAF9" stroke="#141A16" stroke-width="0.7"/>
<circle class="luz-azul-1" cx="19" cy="36" r="1.8" fill="#90CAF9" stroke="#141A16" stroke-width="0.4"/>
<circle class="luz-azul-2" cx="35" cy="44" r="1.8" fill="#FFF59D" stroke="#141A16" stroke-width="0.4"/>
<circle class="luz-azul-1" cx="53" cy="43" r="1.8" fill="#40C4FF" stroke="#141A16" stroke-width="0.4"/>
<circle class="luz-azul-2" cx="68" cy="35" r="1.8" fill="#FFF59D" stroke="#141A16" stroke-width="0.4"/>
<circle class="luz-azul-1" cx="44" cy="20" r="1.8" fill="#40C4FF"/>
<g class="laco-topo-azul">
<path d="M44.5 16.5 L50.8 7.5 C52.2 5.2 51.2 2.5 48.5 2.5 C45.8 2.5 44.8 5.2 46.2 7.5 L52.5 16.5" fill="none" stroke="#141A16" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M44.5 16.5 L50.8 7.5 C52.2 5.2 51.2 2.5 48.5 2.5 C45.8 2.5 44.8 5.2 46.2 7.5 L52.5 16.5" fill="none" stroke="#1E88E5" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>
</g>
"""
            presentes_base_natal = """
<g>
<path d="M44 61.5 C42 57.5 35.5 57.8 33 62 C31.4 64.6 29.2 63.8 29.5 61.6 C29.8 59.8 27.2 59.4 26.8 62 C26.2 65.8 30.2 69.5 35.8 68.8 C39.8 68.3 42.5 66.2 44 64.4 C45.5 66.2 48.2 68.3 52.2 68.8 C57.8 69.5 61.8 65.8 61.2 62 C60.8 59.4 58.2 59.8 58.5 61.6 C58.8 63.8 56.6 64.6 55 62 C52.5 57.8 46 57.5 44 61.5 Z" fill="#181818" stroke="#FFFFFF" stroke-width="0.75" stroke-linejoin="round"/>
<g>
<path d="M24 78.5 C24 75.5 19.5 75.5 19.5 79.2 C19.5 82.8 24 86 24 86 C24 86 28.5 82.8 28.5 79.2 C28.5 75.5 24 75.5 24 78.5 Z" fill="#1E88E5" stroke="#141A16" stroke-width="1.1"/>
</g>
<g>
<rect x="54.5" y="77.5" width="13.5" height="10" rx="1.2" fill="url(#gradBolaAzul)" stroke="#141A16" stroke-width="1.2"/>
<rect x="53.5" y="75.5" width="15.5" height="2.6" rx="0.8" fill="#0D47A1" stroke="#141A16" stroke-width="1.1"/>
<rect x="60" y="75.5" width="2.5" height="12" fill="#FFFFFF"/>
<path d="M61.2 75.5 C58.5 72.2 57 75.5 61.2 75.5 C65.5 75.5 64 72.2 61.2 75.5 Z" fill="#FFFFFF" stroke="#141A16" stroke-width="0.9"/>
</g>
</g>
"""
            
        html_saudacao_grano = textwrap.dedent(f"""
<style>
{css_natal_ini}
@keyframes pulsoVivoGrano {{
    0%, 100% {{ transform: scale(1); opacity: 1; }}
    50% {{ transform: scale(1.32); opacity: 0.55; }}
}}
@keyframes chacoalhadaCopaGrano {{
    0%   {{ transform: rotate(0deg) skewX(0deg); }}
    12%  {{ transform: rotate(4.8deg) skewX(-2.2deg); }}
    18%  {{ transform: rotate(2.2deg) skewX(1.2deg); }}
    24%  {{ transform: rotate(5.4deg) skewX(-2.5deg); }}
    30%  {{ transform: rotate(2.6deg) skewX(1.0deg); }}
    36%  {{ transform: rotate(4.2deg) skewX(-1.5deg); }}
    52%  {{ transform: rotate(-1.8deg) skewX(0.8deg); }}
    68%  {{ transform: rotate(1.2deg) skewX(-0.5deg); }}
    82%  {{ transform: rotate(-0.6deg) skewX(0.3deg); }}
    100% {{ transform: rotate(0deg) skewX(0deg); }}
}}
@keyframes rastroBrisaGrano {{
    0% {{ stroke-dashoffset: 340; opacity: 0; }}
    20% {{ opacity: 0.34; }}
    80% {{ opacity: 0.26; }}
    100% {{ stroke-dashoffset: -340; opacity: 0; }}
}}
@keyframes deslizeVento1 {{
    0%   {{ transform: translateX(48px) scale(0.55); opacity: 0; }}
    10%  {{ opacity: 0.95; transform: translateX(80px) scale(1); }}
    85%  {{ opacity: 0.88; transform: translateX(318px) scale(1); }}
    100% {{ opacity: 0; transform: translateX(365px) scale(0.80); }}
}}
@keyframes deslizeVento2 {{
    0%   {{ transform: translateX(52px) scale(0.55); opacity: 0; }}
    10%  {{ opacity: 0.92; transform: translateX(84px) scale(1); }}
    85%  {{ opacity: 0.84; transform: translateX(308px) scale(1); }}
    100% {{ opacity: 0; transform: translateX(355px) scale(0.80); }}
}}
@keyframes deslizeVento3 {{
    0%   {{ transform: translateX(42px) scale(0.55); opacity: 0; }}
    10%  {{ opacity: 0.90; transform: translateX(74px) scale(1); }}
    85%  {{ opacity: 0.82; transform: translateX(298px) scale(1); }}
    100% {{ opacity: 0; transform: translateX(345px) scale(0.80); }}
}}
@keyframes deslizeVento4 {{
    0%   {{ transform: translateX(36px) scale(0.55); opacity: 0; }}
    10%  {{ opacity: 0.86; transform: translateX(60px) scale(1); }}
    85%  {{ opacity: 0.78; transform: translateX(230px) scale(1); }}
    100% {{ opacity: 0; transform: translateX(270px) scale(0.80); }}
}}
@keyframes piruetaBrisa1 {{
    0%   {{ transform: perspective(360px) translateY(18px) rotateX(0deg) rotateY(0deg) rotateZ(0deg); }}
    28%  {{ transform: perspective(360px) translateY(44px) rotateX(110deg) rotateY(85deg) rotateZ(125deg); }}
    62%  {{ transform: perspective(360px) translateY(14px) rotateX(240deg) rotateY(210deg) rotateZ(250deg); }}
    100% {{ transform: perspective(360px) translateY(36px) rotateX(360deg) rotateY(360deg) rotateZ(360deg); }}
}}
@keyframes piruetaBrisa2 {{
    0%   {{ transform: perspective(360px) translateY(36px) rotateX(20deg) rotateY(0deg) rotateZ(0deg); }}
    34%  {{ transform: perspective(360px) translateY(14px) rotateX(-130deg) rotateY(120deg) rotateZ(-140deg); }}
    70%  {{ transform: perspective(360px) translateY(46px) rotateX(-260deg) rotateY(250deg) rotateZ(-275deg); }}
    100% {{ transform: perspective(360px) translateY(24px) rotateX(-340deg) rotateY(360deg) rotateZ(-360deg); }}
}}
@keyframes piruetaBrisa3 {{
    0%   {{ transform: perspective(360px) translateY(14px) rotateX(0deg) rotateY(15deg) rotateZ(10deg); }}
    38%  {{ transform: perspective(360px) translateY(46px) rotateX(145deg) rotateY(-110deg) rotateZ(165deg); }}
    76%  {{ transform: perspective(360px) translateY(20px) rotateX(275deg) rotateY(-240deg) rotateZ(290deg); }}
    100% {{ transform: perspective(360px) translateY(38px) rotateX(360deg) rotateY(-345deg) rotateZ(370deg); }}
}}
.saudacao-wrap-grano {{ position: relative; padding-top: 6px; overflow: visible; }}
.vento-overlay-grano {{ position: absolute; left: 0; top: 0; width: 375px; height: 92px; pointer-events: none; z-index: 4; overflow: visible; }}
.linha-brisa-1 {{ stroke-dasharray: 110 230; animation: rastroBrisaGrano 7.5s linear infinite; }}
.linha-brisa-2 {{ stroke-dasharray: 85 255; animation: rastroBrisaGrano 8.8s linear 2.6s infinite; }}
.arvore-box-grano {{ position: relative; width: 84px; height: 92px; margin-right: 14px; flex-shrink: 0; }}
.copa-grano-anim {{ transform-origin: 42px 54px; animation: chacoalhadaCopaGrano 4.2s ease-in-out infinite; }}
.folha-trilha-1 {{ position: absolute; left: 0; top: 0; animation: deslizeVento1 11.5s linear infinite; }}
.folha-trilha-2 {{ position: absolute; left: 0; top: 0; animation: deslizeVento2 12.8s linear 2.9s infinite; }}
.folha-trilha-3 {{ position: absolute; left: 0; top: 0; animation: deslizeVento3 12.0s linear 5.8s infinite; }}
.folha-trilha-4 {{ position: absolute; left: 0; top: 0; animation: deslizeVento4 10.8s linear 8.5s infinite; }}
.folha-giro-1 {{ display: block; filter: drop-shadow(0 2px 3px rgba(20,26,22,0.16)); animation: piruetaBrisa1 5.6s ease-in-out infinite; }}
.folha-giro-2 {{ display: block; filter: drop-shadow(0 2px 3px rgba(20,26,22,0.14)); animation: piruetaBrisa2 6.4s ease-in-out infinite; }}
.folha-giro-3 {{ display: block; filter: drop-shadow(0 2px 3px rgba(20,26,22,0.14)); animation: piruetaBrisa3 5.9s ease-in-out infinite; }}
.folha-giro-4 {{ display: block; filter: drop-shadow(0 2px 2px rgba(20,26,22,0.12)); animation: piruetaBrisa2 5.1s ease-in-out infinite; }}
.ponto-vivo-grano {{ display: inline-block; width: 12px; height: 12px; border-radius: 50%; background-color: #2E7D32; box-shadow: 0 0 0 4px rgba(46, 125, 50, 0.18); animation: pulsoVivoGrano 2.2s ease-in-out infinite; flex-shrink: 0; }}
</style>
<div class="saudacao-wrap-grano">
<div class="vento-overlay-grano">
<svg width="375" height="92" viewBox="0 0 375 92" fill="none" style="position:absolute; left:0; top:0;">
<path class="linha-brisa-1" d="M56 26 Q 145 54, 230 24 T 365 40" stroke="#2E7D32" stroke-width="1.15" stroke-linecap="round" fill="none"/>
<path class="linha-brisa-2" d="M62 50 Q 160 20, 255 48 T 370 28" stroke="#66BB6A" stroke-width="1.0" stroke-linecap="round" fill="none"/>
</svg>
<div class="folha-trilha-1"><svg class="folha-giro-1" width="26" height="26" viewBox="0 0 24 24" fill="none"><path d="M3 20 C4.5 19 6 17.5 7.5 16" stroke="#141A16" stroke-width="1.5" stroke-linecap="round"/><path d="M7.5 16 C6 9 12 4 20 4 C16.5 8.5 12 12.5 7.5 16 Z" fill="#A5D6A7" stroke="#1B5E20" stroke-width="1.4" stroke-linejoin="round"/><path d="M7.5 16 C14.5 17 19.5 11.5 20 4 C16.5 8.5 12 12.5 7.5 16 Z" fill="#66BB6A" stroke="#1B5E20" stroke-width="1.4" stroke-linejoin="round"/></svg></div>
<div class="folha-trilha-2"><svg class="folha-giro-2" width="24" height="24" viewBox="0 0 24 24" fill="none"><path d="M3 20 C4.5 19 6 17.5 7.5 16" stroke="#141A16" stroke-width="1.5" stroke-linecap="round"/><path d="M7.5 16 C6 9 12 4 20 4 C16.5 8.5 12 12.5 7.5 16 Z" fill="#C8E6C9" stroke="#2E7D32" stroke-width="1.4" stroke-linejoin="round"/><path d="M7.5 16 C14.5 17 19.5 11.5 20 4 C16.5 8.5 12 12.5 7.5 16 Z" fill="#81C784" stroke="#2E7D32" stroke-width="1.4" stroke-linejoin="round"/></svg></div>
<div class="folha-trilha-3"><svg class="folha-giro-3" width="23" height="23" viewBox="0 0 24 24" fill="none"><path d="M3 20 C4.5 19 6 17.5 7.5 16" stroke="#5D4037" stroke-width="1.4" stroke-linecap="round"/><path d="M7.5 16 C6 9 12 4 20 4 C16.5 8.5 12 12.5 7.5 16 Z" fill="#E6C384" stroke="#8D6E32" stroke-width="1.3" stroke-linejoin="round"/><path d="M7.5 16 C14.5 17 19.5 11.5 20 4 C16.5 8.5 12 12.5 7.5 16 Z" fill="#D4A359" stroke="#8D6E32" stroke-width="1.3" stroke-linejoin="round"/></svg></div>
<div class="folha-trilha-4"><svg class="folha-giro-4" width="21" height="21" viewBox="0 0 24 24" fill="none"><path d="M7.5 16 C6 9 12 4 20 4 C16.5 8.5 12 12.5 7.5 16 Z" fill="#E8F5E9" stroke="#1B5E20" stroke-width="1.4" stroke-linejoin="round"/><path d="M7.5 16 C14.5 17 19.5 11.5 20 4 C16.5 8.5 12 12.5 7.5 16 Z" fill="#A5D6A7" stroke="#1B5E20" stroke-width="1.4" stroke-linejoin="round"/></svg></div>
</div>
<div style="display:flex; align-items:center; position:relative; z-index:1;">
<div class="arvore-box-grano">
<svg width="88" height="94" viewBox="0 0 88 94" fill="none" style="overflow:visible;">
<defs>
<linearGradient id="gradCopaFundo" x1="20%" y1="0%" x2="80%" y2="100%"><stop offset="0%" stop-color="#81C784"/><stop offset="100%" stop-color="#2E7D32"/></linearGradient>
<linearGradient id="gradCopaMeio" x1="15%" y1="10%" x2="85%" y2="95%"><stop offset="0%" stop-color="#C8E6C9"/><stop offset="50%" stop-color="#81C784"/><stop offset="100%" stop-color="#388E3C"/></linearGradient>
<linearGradient id="gradCopaTopo" x1="25%" y1="0%" x2="75%" y2="100%"><stop offset="0%" stop-color="#E8F5E9"/><stop offset="100%" stop-color="#A5D6A7"/></linearGradient>
<linearGradient id="gradTroncoForte" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#795548"/><stop offset="55%" stop-color="#5D4037"/><stop offset="100%" stop-color="#3E2723"/></linearGradient>
<radialGradient id="gradBolaVermelha" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#FF8A80"/><stop offset="55%" stop-color="#E53935"/><stop offset="100%" stop-color="#8E0000"/></radialGradient>
<radialGradient id="gradBolaDourada" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#FFF59D"/><stop offset="55%" stop-color="#FBC02D"/><stop offset="100%" stop-color="#F57F17"/></radialGradient>
<radialGradient id="gradBolaPerola" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#FFFFFF"/><stop offset="65%" stop-color="#F5F5F5"/><stop offset="100%" stop-color="#BDBDBD"/></radialGradient>
<linearGradient id="gradPresenteVermelho" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#EF5350"/><stop offset="100%" stop-color="#B71C1C"/></linearGradient>
<linearGradient id="gradPresenteVerde" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#66BB6A"/><stop offset="100%" stop-color="#1B5E20"/></linearGradient>
<radialGradient id="gradBolaRosa" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#FCE4EC"/><stop offset="55%" stop-color="#EC407A"/><stop offset="100%" stop-color="#880E4F"/></radialGradient>
<radialGradient id="gradBolaAzul" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#BBDEFB"/><stop offset="55%" stop-color="#1E88E5"/><stop offset="100%" stop-color="#0D47A1"/></radialGradient>
<radialGradient id="gradBolaRoxa" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#F3E5F5"/><stop offset="55%" stop-color="#AB47BC"/><stop offset="100%" stop-color="#4A148C"/></radialGradient>
<radialGradient id="gradBolaLaranja" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#FFE0B2"/><stop offset="55%" stop-color="#FB8C00"/><stop offset="100%" stop-color="#E65100"/></radialGradient>
<radialGradient id="gradBolaVerde" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#C8E6C9"/><stop offset="55%" stop-color="#2E7D32"/><stop offset="100%" stop-color="#143618"/></radialGradient>
</defs>
<ellipse cx="44" cy="88" rx="28" ry="3.2" fill="#1B5E20" opacity="0.18"/>
<line x1="13" y1="87.5" x2="75" y2="87.5" stroke="#141A16" stroke-width="1.6" stroke-linecap="round"/>
<path d="M19 87.5 L17 83 M22 87.5 L23 83.5 M65 87.5 L66 83 M68 87.5 L70 84" stroke="#2E7D32" stroke-width="1.4" stroke-linecap="round"/>
<g class="copa-grano-anim">
<path d="M18 59 C6 58 3 41 13 31 C11 17 24 8 37 11 C45 4 61 6 66 18 C79 20 84 37 74 49 C76 57 68 62 58 60 Z" fill="url(#gradCopaFundo)" stroke="#1B5E20" stroke-width="1.6" stroke-linejoin="round"/>
<path d="M22 57 C11 55 8 41 17 32 C15 19 28 10 41 13 C50 6 65 11 67 24 C77 28 77 44 66 52 C62 57 55 58 48 57 Z" fill="url(#gradCopaMeio)" stroke="#1B5E20" stroke-width="1.6" stroke-linejoin="round"/>
<path d="M25 28 C24 17 36 10 47 13 C55 10 64 16 64 25 C55 21 37 21 25 28 Z" fill="url(#gradCopaTopo)" opacity="0.9"/>
<path d="M23 28 C25 18 34 13 44 14" stroke="#FFFFFF" stroke-width="2.1" stroke-linecap="round" opacity="0.85"/>
<path d="M22 56 C34 59 54 59 67 51 C61 57 44 60 22 56 Z" fill="#1B5E20" opacity="0.28"/>
{enfeites_copa_natal}
</g>
<path d="M33.5 87.5 C37.5 79 39 67 39 48 L27 38 L29 36.2 L39.5 44.5 L41 29 L44 29 L44.8 43.5 L55.5 35.5 L57.2 37.2 L46 47.5 C46 67 47.5 79 52.5 87.5 Z" fill="url(#gradTroncoForte)" stroke="#141A16" stroke-width="1.6" stroke-linejoin="round"/>
<path d="M41.5 84 V53 M44.2 82 V57" stroke="#3E2723" stroke-width="1.1" stroke-linecap="round" opacity="0.5"/>
{presentes_base_natal}
</svg>
</div>
<div style="padding-top: 10px;">
<div style="display:flex; align-items:center; gap:8px; margin-bottom:2px; flex-wrap:nowrap;">
<span style="font-size:clamp(1.65rem, 2.1vw, 2.35rem); font-weight:800; color:#141A16; letter-spacing:-0.5px; line-height:1.08; white-space:nowrap;">Olá, {primeiro_nome_ini}</span>
<span class="ponto-vivo-grano"></span>
</div>
<div style="font-size:0.84rem; color:#5A635C; margin-top:6px;">Torre de Controle Logística • {hoje_str_ini}</div>
</div>
</div>
</div>
""").strip()
        st.markdown(html_saudacao_grano, unsafe_allow_html=True)
        
    with c_topo_clima:
        try:
            dw = obter_clima_inicio(-29.8278, -51.1456)
            t_agora = round(dw["current"]["temperature_2m"])
            ic_ag, desc_ag = _icone_clima_ini(dw["current"]["weather_code"])
            dias_pt_i = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
            daily_i = dw["daily"]

            cols_dias_html = ""
            total_dias_w = len(daily_i["time"])
            for idx_d in range(total_dias_w):
                dt_d = datetime.strptime(daily_i["time"][idx_d], "%Y-%m-%d")
                nm_d = "Hoje" if idx_d == 0 else dias_pt_i[dt_d.weekday()]
                dt_curta = dt_d.strftime("%d/%m")
                ic_d, _ = _icone_clima_ini(daily_i["weather_code"][idx_d])
                tmax_d = round(daily_i["temperature_2m_max"][idx_d])
                tmin_d = round(daily_i["temperature_2m_min"][idx_d])
                borda_dir = "border-right:1px solid rgba(27,94,32,0.16);" if idx_d < total_dias_w - 1 else ""
                destaque_hoje = "background:rgba(27,94,32,0.08); border-radius:8px;" if idx_d == 0 else ""
                cols_dias_html += (
                    f'<div style="{borda_dir} {destaque_hoje} padding:4px 2px; text-align:center;">'
                    f'<div style="font-size:0.76rem; font-weight:700; color:#141A16;">{nm_d}</div>'
                    f'<div style="font-size:0.60rem; color:#5A635C;">{dt_curta}</div>'
                    f'<div style="font-size:1.25rem; line-height:1.15; margin:2px 0;">{ic_d}</div>'
                    f'<div style="font-size:0.68rem; font-weight:700; color:#141A16;">{tmax_d}° <span style="font-weight:400; color:#5A635C;">/ {tmin_d}°</span></div>'
                    f'</div>'
                )

            st.markdown(
                f'<div style="background:rgba(255,255,255,0.52); backdrop-filter:blur(8px); border:1px solid rgba(255,255,255,0.8); border-radius:18px; padding:10px 14px; box-shadow:0 6px 18px rgba(20,26,22,0.06);">'
                f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px; padding-bottom:2px; border-bottom:1px solid rgba(27,94,32,0.15);">'
                f'<span style="font-size:0.72rem; font-weight:700; color:#141A16;">📍 Sapucaia do Sul/RS • <span style="font-weight:500; color:#4A524C;">{desc_ag}</span></span>'
                f'<span style="font-size:0.73rem; font-weight:700; color:#1B5E20;">Agora: {ic_ag} {t_agora}°C</span>'
                f'</div>'
                f'<div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:2px;">{cols_dias_html}</div>'
                f'</div>',
                unsafe_allow_html=True
            )
        except Exception:
            st.caption("🌤️ Clima indisponível no momento")

    with c_topo_cal:
        import calendar
        agora_c = datetime.now(FUSO_BR)
        ano_i, mes_i, dia_i = agora_c.year, agora_c.month, agora_c.day
        meses_nomes_i = [
            "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
            "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
        ]
        feriados_i = set()
        try:
            for dt_f in obter_feriados_sistema():
                if dt_f.year == ano_i and dt_f.month == mes_i:
                    feriados_i.add(dt_f.day)
        except Exception:
            pass

        mat_cal = calendar.Calendar(firstweekday=6).monthdayscalendar(ano_i, mes_i)
        linhas_cal_html = ""
        for sem_i in mat_cal:
            linhas_cal_html += "<tr>"
            for idx_s, d_i in enumerate(sem_i):
                if d_i == 0:
                    linhas_cal_html += "<td></td>"
                elif d_i == dia_i:
                    linhas_cal_html += f"<td style='padding:1px 0;'><span style='display:inline-flex; align-items:center; justify-content:center; width:17px; height:17px; background:#1B5E20; color:#FFFFFF; border-radius:50%; font-weight:700; white-space:nowrap;'>{d_i}</span></td>"
                elif d_i in feriados_i:
                    linhas_cal_html += f"<td style='padding:1px 0;'><span style='display:inline-flex; align-items:center; justify-content:center; width:17px; height:17px; background:#FFCDD2; color:#B71C1C; border-radius:50%; font-weight:700; white-space:nowrap;' title='Feriado'>{d_i}</span></td>"
                elif idx_s in (0, 6):
                    linhas_cal_html += f"<td style='color:#8A928C;'>{d_i}</td>"
                else:
                    linhas_cal_html += f"<td style='color:#141A16;'>{d_i}</td>"
            linhas_cal_html += "</tr>"

        st.markdown(
            f'<div style="background:rgba(255,255,255,0.52); backdrop-filter:blur(8px); border:1px solid rgba(255,255,255,0.8); border-radius:16px; padding:9px 10px; box-shadow:0 6px 18px rgba(20,26,22,0.06); overflow:hidden;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:4px; margin-bottom:4px; padding-bottom:3px; border-bottom:1px solid rgba(27,94,32,0.15);">'
            f'<span style="font-size:0.70rem; font-weight:700; color:#141A16; white-space:nowrap;">📅 {meses_nomes_i[mes_i][:3]}/{ano_i}</span>'
            f'<span style="font-size:0.58rem; color:#B71C1C; font-weight:600; white-space:nowrap;">● Feriado</span>'
            f'</div>'
            f'<table class="mini-cal-grano" style="width:100%; table-layout:fixed; border-collapse:collapse; text-align:center; font-size:0.62rem; line-height:1.3;">'
            f'<tr style="color:#5A635C; font-weight:700;"><th>D</th><th>S</th><th>T</th><th>Q</th><th>Q</th><th>S</th><th>S</th></tr>'
            f'{linhas_cal_html}'
            f'</table></div>',
            unsafe_allow_html=True
        )

    st.markdown("<div style='margin-bottom: 44px;'></div>", unsafe_allow_html=True)

    df_plan_ini = carregar_dados("planejamento")
    df_cargas_ini = carregar_dados("cargas")

    # 1. Mural de Notificações Pendentes
    alertas_ini = list()
    if not df_plan_ini.empty and "Notificação" in df_plan_ini.columns:
        login_u_ini = limpar_texto(st.session_state.login_usuario)
        nome_u_ini = limpar_texto(st.session_state.nome_usuario)
        for idx_i, r_i in df_plan_ini.iterrows():
            txt_nt_i = str(r_i.get("Notificação", "")).strip()
            if not txt_nt_i or txt_nt_i.lower() in ("nan", "none", "null"):
                continue
            for parte_i in txt_nt_i.split(" || "):
                p_limpa_i = parte_i.strip()
                if not p_limpa_i:
                    continue
                lidos_i = set()
                if "[LIDO:" in p_limpa_i:
                    trecho_l_i = p_limpa_i.split("[LIDO:").pop(1).split("]").pop(0)
                    lidos_i = {limpar_texto(u) for u in trecho_l_i.split(",") if limpar_texto(u)}
                if login_u_ini in lidos_i or nome_u_ini in lidos_i:
                    continue
                if "[PARA:" not in p_limpa_i:
                    alertas_ini.append((idx_i, r_i, p_limpa_i))
                else:
                    dest_i = limpar_texto(p_limpa_i.split("[PARA:").pop(1).split("]").pop(0))
                    if dest_i in ("TODOS", login_u_ini, nome_u_ini):
                        alertas_ini.append((idx_i, r_i, p_limpa_i))

    if alertas_ini:
        with st.container(border=True):
            st.error(f"🔔 **Você tem {len(alertas_ini)} recado(s) pendente(s) no sistema:**")
            for seq_i, (idx_i, r_i, msg_b_i) in enumerate(alertas_ini):
                ci_txt, ci_btn = st.columns((4, 1), vertical_alignment="center")
                msg_limpa_i = re.sub(r"^\[PARA:\s*[^\]]+\]\s*", "", msg_b_i).strip()
                msg_limpa_i = re.sub(r"\s*\[LIDO:\s*[^\]]+\]", "", msg_limpa_i).strip().replace("(DE: ", "(")
                ped_ref_i = limpar_texto(r_i.get("Nº Pedido", "")) or "GERAL"
                cli_ref_i = str(r_i.get("Cliente", "")).strip()
                cli_tag_i = f" ({cli_ref_i})" if cli_ref_i and cli_ref_i.lower() not in ("nan", "none", "null") else ""

                autor_html_i = ""
                corpo_msg_i = msg_limpa_i
                m_autor = re.search(r"\(([^()]+)\)\s*$", msg_limpa_i)
                if m_autor:
                    autor_nome_i = m_autor.group(1).strip()
                    corpo_msg_i = msg_limpa_i[:m_autor.start()].strip()
                    autor_html_i = (
                        f" <span style='background:#E3EEF8; color:#1E3A5F; border:1px solid #B6D2EC; "
                        f"padding:1px 8px; border-radius:10px; font-size:0.74rem; font-weight:700; "
                        f"margin-left:6px; white-space:nowrap;'>👤 {autor_nome_i}</span>"
                    )

                badge_ped_html = (
                    f"<span style='background:#1F2922; color:#FFFFFF; border:1px solid #4CAF50; "
                    f"padding:2px 9px; border-radius:10px; font-size:0.76rem; font-weight:700; "
                    f"margin-right:6px; white-space:nowrap;'>📌 Pedido {ped_ref_i}{cli_tag_i}</span>"
                )

                ci_txt.markdown(
                    f"{badge_ped_html} <span style='color:#08240E; font-weight:700;'>{corpo_msg_i}</span>{autor_html_i}",
                    unsafe_allow_html=True
                )
                
                if ci_btn.button("✔️ Marcar como Lido", key=f"ini_ler_nt_{idx_i}_{seq_i}", use_container_width=True):
                    df_plan_ini["Notificação"] = df_plan_ini["Notificação"].fillna("").astype(object)
                    partes_at_i = [x.strip() for x in str(df_plan_ini.at[idx_i, "Notificação"]).split(" || ") if x.strip()]
                    if msg_b_i in partes_at_i:
                        idx_m_i = partes_at_i.index(msg_b_i)
                        if "[PARA: TODOS]" in msg_b_i.upper():
                            if "[LIDO:" in msg_b_i:
                                base_i, resto_i = msg_b_i.split("[LIDO:", 1)
                                lidos_at_i = resto_i.split("]", 1).pop(0).strip()
                                novos_l_i = f"{lidos_at_i}, {login_u_ini}" if lidos_at_i else login_u_ini
                                partes_at_i[idx_m_i] = f"{base_i.strip()} [LIDO: {novos_l_i}]"
                            else:
                                partes_at_i[idx_m_i] = f"{msg_b_i} [LIDO: {login_u_ini}]"
                        else:
                            partes_at_i.remove(msg_b_i)
                    df_plan_ini.at[idx_i, "Notificação"] = " || ".join(partes_at_i)
                    salvar_dados(df_plan_ini[COLUNAS_PLANEJAMENTO], "planejamento")
                    st.toast("✔️ Recado marcado como lido!", icon="✔️")
                    st.rerun()

    # 2. Pulso Rápido da Operação Hoje (4 Cartões)
    prog_hoje, no_patio_hoje, conferindo_hoje, carreg_hoje, atrasados_hoje = 0, 0, 0, 0, 0

    if not df_plan_ini.empty:
        df_p_ativos_ini = df_plan_ini[df_plan_ini["Nº Pedido"].astype(str).str.strip() != ""].copy()
        if not df_p_ativos_ini.empty:
            datas_ini = df_p_ativos_ini["Data"].apply(formatar_data_br_str)
            status_ini = df_p_ativos_ini["Status"].apply(limpar_texto)
            prog_hoje = int((datas_ini == hoje_str_ini).sum())
            no_patio_hoje = int((status_ini == limpar_texto("🚛 Veículo no Pátio")).sum())
            conferindo_hoje = int((status_ini == limpar_texto("📦 Em Conferência")).sum())
            carreg_hoje = int(((datas_ini == hoje_str_ini) & (status_ini == limpar_texto("✅ Carregado / Liberado"))).sum())
            atrasados_hoje = int(((datas_ini == hoje_str_ini) & (status_ini == limpar_texto("⚠️ Atrasado / Ocorrência"))).sum())

    def _card_kpi_inicio(icone, titulo, valor, bg, borda, cor_tit, cor_val):
        return (
            f"<div style='background:{bg}; border:1px solid {borda}44; border-left:5px solid {borda}; "
            f"border-radius:12px; padding:12px 16px; margin-bottom:10px; box-shadow:0 3px 8px rgba(0,0,0,0.04);'>"
            f"<div style='font-size:0.75rem; font-weight:700; color:{cor_tit}; letter-spacing:0.02em;'>{icone} {titulo}</div>"
            f"<div style='font-size:1.75rem; font-weight:800; color:{cor_val}; margin-top:4px; line-height:1.1;'>{valor}</div>"
            f"</div>"
        )

    c_kpi1, c_kpi2, c_kpi3, c_kpi4, c_kpi5 = st.columns(5, gap="small")
    c_kpi1.markdown(_card_kpi_inicio("📅", "Programados Hoje", prog_hoje, "#FAF8F5", "#1B5E20", "#374151", "#141A16"), unsafe_allow_html=True)
    c_kpi2.markdown(_card_kpi_inicio("🚛", "No Pátio", no_patio_hoje, "#F0F9FF", "#0284C7", "#075985", "#0C4A6E"), unsafe_allow_html=True)
    c_kpi3.markdown(_card_kpi_inicio("📦", "Conferindo", conferindo_hoje, "#EEF2FF", "#4F46E5", "#3730A3", "#312E81"), unsafe_allow_html=True)
    c_kpi4.markdown(_card_kpi_inicio("✅", "Carregados Hoje", carreg_hoje, "#ECFDF5", "#059669", "#065F46", "#064E3B"), unsafe_allow_html=True)
    c_kpi5.markdown(_card_kpi_inicio("⚠️", "Atrasados", atrasados_hoje, "#FEF2F2", "#DC2626", "#991B1B", "#7F1D1D"), unsafe_allow_html=True)

    st.divider()

    # 3. Atalhos Rápidos para os Módulos
    st.subheader("🚀 Acesso Rápido aos Módulos")
    desc_modulos = {
        "📊 Análise de Pedidos": "Importar carteira do BI, calcular SLA/dias úteis e vincular NF-e.",
        "🚚 Planejamento Logística": "Programar frota, acompanhar status e disparar alertas.",
        "📥 Importação de Pedidos": "Subir arquivos de pedidos para liberar ao conferente.",
        "📦 Conferência dos Pedidos": "Bipagem de etiquetas, lotes e registro de lacre.",
        "📈 Painel de Acompanhamento": "Progresso em tempo real e registro de cortes.",
        "📋 Gestão de Pedidos": "Visão geral de cargas conferidas, pendentes e validadas.",
        "✅ Auditoria e Ajustes": "Validação tripla (Pedido x Bipado x Cliente) e estornos.",
        "👥 Central de Usuários": "Gerenciar logins, fotos, perfis e permissões da equipe."
    }
    cols_atalho = st.columns(4)
    for idx_at, mod_at in enumerate(modulos_disponiveis):
        with cols_atalho[idx_at % 4]:
            if st.button(f"{mod_at} || {desc_modulos.get(mod_at, '')}", key=f"btn_atalho_ini_{idx_at}", use_container_width=True):
                st.session_state.aba_ativa = mod_at
                st.rerun()

    components.html("""<script>
    const d = window.parent.document;
    const f = () => d.querySelectorAll('button').forEach(b => {
        const p = b.querySelector('p');
        if (!p || !p.textContent.includes(' || ')) return;
        const [t, s] = p.textContent.split(' || ');
        p.innerHTML = `<b style="display:block;font-size:.9rem;color:#141A16;margin-bottom:5px;white-space:normal">${t}</b><span style="display:block;font-size:.75rem;color:#4A524C;line-height:1.35;white-space:normal">${s}</span>`;
        b.style.cssText = 'width:100%!important;height:106px!important;min-height:106px!important;background:#E4E0D6!important;border:1px solid rgba(27,94,32,.32)!important;border-radius:12px!important;padding:14px 16px!important;display:flex!important;flex-direction:column!important;justify-content:flex-start!important;align-items:flex-start!important;text-align:left!important;box-shadow:0 2px 6px rgba(0,0,0,.04)!important';
        const dv = b.querySelector('div');
        if (dv) dv.style.cssText = 'width:100%!important;display:block!important;text-align:left!important';
        p.style.cssText = 'white-space:normal!important;overflow:visible!important;text-overflow:unset!important;text-align:left!important;margin:0!important;width:100%!important';
    });
    f(); setTimeout(f, 150); new MutationObserver(f).observe(d.body, {childList:true, subtree:true});
    </script>""", height=0, width=0)

    # 4. Banda de Vegetais Ilustrada 3D (Colorida & Acabamento Rico Grano)
    components.html(
        """
        <style>
        body { margin: 0; padding: 0; background: transparent; overflow: hidden; }

        @keyframes troncoGrooveBrocolis {
            0%, 100% { transform: translateY(0px) rotateZ(-2.5deg); }
            50% { transform: translateY(2.8px) rotateZ(2.5deg); }
        }
        @keyframes guitarraSolo {
            0%, 100% { transform: rotateZ(-4.5deg) translateY(0px); }
            50% { transform: rotateZ(5.5deg) translateY(-1.8px); }
        }
        @keyframes palhetaRapida {
            0%, 100% { transform: rotateZ(-16deg); }
            50% { transform: rotateZ(20deg); }
        }
        @keyframes cabecaSolo {
            0%, 100% { transform: rotateZ(-3.5deg); }
            50% { transform: rotateZ(4.5deg); }
        }
        @keyframes troncoGrooveCenoura {
            0%, 100% { transform: translateY(0px) rotateZ(-2.5deg); }
            50% { transform: translateY(2.2px) rotateZ(2.5deg); }
        }
        @keyframes bocaCantaAnim {
            0%, 100% { transform: scaleY(0.45) scaleX(1.15); }
            25% { transform: scaleY(1.25) scaleX(0.9); }
            50% { transform: scaleY(0.75) scaleX(1.05); }
            75% { transform: scaleY(1.35) scaleX(0.85); }
        }
        @keyframes topeteBalanca {
            0%, 100% { transform: rotateZ(-6deg); }
            50% { transform: rotateZ(7deg); }
        }
        @keyframes bracoCanta {
            0%, 100% { transform: rotateZ(0deg); }
            50% { transform: rotateZ(-16deg); }
        }
        @keyframes bracoMicCompensa {
            0%, 100% { transform: rotateZ(2.5deg); }
            50% { transform: rotateZ(-3.5deg); }
        }
        @keyframes bateristaShow3D {
            0%, 100% { transform: translateY(0px) scaleY(1); }
            50% { transform: translateY(-2.5px) scaleY(0.96); }
        }
        @keyframes bumboPulsa {
            0%, 100% { transform: scale(1); }
            45% { transform: scale(1.09); }
        }
        @keyframes pratoVibra {
            0%, 100% { transform: rotateZ(0deg); }
            20% { transform: rotateZ(-12deg); }
            45% { transform: rotateZ(10deg); }
            70% { transform: rotateZ(-5deg); }
        }
        @keyframes baqE {
            0%, 100% { transform: rotateZ(-28deg); }
            50% { transform: rotateZ(20deg); }
        }
        @keyframes baqD {
            0%   { transform: translate(0px, 0px) rotateZ(20deg); }
            12%  { transform: translate(0px, 0px) rotateZ(-28deg); }
            25%  { transform: translate(0px, 0px) rotateZ(20deg); }
            37%  { transform: translate(0px, 0px) rotateZ(-28deg); }
            50%  { transform: translate(0px, 0px) rotateZ(15deg); }
            75%  { transform: translate(6px, -28px) rotateZ(200deg); }
            100% { transform: translate(0px, 0px) rotateZ(380deg); }
        }
        @keyframes baixistaGroove3D {
            0%, 100% { transform: rotateZ(2deg) translateY(0px); }
            50% { transform: rotateZ(-2deg) translateY(-2.5px); }
        }
        @keyframes dedilhaBaixo {
            0%, 100% { transform: translateY(-2px) rotateZ(-9deg); }
            50% { transform: translateY(3px) rotateZ(13deg); }
        }
        @keyframes palhaGroove {
            0%, 100% { transform: rotateZ(-4deg); }
            50% { transform: rotateZ(4.5deg); }
        }
        @keyframes piscaOlho {
            0%, 44%, 48%, 100% { transform: scaleY(1); }
            46% { transform: scaleY(0.1); }
        }
        @keyframes peRitmo {
            0%, 100% { transform: rotateZ(0deg); }
            50% { transform: rotateZ(-14deg); }
        }
        @keyframes eqBar1 { 0%, 100% { transform: scaleY(0.35); } 50% { transform: scaleY(1); } }
        @keyframes eqBar2 { 0%, 100% { transform: scaleY(0.85); } 50% { transform: scaleY(0.3); } }
        @keyframes eqBar3 { 0%, 100% { transform: scaleY(0.45); } 50% { transform: scaleY(0.95); } }
        @keyframes luzPalco { 0%, 100% { opacity: 0.48; } 50% { opacity: 0.88; } }
        @keyframes ondaSom {
            0% { transform: scale(0.6); opacity: 0; }
            40% { opacity: 0.95; }
            100% { transform: scale(1.5); opacity: 0; }
        }
        @keyframes notaSobe3D {
            0% { transform: perspective(260px) translateY(6px) rotateY(0deg) scale(0.75); opacity: 0; }
            25% { opacity: 1; }
            100% { transform: perspective(260px) translateY(-34px) rotateY(360deg) scale(1.18); opacity: 0; }
        }

        .palco-3d-container { width: 100%; max-width: 920px; margin: 12px auto 0 auto; height: 158px; position: relative; filter: saturate(0.86); }
        .musico-box { position: absolute; bottom: 14px; transform-origin: bottom center; filter: drop-shadow(0 4px 6px rgba(20, 26, 22, 0.22)); will-change: transform; }
        .m-brocolis { left: 16.5%; }
        .m-cenoura  { left: 36.2%; }
        .m-tomate   { left: 54.8%; bottom: 11px; animation: bateristaShow3D 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
        .m-vagem    { left: 74.2%; animation: baixistaGroove3D 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }

        .tronco-brocolis { transform-box: fill-box; transform-origin: bottom center; animation: troncoGrooveBrocolis 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
        .copa-brocolis { transform-box: fill-box; transform-origin: bottom center; animation: cabecaSolo 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
        .guitarra-anim { transform-box: fill-box; transform-origin: 25% 60%; animation: guitarraSolo 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
        .palheta-brocolis { transform-box: fill-box; transform-origin: top center; animation: palhetaRapida 0.45s ease-in-out infinite; }

        .tronco-cenoura { transform-box: fill-box; transform-origin: bottom center; animation: troncoGrooveCenoura 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
        .topete-cenoura { transform-box: fill-box; transform-origin: bottom center; animation: topeteBalanca 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
        .boca-canta { transform-box: fill-box; transform-origin: center; animation: bocaCantaAnim 0.65s ease-in-out infinite; }
        .braco-cenoura-esq { transform-box: fill-box; transform-origin: top right; animation: bracoCanta 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
        .braco-cenoura-mic { transform-box: fill-box; transform-origin: top left; animation: bracoMicCompensa 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }

        .bumbo-anim { transform-box: fill-box; transform-origin: center; animation: bumboPulsa 0.65s ease-out infinite; }
        .prato-anim { transform-box: fill-box; transform-origin: center; animation: pratoVibra 0.65s ease-out infinite; }
        .be-anim { transform-box: fill-box; transform-origin: bottom right; animation: baqE 0.65s cubic-bezier(0.4, 0, 0.2, 1) infinite; }
        .bd-anim { transform-box: fill-box; transform-origin: center; animation: baqD 2.6s linear infinite; }

        .dedilha-milho { transform-box: fill-box; transform-origin: top center; animation: dedilhaBaixo 0.45s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
        .palha-milho { transform-box: fill-box; transform-origin: bottom center; animation: palhaGroove 0.65s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
        .cabelo-milho { transform-box: fill-box; transform-origin: bottom center; animation: palhaGroove 0.65s ease-in-out infinite; }
        .olho-pisca { transform-box: fill-box; transform-origin: center; animation: piscaOlho 3.3s ease-in-out infinite; }
        .pe-batida { transform-box: fill-box; transform-origin: bottom left; animation: peRitmo 0.55s ease-out infinite; }

        .eq-1 { transform-box: fill-box; transform-origin: bottom center; animation: eqBar1 0.55s ease-in-out infinite; }
        .eq-2 { transform-box: fill-box; transform-origin: bottom center; animation: eqBar2 0.72s ease-in-out infinite; }
        .eq-3 { transform-box: fill-box; transform-origin: bottom center; animation: eqBar3 0.62s ease-in-out infinite; }
        .holofote-feixe { animation: luzPalco 2.4s ease-in-out infinite; }

        .onda-1 { transform-box: fill-box; transform-origin: center; animation: ondaSom 1.3s ease-out infinite; }
        .onda-2 { transform-box: fill-box; transform-origin: center; animation: ondaSom 1.3s ease-out 0.65s infinite; }

        .nota-flut { position: absolute; pointer-events: none; will-change: transform, opacity; }
        .nf-1 { left: 20.5%; top: 26px; animation: notaSobe3D 2.2s ease-out infinite; }
        .nf-2 { left: 40.5%; top: 22px; animation: notaSobe3D 2.5s ease-out 0.6s infinite; }
        .nf-3 { left: 59.5%; top: 26px; animation: notaSobe3D 2.0s ease-out 1.1s infinite; }
        .nf-4 { left: 78.5%; top: 24px; animation: notaSobe3D 2.4s ease-out 1.6s infinite; }
        </style>
        <div class="palco-3d-container">
            <svg width="100%" height="158" viewBox="0 0 920 158" fill="none" style="position:absolute; left:0; top:0;">
                <defs>
                    <radialGradient id="holofoteGrano" cx="50%" cy="88%" r="52%">
                        <stop offset="0%" stop-color="#4CAF50" stop-opacity="0.30"/>
                        <stop offset="100%" stop-color="#4CAF50" stop-opacity="0"/>
                    </radialGradient>
                    <linearGradient id="feixeLuzVerde" x1="50%" y1="0%" x2="50%" y2="100%">
                        <stop offset="0%" stop-color="#66BB6A" stop-opacity="0.34"/>
                        <stop offset="100%" stop-color="#66BB6A" stop-opacity="0"/>
                    </linearGradient>
                    <linearGradient id="feixeLuzLaranja" x1="50%" y1="0%" x2="50%" y2="100%">
                        <stop offset="0%" stop-color="#FFA726" stop-opacity="0.34"/>
                        <stop offset="100%" stop-color="#FFA726" stop-opacity="0"/>
                    </linearGradient>
                    <linearGradient id="feixeLuzVermelho" x1="50%" y1="0%" x2="50%" y2="100%">
                        <stop offset="0%" stop-color="#EF5350" stop-opacity="0.32"/>
                        <stop offset="100%" stop-color="#EF5350" stop-opacity="0"/>
                    </linearGradient>
                    <linearGradient id="feixeLuzAmarelo" x1="50%" y1="0%" x2="50%" y2="100%">
                        <stop offset="0%" stop-color="#FDD835" stop-opacity="0.34"/>
                        <stop offset="100%" stop-color="#FDD835" stop-opacity="0"/>
                    </linearGradient>
                    <linearGradient id="gradPalcoMadeira" x1="0%" y1="0%" x2="0%" y2="100%">
                        <stop offset="0%" stop-color="#8D6E63"/>
                        <stop offset="55%" stop-color="#6D4C41"/>
                        <stop offset="100%" stop-color="#4E342E"/>
                    </linearGradient>
                    <linearGradient id="gradPalcoFrente" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stop-color="#141A16"/>
                        <stop offset="50%" stop-color="#1E3323"/>
                        <stop offset="100%" stop-color="#141A16"/>
                    </linearGradient>
                </defs>

                <g class="holofote-feixe">
                    <polygon points="186,8 122,134 250,134" fill="url(#feixeLuzVerde)"/>
                    <polygon points="366,8 302,134 430,134" fill="url(#feixeLuzLaranja)"/>
                    <polygon points="552,8 486,134 618,134" fill="url(#feixeLuzVermelho)"/>
                    <polygon points="712,8 648,134 776,134" fill="url(#feixeLuzAmarelo)"/>
                </g>

                <g opacity="0.45">
                    <rect class="eq-1" x="265" y="108" width="5" height="24" rx="1.5" fill="#2E7D32"/>
                    <rect class="eq-2" x="274" y="102" width="5" height="30" rx="1.5" fill="#4CAF50"/>
                    <rect class="eq-3" x="283" y="110" width="5" height="22" rx="1.5" fill="#FBC02D"/>
                    <rect class="eq-1" x="292" y="105" width="5" height="27" rx="1.5" fill="#2E7D32"/>

                    <rect class="eq-2" x="448" y="106" width="5" height="26" rx="1.5" fill="#FB8C00"/>
                    <rect class="eq-3" x="457" y="100" width="5" height="32" rx="1.5" fill="#E53935"/>
                    <rect class="eq-1" x="466" y="108" width="5" height="24" rx="1.5" fill="#FDD835"/>
                    <rect class="eq-2" x="475" y="104" width="5" height="28" rx="1.5" fill="#43A047"/>

                    <rect class="eq-3" x="625" y="108" width="5" height="24" rx="1.5" fill="#1E88E5"/>
                    <rect class="eq-1" x="634" y="101" width="5" height="31" rx="1.5" fill="#43A047"/>
                    <rect class="eq-2" x="643" y="109" width="5" height="23" rx="1.5" fill="#FBC02D"/>
                    <rect class="eq-3" x="652" y="104" width="5" height="28" rx="1.5" fill="#2E7D32"/>
                </g>

                <ellipse cx="460" cy="138" rx="380" ry="22" fill="url(#holofoteGrano)"/>
                <polygon points="62,134 858,134 882,146 38,146" fill="url(#gradPalcoMadeira)" stroke="#141A16" stroke-width="1.6" stroke-linejoin="round"/>
                <rect x="38" y="146" width="844" height="6" rx="1" fill="url(#gradPalcoFrente)" stroke="#141A16" stroke-width="1.6"/>
                <line x1="190" y1="134" x2="178" y2="146" stroke="#3E2723" stroke-width="1" opacity="0.55"/>
                <line x1="345" y1="134" x2="339" y2="146" stroke="#3E2723" stroke-width="1" opacity="0.55"/>
                <line x1="460" y1="134" x2="460" y2="146" stroke="#3E2723" stroke-width="1" opacity="0.55"/>
                <line x1="575" y1="134" x2="581" y2="146" stroke="#3E2723" stroke-width="1" opacity="0.55"/>
                <line x1="730" y1="134" x2="742" y2="146" stroke="#3E2723" stroke-width="1" opacity="0.55"/>
                <polygon points="78,140 102,140 106,146 74,146" fill="#263238" stroke="#141A16" stroke-width="1.3" stroke-linejoin="round"/>
                <line x1="81" y1="143" x2="99" y2="143" stroke="#4CAF50" stroke-width="1.4"/>
                <polygon points="818,140 842,140 846,146 814,146" fill="#263238" stroke="#141A16" stroke-width="1.3" stroke-linejoin="round"/>
                <line x1="821" y1="143" x2="839" y2="143" stroke="#4CAF50" stroke-width="1.4"/>
                <rect x="225" y="147.5" width="14" height="2.8" rx="1" fill="#4CAF50"/>
                <rect x="385" y="147.5" width="14" height="2.8" rx="1" fill="#FFA726"/>
                <rect x="522" y="147.5" width="14" height="2.8" rx="1" fill="#EF5350"/>
                <rect x="682" y="147.5" width="14" height="2.8" rx="1" fill="#FDD835"/>
                <g class="bumbo-anim">
                    <rect x="68" y="88" width="26" height="46" rx="3" fill="#1F2922" stroke="#141A16" stroke-width="1.6"/>
                    <circle cx="81" cy="101" r="6" fill="#263238" stroke="#4CAF50" stroke-width="1.4"/>
                    <circle cx="81" cy="101" r="2.2" fill="#141A16"/>
                    <circle cx="81" cy="120" r="8.5" fill="#263238" stroke="#4CAF50" stroke-width="1.6"/>
                    <circle cx="81" cy="120" r="3.2" fill="#141A16"/>
                </g>
                <g class="bumbo-anim">
                    <rect x="826" y="88" width="26" height="46" rx="3" fill="#1F2922" stroke="#141A16" stroke-width="1.6"/>
                    <circle cx="839" cy="101" r="6" fill="#263238" stroke="#4CAF50" stroke-width="1.4"/>
                    <circle cx="839" cy="101" r="2.2" fill="#141A16"/>
                    <circle cx="839" cy="120" r="8.5" fill="#263238" stroke="#4CAF50" stroke-width="1.6"/>
                    <circle cx="839" cy="120" r="3.2" fill="#141A16"/>
                </g>                
            </svg>

            <svg class="nota-flut nf-1" width="18" height="22" viewBox="0 0 18 22" fill="none">
                <circle cx="5" cy="17" r="3" fill="#2E7D32"/><path d="M8 17 V4 L15 2 V14" stroke="#2E7D32" stroke-width="1.7" stroke-linecap="round"/><circle cx="12" cy="14" r="3" fill="#2E7D32"/>
            </svg>
            <svg class="nota-flut nf-2" width="16" height="20" viewBox="0 0 16 20" fill="none">
                <circle cx="5" cy="15" r="3.2" fill="#EF6C00"/><path d="M8.2 15 V3 L14 5" stroke="#EF6C00" stroke-width="1.7" stroke-linecap="round"/>
            </svg>
            <svg class="nota-flut nf-3" width="18" height="22" viewBox="0 0 18 22" fill="none">
                <circle cx="5" cy="17" r="3" fill="#D32F2F"/><path d="M8 17 V4 L15 2 V14" stroke="#D32F2F" stroke-width="1.7" stroke-linecap="round"/><circle cx="12" cy="14" r="3" fill="#D32F2F"/>
            </svg>
            <svg class="nota-flut nf-4" width="16" height="20" viewBox="0 0 16 20" fill="none">
                <circle cx="5" cy="15" r="3.2" fill="#F9A825"/><path d="M8.2 15 V3 L14 5" stroke="#F9A825" stroke-width="1.7" stroke-linecap="round"/>
            </svg>

            <div class="musico-box m-brocolis">
                <svg width="82" height="84" viewBox="0 0 82 84" fill="none" style="overflow:visible;">
                    <defs>
                        <linearGradient id="gradCauleBroc" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#C5E1A5"/>
                            <stop offset="60%" stop-color="#9CCC65"/>
                            <stop offset="100%" stop-color="#689F38"/>
                        </linearGradient>
                        <linearGradient id="gradCopaBroc" x1="20%" y1="0%" x2="80%" y2="100%">
                            <stop offset="0%" stop-color="#81C784"/>
                            <stop offset="55%" stop-color="#388E3C"/>
                            <stop offset="100%" stop-color="#1B5E20"/>
                        </linearGradient>
                        <linearGradient id="gradGuitarraRed" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#FF5252"/>
                            <stop offset="55%" stop-color="#D32F2F"/>
                            <stop offset="100%" stop-color="#8E0000"/>
                        </linearGradient>
                    </defs>
                    <ellipse cx="32" cy="81" rx="18" ry="2.8" fill="#141A16" opacity="0.22"/>
                    <path d="M25 63 V79 M38 63 V79" stroke="#558B2F" stroke-width="2.4" stroke-linecap="round"/>
                    <path d="M25 63 V79 M38 63 V79" stroke="#141A16" stroke-width="1.2" stroke-linecap="round"/>
                    <path d="M20 80 H27 C27 77.5 22 77.5 20 80 Z" fill="#1B5E20" stroke="#141A16" stroke-width="1.4"/>
                    <path class="pe-batida" d="M36 80 H43 C43 77.5 38 77.5 36 80 Z" fill="#1B5E20" stroke="#141A16" stroke-width="1.4"/>

                    <g class="tronco-brocolis">
                        <path d="M22 41 L24 65 H39 L41 41 Z" fill="url(#gradCauleBroc)" stroke="#141A16" stroke-width="1.8" stroke-linejoin="round"/>
                        <path d="M35 41 L34 65 H39 L41 41 Z" fill="#558B2F" opacity="0.45"/>

                        <g class="copa-brocolis">
                            <circle cx="16" cy="31" r="10" fill="#2E7D32" stroke="#141A16" stroke-width="1.6"/>
                            <circle cx="47" cy="31" r="10" fill="#2E7D32" stroke="#141A16" stroke-width="1.6"/>
                            <circle cx="31.5" cy="21" r="12" fill="#43A047" stroke="#141A16" stroke-width="1.6"/>
                            <path d="M12 40 C6 36 8 25 16 25 C18 16 28 13 33 18 C39 13 49 17 49 26 C56 28 56 38 49 41 Z" fill="url(#gradCopaBroc)" stroke="#141A16" stroke-width="1.8" stroke-linejoin="round"/>
                            <path d="M20 24 C23 20 28 20 30 23 M36 25 C39 22 43 23 44 26" stroke="#A5D6A7" stroke-width="1.5" stroke-linecap="round"/>
                        </g>

                        <path d="M22 46 H41" stroke="#141A16" stroke-width="1.5"/>
                        <rect x="23" y="45" width="7.5" height="5" rx="1.5" fill="#141A16"/>
                        <rect x="32.5" y="45" width="7.5" height="5" rx="1.5" fill="#141A16"/>
                        <line x1="25" y1="46.5" x2="27" y2="48.5" stroke="#4FC3F7" stroke-width="1" stroke-linecap="round"/>
                        <line x1="34.5" y1="46.5" x2="36.5" y2="48.5" stroke="#4FC3F7" stroke-width="1" stroke-linecap="round"/>
                        <path d="M29 53 Q32 56 35 53" stroke="#141A16" stroke-width="1.4" stroke-linecap="round"/>

                        <g class="guitarra-anim">
                            <path d="M18 59 C14 55 17 49 23 51 L33 54 C36 55 36 61 31 62 L22 62 C19 62 18 60 18 59 Z" fill="url(#gradGuitarraRed)" stroke="#141A16" stroke-width="1.7"/>
                            <path d="M23 53 L29 55 C31 56 31 59 28 60 L23 59 Z" fill="#FFFFFF" opacity="0.9"/>
                            <circle cx="25.5" cy="56.5" r="1.8" fill="#FFD54F" stroke="#141A16" stroke-width="0.7"/>
                            <line x1="34" y1="54" x2="60" y2="43" stroke="#5D4037" stroke-width="2.6" stroke-linecap="round"/>
                            <line x1="34" y1="54" x2="60" y2="43" stroke="#FFD54F" stroke-width="0.8" stroke-linecap="round"/>
                            <path d="M59 41 L64 39 L65 43 L60 45 Z" fill="#D32F2F" stroke="#141A16" stroke-width="1.3"/>
                            <path d="M40 48 Q45 50 48 48" stroke="#689F38" stroke-width="2.2" stroke-linecap="round"/>
                            <path d="M40 48 Q45 50 48 48" stroke="#141A16" stroke-width="1.1" stroke-linecap="round"/>
                            <path class="palheta-brocolis" d="M23 48 Q19 54 25 58" stroke="#141A16" stroke-width="1.8" stroke-linecap="round"/>
                        </g>

                        <path class="onda-1" d="M67 35 C71 39 71 45 67 49" stroke="#D32F2F" stroke-width="1.6" stroke-linecap="round"/>
                        <path class="onda-2" d="M72 31 C77 37 77 47 72 53" stroke="#FF8A80" stroke-width="1.4" stroke-linecap="round"/>
                    </g>
                </svg>
            </div>

            <div class="musico-box m-cenoura">
                <svg width="74" height="88" viewBox="0 0 74 88" fill="none" style="overflow:visible;">
                    <defs>
                        <linearGradient id="gradCenoura3D" x1="15%" y1="0%" x2="85%" y2="100%">
                            <stop offset="0%" stop-color="#FFB74D"/>
                            <stop offset="45%" stop-color="#FB8C00"/>
                            <stop offset="100%" stop-color="#E65100"/>
                        </linearGradient>
                    </defs>
                    <ellipse cx="30" cy="85" rx="16" ry="2.8" fill="#141A16" opacity="0.22"/>
                    <path d="M24 66 V83 M35 66 V83" stroke="#E65100" stroke-width="2.2" stroke-linecap="round"/>
                    <path d="M24 66 V83 M35 66 V83" stroke="#141A16" stroke-width="1.1" stroke-linecap="round"/>
                    <path d="M19 84 H26 C26 81.5 21 81.5 19 84 Z" fill="#141A16" stroke="#141A16" stroke-width="1.4"/>
                    <path class="pe-batida" d="M34 84 H41 C41 81.5 36 81.5 34 84 Z" fill="#141A16" stroke="#141A16" stroke-width="1.4"/>

                    <line x1="54" y1="38" x2="54" y2="84" stroke="#37474F" stroke-width="2.2" stroke-linecap="round"/>
                    <line x1="54" y1="38" x2="54" y2="84" stroke="#141A16" stroke-width="1.1" stroke-linecap="round"/>
                    <path d="M47 84 H61" stroke="#141A16" stroke-width="2.2" stroke-linecap="round"/>
                    <circle cx="51" cy="36" r="4.4" fill="#CFD8DC" stroke="#141A16" stroke-width="1.5"/>
                    <line x1="48" y1="35" x2="54" y2="37" stroke="#1B5E20" stroke-width="1.2"/>
                    <path class="onda-1" d="M58 29 C62 33 62 39 58 43" stroke="#FB8C00" stroke-width="1.6" stroke-linecap="round"/>

                    <g class="tronco-cenoura">
                        <g class="topete-cenoura">
                            <path d="M29 22 C22 10 14 12 19 22 Z" fill="#66BB6A" stroke="#141A16" stroke-width="1.6" stroke-linejoin="round"/>
                            <path d="M30 22 C28 8 34 8 32 22 Z" fill="#2E7D32" stroke="#141A16" stroke-width="1.6" stroke-linejoin="round"/>
                            <path d="M31 22 C38 10 45 13 39 22 Z" fill="#66BB6A" stroke="#141A16" stroke-width="1.6" stroke-linejoin="round"/>
                        </g>

                        <path d="M16 26 C16 19 43 19 43 26 L33 68 C32 71 27 71 26 68 Z" fill="url(#gradCenoura3D)" stroke="#141A16" stroke-width="1.8" stroke-linejoin="round"/>
                        <path d="M20 25 C22 22 25 22 27 23" stroke="#FFE0B2" stroke-width="1.6" stroke-linecap="round"/>
                        <path d="M19 34 H24 M35 44 H40 M21 53 H25" stroke="#BF360C" stroke-width="1.3" stroke-linecap="round" opacity="0.65"/>

                        <g class="olho-pisca">
                            <circle cx="25" cy="34" r="2.2" fill="#141A16"/>
                            <circle cx="24.3" cy="33.3" r="0.7" fill="#FFFFFF"/>
                            <circle cx="34" cy="34" r="2.2" fill="#141A16"/>
                            <circle cx="33.3" cy="33.3" r="0.7" fill="#FFFFFF"/>
                        </g>
                        <ellipse class="boca-canta" cx="29.5" cy="41.5" rx="2.6" ry="3.2" fill="#880E4F" stroke="#141A16" stroke-width="1.4"/>

                        <path class="braco-cenoura-esq" d="M17 42 Q10 45 17 50" stroke="#E65100" stroke-width="2.2" stroke-linecap="round"/>
                        <path class="braco-cenoura-esq" d="M17 42 Q10 45 17 50" stroke="#141A16" stroke-width="1.1" stroke-linecap="round"/>
                        <path class="braco-cenoura-mic" d="M40 43 L50 38" stroke="#E65100" stroke-width="2.2" stroke-linecap="round"/>
                        <path class="braco-cenoura-mic" d="M40 43 L50 38" stroke="#141A16" stroke-width="1.1" stroke-linecap="round"/>
                    </g>
                </svg>
            </div>                        
            <div class="musico-box m-tomate">
                <svg width="94" height="96" viewBox="0 -20 94 96" fill="none" style="overflow:visible;">
                    <defs>
                        <radialGradient id="gradTomate3D" cx="38%" cy="30%" r="70%">
                            <stop offset="0%" stop-color="#FF8A80"/>
                            <stop offset="48%" stop-color="#E53935"/>
                            <stop offset="100%" stop-color="#B71C1C"/>
                        </radialGradient>
                        <linearGradient id="gradBateriaAzul" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#42A5F5"/>
                            <stop offset="60%" stop-color="#1565C0"/>
                            <stop offset="100%" stop-color="#0D47A1"/>
                        </linearGradient>
                    </defs>
                    <ellipse cx="47" cy="73" rx="30" ry="3.2" fill="#141A16" opacity="0.22"/>
                    <ellipse cx="47" cy="36" rx="19" ry="15" fill="url(#gradTomate3D)" stroke="#141A16" stroke-width="1.8"/>
                    <path d="M35 28 C37 25 41 24 44 25" stroke="#FFCDD2" stroke-width="1.9" stroke-linecap="round"/>
                    <path d="M47 21 L39 16 L44 21 L47 13 L50 21 L55 16 L47 21 Z" fill="#43A047" stroke="#141A16" stroke-width="1.5" stroke-linejoin="round"/>
                    <path d="M28 35 C28 22 66 22 66 35" stroke="#141A16" stroke-width="1.6"/>
                    <rect x="25.5" y="32" width="3.5" height="7" rx="1.5" fill="#FDD835" stroke="#141A16" stroke-width="1.2"/>
                    <rect x="65" y="32" width="3.5" height="7" rx="1.5" fill="#FDD835" stroke="#141A16" stroke-width="1.2"/>
                    <g class="olho-pisca">
                        <circle cx="41.5" cy="35" r="2" fill="#141A16"/>
                        <circle cx="40.9" cy="34.4" r="0.6" fill="#FFFFFF"/>
                        <circle cx="52.5" cy="35" r="2" fill="#141A16"/>
                        <circle cx="51.9" cy="34.4" r="0.6" fill="#FFFFFF"/>
                    </g>
                    <path d="M43.5 40.5 Q47 44 50.5 40.5" stroke="#141A16" stroke-width="1.5" stroke-linecap="round"/>

                    <line class="be-anim" x1="31" y1="39" x2="20" y2="26" stroke="#8D6E63" stroke-width="2.2" stroke-linecap="round"/>
                    <line class="bd-anim" x1="63" y1="39" x2="74" y2="26" stroke="#8D6E63" stroke-width="2.2" stroke-linecap="round"/>

                    <g class="bumbo-anim">
                        <circle cx="47" cy="58" r="15" fill="url(#gradBateriaAzul)" stroke="#141A16" stroke-width="2"/>
                        <circle cx="47" cy="58" r="11.8" fill="#FAF8F5" stroke="#FFD54F" stroke-width="1.4"/>
                        <circle cx="47" cy="58" r="6.2" fill="#E8F5E9" stroke="#1B5E20" stroke-width="1.6"/>
                        <text x="47" y="60.3" text-anchor="middle" font-family="sans-serif" font-size="6.8" font-weight="900" fill="#1B5E20">G</text>
                    </g>
                    <rect x="17" y="47" width="15" height="9" rx="1.5" fill="url(#gradBateriaAzul)" stroke="#141A16" stroke-width="1.6"/>
                    <line x1="17" y1="50" x2="32" y2="50" stroke="#FFD54F" stroke-width="1.5"/>
                    <line x1="24.5" y1="56" x2="24.5" y2="73" stroke="#37474F" stroke-width="1.8"/>
                    <line x1="74" y1="33" x2="74" y2="73" stroke="#37474F" stroke-width="1.8"/>
                    <ellipse class="prato-anim" cx="74" cy="33" rx="13" ry="2.8" fill="#FDD835" stroke="#8D6E00" stroke-width="1.6"/>
                </svg>
            </div>

            <div class="musico-box m-vagem">
                <svg width="88" height="88" viewBox="0 0 88 88" fill="none" style="overflow:visible;">
                    <defs>
                        <linearGradient id="gradMilho3D" x1="15%" y1="0%" x2="85%" y2="100%">
                            <stop offset="0%" stop-color="#FFF59D"/>
                            <stop offset="50%" stop-color="#FDD835"/>
                            <stop offset="100%" stop-color="#F57F17"/>
                        </linearGradient>
                        <linearGradient id="gradPalhaVerde" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#81C784"/>
                            <stop offset="100%" stop-color="#2E7D32"/>
                        </linearGradient>
                    </defs>
                    <ellipse cx="32" cy="85" rx="16" ry="2.8" fill="#141A16" opacity="0.22"/>
                    <path d="M27 69 V83 M37 69 V83" stroke="#2E7D32" stroke-width="2.2" stroke-linecap="round"/>
                    <path d="M27 69 V83 M37 69 V83" stroke="#141A16" stroke-width="1.1" stroke-linecap="round"/>
                    <path d="M22 84 H29 C29 81.5 24 81.5 22 84 Z" fill="#141A16" stroke="#141A16" stroke-width="1.4"/>
                    <path class="pe-batida" d="M36 84 H43 C43 81.5 38 81.5 36 84 Z" fill="#141A16" stroke="#141A16" stroke-width="1.4"/>

                    <g class="palha-milho">
                        <path d="M32 69 C22 63 18 44 10 34 C18 35 24 46 28 58 Z" fill="url(#gradPalhaVerde)" stroke="#141A16" stroke-width="1.5" stroke-linejoin="round"/>
                        <path d="M32 69 C42 63 46 44 54 34 C46 35 40 46 36 58 Z" fill="url(#gradPalhaVerde)" stroke="#141A16" stroke-width="1.5" stroke-linejoin="round"/>
                    </g>
                    <g class="cabelo-milho">
                        <path d="M31 16 C27 9 20 8 17 12" stroke="#8D6E63" stroke-width="2" stroke-linecap="round" fill="none"/>
                        <path d="M32 16 C30 7 24 5 21 8" stroke="#FFB300" stroke-width="2.1" stroke-linecap="round" fill="none"/>
                        <path d="M32 15 C32 6 36 4 39 7" stroke="#6D4C41" stroke-width="2" stroke-linecap="round" fill="none"/>
                        <path d="M33 16 C37 8 43 7 46 11" stroke="#FDD835" stroke-width="2.1" stroke-linecap="round" fill="none"/>
                        <path d="M32 15 C33 9 30 6 28 5" stroke="#FFF59D" stroke-width="1.4" stroke-linecap="round" fill="none"/>
                    </g>

                    <path d="M32 15 C22 15 21 56 32 67 C43 56 42 15 32 15 Z" fill="url(#gradMilho3D)" stroke="#141A16" stroke-width="1.8" stroke-linejoin="round"/>
                    <path d="M26 20 C24 26 24 38 26 45" stroke="#FFFDE7" stroke-width="1.5" stroke-linecap="round"/>
                    <path d="M27 23 V48 M32 20 V50 M37 23 V48" stroke="#E65100" stroke-width="1.2" stroke-dasharray="2 3" stroke-linecap="round" opacity="0.55"/>

                    <g class="olho-pisca">
                        <circle cx="28.8" cy="28.5" r="1.9" fill="#141A16"/>
                        <circle cx="28.2" cy="27.9" r="0.65" fill="#FFFFFF"/>
                        <circle cx="35.5" cy="28.5" r="1.9" fill="#141A16"/>
                        <circle cx="34.9" cy="27.9" r="0.65" fill="#FFFFFF"/>
                    </g>
                    <path d="M29.5 34 Q32.5 36.5 35.5 33.8" stroke="#141A16" stroke-width="1.4" stroke-linecap="round"/>

                    <path d="M32 70 C19 66 14 53 7 45 C16 45 23 51 32 63 Z" fill="url(#gradPalhaVerde)" stroke="#141A16" stroke-width="1.5" stroke-linejoin="round"/>
                    <path d="M28 65 Q20 55 12 48" stroke="#C8E6C9" stroke-width="1" stroke-linecap="round" opacity="0.8"/>
                    <path d="M32 70 C45 66 50 53 57 45 C48 45 41 51 32 63 Z" fill="url(#gradPalhaVerde)" stroke="#141A16" stroke-width="1.5" stroke-linejoin="round"/>
                    <path d="M36 65 Q44 55 52 48" stroke="#C8E6C9" stroke-width="1" stroke-linecap="round" opacity="0.8"/>

                    <ellipse cx="31" cy="52" rx="10" ry="5.8" transform="rotate(-15 31 52)" fill="#1B5E20" stroke="#141A16" stroke-width="1.7"/>
                    <circle cx="29" cy="52.5" r="2.1" fill="#FFD54F" stroke="#141A16" stroke-width="0.7"/>
                    <line x1="40" y1="49" x2="66" y2="41" stroke="#5D4037" stroke-width="2.6" stroke-linecap="round"/>
                    <line x1="40" y1="49" x2="66" y2="41" stroke="#CFD8DC" stroke-width="0.8" stroke-linecap="round"/>
                    <rect x="65" y="38.5" width="5" height="4" rx="1" transform="rotate(-15 65 38.5)" fill="#1B5E20" stroke="#141A16" stroke-width="1.2"/>

                    <path class="dedilha-milho" d="M22 47 Q20 52 26 53" stroke="#141A16" stroke-width="1.8" stroke-linecap="round"/>
                    <path d="M42 45 Q48 46 52 44" stroke="#141A16" stroke-width="1.6" stroke-linecap="round"/>

                    <path class="onda-1" d="M73 34 C77 38 77 44 73 48" stroke="#2E7D32" stroke-width="1.6" stroke-linecap="round"/>
                </svg>
            </div>
        </div>
        """,
        height=162
    )

elif aba == "📊 Análise de Pedidos":
    st.markdown(
        """
        <div style="background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:6px solid #4CAF50; border-radius:12px; padding:14px 20px; margin-bottom:14px; box-shadow:0 4px 12px rgba(20,26,22,0.12);">
            <div style="display:flex; align-items:center; gap:10px;">
                <span style="background:#2E7D32; color:#FFFFFF; font-size:0.68rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.06em; text-transform:uppercase;">Inteligência & Integração</span>
                <span style="color:#A5D6A7; font-size:0.78rem; font-weight:600;">Carteira BI • Portal Trizy • Portal Atacadão</span>
            </div>
            <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; margin-top:4px;">📊 Análise de Pedidos & Lead Time</div>
            <div style="font-size:0.8rem; color:#D1DDD4; margin-top:2px;">Analise a carteira do BI ou importe os agendamentos do Trizy e Atacadão para cruzar prazos e atualizar datas.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    sub_bi, sub_tz, sub_at = st.tabs([
        "📊 1. Planilha de Pedidos do BI",
        "🚚 2. Portal Trizy",
        "🛒 3. Portal Atacadão"
    ])

    def achar_col_bi(lista_cols, palavras_chave):
        for p in palavras_chave:
            p_l = limpar_texto(p)
            for c in lista_cols:
                if p_l == limpar_texto(c):
                    return c
        for p in palavras_chave:
            p_l = limpar_texto(p)
            for c in lista_cols:
                if p_l in limpar_texto(c):
                    return c
        return None

    def limpar_numero_bi(val_raw):
        s = str(val_raw).strip().replace("R$", "").replace(" ", "")
        if not s or s.lower() in ("nan", "none", "-"):
            return 0.0
        if "," in s and "." in s:
            if s.rfind(",") > s.rfind("."):
                s = s.replace(".", "").replace(",", ".")
            else:
                s = s.replace(",", "")
        elif "," in s:
            s = s.replace(",", ".")
        try:
            return float(s)
        except Exception:
            return 0.0

    def pedido_contido_no_planejamento(ped_bi_str, campo_plan_str):
        p_limpo = str(ped_bi_str).strip()
        c_limpo = str(campo_plan_str).strip()
        if not p_limpo or not c_limpo:
            return False
        if limpar_texto(p_limpo) == limpar_texto(c_limpo):
            return True
        padrao = r"(?<!\d)" + re.escape(p_limpo) + r"(?!\d)"
        return bool(re.search(padrao, c_limpo))
        
    feriados_sys = obter_feriados_sistema()
    mapa_lt = obter_mapa_lead_time()

    def _parse_data_bi_segura(val_raw):
        if val_raw is None or pd.isna(val_raw):
            return pd.NaT
        if isinstance(val_raw, (datetime, pd.Timestamp)):
            return pd.Timestamp(val_raw.year, val_raw.month, val_raw.day)
        s = str(val_raw).strip()
        if not s or s.upper() in ("NAN", "NONE", "NAT", "<NA>", "-"):
            return pd.NaT
        parte_dt = s.split()[0]
        m_iso = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$", parte_dt)
        if m_iso:
            try:
                return pd.Timestamp(int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3)))
            except Exception:
                return pd.NaT
        m_br = re.match(r"^(\d{1,2})[/\-](\d{1,2})[/\-](\d{2,4})$", parte_dt)
        if m_br:
            dia_i, mes_i, ano_i = int(m_br.group(1)), int(m_br.group(2)), int(m_br.group(3))
            if ano_i < 100:
                ano_i += 2000
            try:
                return pd.Timestamp(ano_i, mes_i, dia_i)
            except Exception:
                return pd.NaT
        return pd.to_datetime(s, dayfirst=True, errors="coerce")

    with sub_bi:
        st.markdown(
            """
            <div style="background:#FAF8F5; border:1px solid rgba(27,94,32,0.35); border-left:5px solid #1B5E20; border-radius:10px; padding:10px 14px; margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:0.92rem; font-weight:800; color:#141A16;">📊 1. Planilha de Pedidos do BI (.xls / .xlsx / .csv)</span>
                    <span style="background:#DCFCE7; color:#166534; font-size:0.64rem; font-weight:800; padding:2px 8px; border-radius:6px; text-transform:uppercase;">Carteira & SLA</span>
                </div>
                <div style="font-size:0.76rem; color:#5A635C; margin-top:3px;">Suba a carteira exportada do BI para compilar os SKUs por pedido, cruzar com o Lead Time e flagar os pedidos para o Planejamento.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        with st.container(border=True):
            c_up_bi, c_cfg_bi = st.columns((3, 1))
            with c_up_bi:
                arquivo_bi = st.file_uploader("📂 Planilha de Pedidos do BI (.xls, .xlsx, .csv):", type=("xls", "xlsx", "csv"), key="up_bi_analise")
            with c_cfg_bi:
                limite_critico = st.number_input("⚠️ Limite Crítico (dias úteis p/ carregar):", min_value=0.0, max_value=15.0, value=2.0, step=0.5)
        if arquivo_bi is not None:
            st.session_state["bi_mem_cache"] = {
                "name": arquivo_bi.name,
                "size": arquivo_bi.size,
                "bytes": arquivo_bi.getvalue(),
            }
        elif "bi_mem_cache" in st.session_state:
            _bi_c = st.session_state["bi_mem_cache"]
            arquivo_bi = io.BytesIO(_bi_c["bytes"])
            arquivo_bi.name = _bi_c["name"]
            arquivo_bi.size = _bi_c["size"]
            c_m1, c_m2 = st.columns([4, 1], vertical_alignment="center")
            c_m1.info(f"📎 Arquivo do BI mantido na memória: **{_bi_c['name']}**")
            if c_m2.button("🗑️ Limpar", key="btn_limpar_bi_mem", use_container_width=True):
                del st.session_state["bi_mem_cache"]
                st.rerun()
                
        if arquivo_bi is not None:
            assinatura_bi = f"{arquivo_bi.name}_{arquivo_bi.size}"
            if st.session_state.get("bi_assinatura_cols") != assinatura_bi:
                try:
                    cab_bytes = arquivo_bi.read(8)
                    arquivo_bi.seek(0)
                    if cab_bytes.startswith(b"PK\x03\x04"):
                        import openpyxl
                        wb_cab = openpyxl.load_workbook(arquivo_bi, read_only=True, data_only=True)
                        cols_detectadas = list()
                        for nm_aba in wb_cab.sheetnames:
                            ws_c = wb_cab[nm_aba]
                            for row_c in ws_c.iter_rows(max_row=5, values_only=True):
                                if row_c and sum(1 for v in row_c if v is not None and str(v).strip() != "") >= 2:
                                    cols_detectadas = [str(c).strip() if c is not None and str(c).strip() != "" else f"Col_{i+1}" for i, c in enumerate(row_c)]
                                    break
                            if cols_detectadas:
                                break
                        wb_cab.close()
                    elif cab_bytes.startswith(b"\xd0\xcf\x11\xe0"):
                        df_cab = pd.read_excel(arquivo_bi, nrows=2, dtype=str)
                        cols_detectadas = [str(c).strip() for c in df_cab.columns]
                    else:
                        primeira_linha_txt = arquivo_bi.readline().decode("utf-8-sig", errors="ignore")
                        arquivo_bi.seek(0)
                        sep_bi = ";" if primeira_linha_txt.count(";") >= primeira_linha_txt.count(",") else ","
                        try:
                            df_cab = pd.read_csv(arquivo_bi, sep=sep_bi, nrows=2, dtype=str, encoding="utf-8-sig", on_bad_lines="skip")
                        except Exception:
                            arquivo_bi.seek(0)
                            df_cab = pd.read_csv(arquivo_bi, sep=sep_bi, nrows=2, dtype=str, encoding="latin-1", on_bad_lines="skip")
                        cols_detectadas = [str(c).strip() for c in df_cab.columns]
    
                    st.session_state["bi_cols_disponiveis"] = cols_detectadas
                    st.session_state["bi_assinatura_cols"] = assinatura_bi
                    st.session_state.pop("bi_compilado_cache", None)
                except Exception as e_cab:
                    st.error(f"Erro ao ler cabeçalho do BI: {e_cab}")
    
        cols_bi = st.session_state.get("bi_cols_disponiveis", list())
        if arquivo_bi is not None and cols_bi:
            try:
                with st.expander("⚙️ Mapeamento das Colunas do BI (confirme se estão corretas)", expanded=True):
                    def _opcoes_bi(termos):
                        enc = achar_col_bi(cols_bi, termos)
                        return ["(Nenhum)"] + cols_bi, (cols_bi.index(enc) + 1) if enc in cols_bi else 0
    
                    m1, m2, m3, m4, m5 = st.columns(5)
                    op_ped, idx_ped = _opcoes_bi(("PEDIDO", "CARGA", "ORDEM", "NUMERO", "DOCUMENTO"))
                    col_ped_bi = m1.selectbox("Número do Pedido / Carga:", op_ped, index=idx_ped)
                    op_fil, idx_fil = _opcoes_bi(("FILIAL", "UNIDADE", "LOCAL", "CD", "DEPOSITO", "EMPRESA"))
                    col_filial_bi = m2.selectbox("Filial (Local Carreg.):", op_fil, index=idx_fil)
                    op_cli, idx_cli = _opcoes_bi(("CLIENTE", "DESTINATARIO", "RAZAO"))
                    col_cli_bi = m3.selectbox("Cliente (Opcional):", op_cli, index=idx_cli)
                    op_uf, idx_uf = _opcoes_bi(("UF", "ESTADO"))
                    col_uf_bi = m4.selectbox("Estado (UF):", op_uf, index=idx_uf)
                    op_cid, idx_cid = _opcoes_bi(("CIDADE", "MUNICIPIO"))
                    col_cid_bi = m5.selectbox("Cidade:", op_cid, index=idx_cid)
    
                    m6, m7, m8, m9, m10 = st.columns(5)
                    op_dc, idx_dc = _opcoes_bi(("EMISSAO", "CRIADA", "LANCAMENTO", "CRIACAO", "DATA PEDIDO", "INCLUSAO", "DATA", "FATURAMENTO"))
                    col_dt_cria = m6.selectbox("Data de Criação/Lançamento:", op_dc, index=idx_dc)
                    op_de, idx_de = _opcoes_bi(("ENTREGA", "PREVISAO", "AGENDAMENTO", "PRAZO"))
                    col_dt_ent = m7.selectbox("Data de Entrega:", op_de, index=idx_de)
                    op_val, idx_val = _opcoes_bi(("VALOR", "TOTAL", "FATURAMENTO", "PRECO", "VLR"))
                    col_val_bi = m8.selectbox("Valor do Pedido (R$):", op_val, index=idx_val)
                    op_vol, idx_vol = _opcoes_bi(("VOLUME", "CAIXA", "QTD", "QUANTIDADE", "UNIDADE"))
                    col_vol_bi = m9.selectbox("Qtd de Volumes:", op_vol, index=idx_vol)
                    op_nf, idx_nf = _opcoes_bi(("NOTA FISCAL", "NF", "NFE", "NOTA", "DANFE"))
                    col_nf_bi = m10.selectbox("Nota Fiscal (Opcional):", op_nf, index=idx_nf)
    
                chave_comp = f"{st.session_state.get('bi_assinatura_cols')}|{col_ped_bi}|{col_filial_bi}|{col_cli_bi}|{col_uf_bi}|{col_cid_bi}|{col_dt_cria}|{col_dt_ent}|{col_val_bi}|{col_vol_bi}|{col_nf_bi}"
    
                if st.session_state.get("bi_compilado_cache") is None or st.session_state.get("bi_chave_compilada") != chave_comp:    
                    idx_map = {c: i for i, c in enumerate(cols_bi)}
                    mapa_cols_usar = {
                        "ped": idx_map.get(col_ped_bi, -1),
                        "fil": idx_map.get(col_filial_bi, -1),
                        "cli": idx_map.get(col_cli_bi, -1),
                        "uf": idx_map.get(col_uf_bi, -1),
                        "cid": idx_map.get(col_cid_bi, -1),
                        "dc": idx_map.get(col_dt_cria, -1),
                        "de": idx_map.get(col_dt_ent, -1),
                        "val": idx_map.get(col_val_bi, -1),
                        "vol": idx_map.get(col_vol_bi, -1),
                        "nf": idx_map.get(col_nf_bi, -1),
                    }
                    cols_usar_idx = sorted({v for v in mapa_cols_usar.values() if v >= 0})
    
                    arquivo_bi.seek(0)
                    cab_b = arquivo_bi.read(8)
                    arquivo_bi.seek(0)
    
                    if cab_b.startswith(b"PK\x03\x04"):
                        import openpyxl
                        wb_s = openpyxl.load_workbook(arquivo_bi, read_only=True, data_only=True)
                        linhas_util = list()
                        for nm_aba in wb_s.sheetnames:
                            ws_s = wb_s[nm_aba]
                            achou_hdr = False
                            vazias = 0
                            for r_vals in ws_s.iter_rows(values_only=True):
                                if not r_vals or not any(v is not None and str(v).strip() != "" for v in r_vals):
                                    vazias += 1
                                    if achou_hdr and vazias >= 30:
                                        break
                                    continue
                                vazias = 0
                                if not achou_hdr:
                                    achou_hdr = True
                                    continue
                                n_c = len(r_vals)
                                linhas_util.append([r_vals[idx_u] if idx_u < n_c else "" for idx_u in cols_usar_idx])
                            if achou_hdr:
                                break
                        wb_s.close()
                        df_raw_min = pd.DataFrame(linhas_util, columns=cols_usar_idx).astype(str)
                        del linhas_util
                    elif cab_b.startswith(b"\xd0\xcf\x11\xe0"):
                        df_raw_min = pd.read_excel(arquivo_bi, usecols=cols_usar_idx, dtype=str)
                        df_raw_min.columns = cols_usar_idx
                    else:
                        primeira_linha_b = arquivo_bi.readline().decode("utf-8-sig", errors="ignore")
                        arquivo_bi.seek(0)
                        sep_bi_b = ";" if primeira_linha_b.count(";") >= primeira_linha_b.count(",") else ","
                        try:
                            df_raw_min = pd.read_csv(arquivo_bi, sep=sep_bi_b, dtype=str, usecols=cols_usar_idx, encoding="utf-8-sig", on_bad_lines="skip")
                        except Exception:
                            arquivo_bi.seek(0)
                            df_raw_min = pd.read_csv(arquivo_bi, sep=sep_bi_b, dtype=str, usecols=cols_usar_idx, encoding="latin-1", on_bad_lines="skip")
                        df_raw_min.columns = cols_usar_idx
    
                    df_raw_min = df_raw_min.fillna("")
    
                    def _col_min(chave_m):
                        ix = mapa_cols_usar[chave_m]
                        if ix >= 0 and ix in df_raw_min.columns:
                            return df_raw_min[ix].astype(str).str.strip()
                        return pd.Series("", index=df_raw_min.index)
    
                    if mapa_cols_usar["ped"] >= 0:
                        s_ped = _col_min("ped").str.replace(r"\.0$", "", regex=True)
                    else:
                        s_ped = pd.Series([f"LINHA-{i+1}" for i in range(len(df_raw_min))], index=df_raw_min.index)
    
                    s_ped_k = s_ped.str.upper()
                    mask_ok = ~s_ped_k.isin(["", "NAN", "NONE", "NULL", "<NA>"])
                    total_linhas_lidas_v = int(mask_ok.sum())
    
                    def _num_vec(s_str):
                        s = s_str.str.replace("R$", "", regex=False).str.replace(" ", "", regex=False)
                        tem_v = s.str.contains(",", na=False)
                        tem_p = s.str.contains(r"\.", na=False)
                        s_amb = s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
                        s_vir = s.str.replace(",", ".", regex=False)
                        s = s.where(~(tem_v & tem_p), s_amb).where(~(tem_v & ~tem_p), s_vir)
                        return pd.to_numeric(s, errors="coerce").fillna(0.0)
    
                    df_ag = pd.DataFrame({
                        "ped_k": s_ped_k[mask_ok],
                        "ped_exib": s_ped[mask_ok],
                        "filial": _col_min("fil")[mask_ok],
                        "cliente": _col_min("cli")[mask_ok],
                        "uf": _col_min("uf")[mask_ok],
                        "cidade": _col_min("cid")[mask_ok],
                        "dc_raw": _col_min("dc")[mask_ok],
                        "de_raw": _col_min("de")[mask_ok],
                        "val": _num_vec(_col_min("val")[mask_ok]),
                        "vol": _num_vec(_col_min("vol")[mask_ok]),
                        "qtd": 1,
                        "nf": _col_min("nf")[mask_ok].str.replace(r"\.0$", "", regex=True)
                    })
                    del df_raw_min
    
                    for col_txt_ag in ("filial", "cliente", "uf", "cidade", "dc_raw", "de_raw", "nf"):
                        df_ag[col_txt_ag] = df_ag[col_txt_ag].where(~df_ag[col_txt_ag].str.upper().isin(["NAN", "NONE", "NULL", "-", "<NA>"]), "")
                    nf_norm_chk = df_ag["nf"].str.replace(r"^NF\s*", "", case=False, regex=True).str.strip().str.lstrip("0")
                    ped_norm_chk = df_ag["ped_exib"].str.strip().str.lstrip("0")
                    df_ag["nf"] = df_ag["nf"].where(nf_norm_chk != ped_norm_chk, "")
    
                    # Agregação 100% nativa em C (sem funções Python lentas por grupo)
                    df_somas = df_ag.groupby("ped_k", sort=False, as_index=False).agg(
                        ped_exib=("ped_exib", "first"),
                        filial=("filial", "max"),
                        cliente=("cliente", "max"),
                        uf=("uf", "max"),
                        cidade=("cidade", "max"),
                        dc_raw=("dc_raw", "max"),
                        de_raw=("de_raw", "max"),
                        val=("val", "sum"),
                        vol=("vol", "sum"),
                        qtd=("qtd", "sum")
                    )
                    df_nfs_grp = (
                        df_ag[df_ag["nf"] != ""][["ped_k", "nf"]]
                        .drop_duplicates()
                        .groupby("ped_k", sort=False)["nf"]
                        .apply(list)
                        .reset_index()
                    )
                    df_grp = pd.merge(df_somas, df_nfs_grp, on="ped_k", how="left")
                    del df_ag, df_somas, df_nfs_grp
    
                    df_grp["dt_c_vec"] = df_grp["dc_raw"].apply(_parse_data_bi_segura)
                    df_grp["dt_e_vec"] = df_grp["de_raw"].apply(_parse_data_bi_segura)
    
                    pedidos_compilados = {}
                    ordem_pedidos_bi = list()
                    for rg in df_grp.itertuples(index=False):
                        pk = rg.ped_k
                        ordem_pedidos_bi.append(pk)
                        pedidos_compilados[pk] = {
                            "ped_exib": rg.ped_exib,
                            "filial": rg.filial,
                            "cliente": rg.cliente,
                            "uf": rg.uf,
                            "cidade": rg.cidade,
                            "valor_num": float(rg.val),
                            "vol_num": int(round(float(rg.vol))),
                            "qtd_itens": int(rg.qtd),
                            "nfs": rg.nf if isinstance(rg.nf, list) else list(),
                            "dt_c": rg.dt_c_vec,
                            "dt_e": rg.dt_e_vec
                        }
                    del df_grp
    
                    st.session_state["bi_compilado_cache"] = (pedidos_compilados, ordem_pedidos_bi, total_linhas_lidas_v)
                    st.session_state["bi_chave_compilada"] = chave_comp
    
                if st.session_state.get("bi_compilado_cache") is None:
                    st.info("👆 Confirme as colunas acima e clique em **🚀 Processar e Analisar Carteira do BI**.")
                    st.stop()
    
                pedidos_compilados, ordem_pedidos_bi, total_linhas_lidas = st.session_state["bi_compilado_cache"]
    
                if not ordem_pedidos_bi:
                    st.warning("Nenhum pedido válido encontrado com as colunas mapeadas.")
                else:
                    df_plan_exist = carregar_dados("planejamento")
                    peds_plan_exatos = set()
                    peds_plan_tokens = set()
                    mapa_plan_por_ped = {}
                    if not df_plan_exist.empty and "Nº Pedido" in df_plan_exist.columns:
                        for idx_pe, r_pe in df_plan_exist.iterrows():
                            p_limp = limpar_texto(r_pe.get("Nº Pedido", ""))
                            if p_limp:
                                peds_plan_exatos.add(p_limp)
                                mapa_plan_por_ped[p_limp] = (idx_pe, r_pe)
                                for tok in re.findall(r"[A-Z0-9]+", p_limp):
                                    peds_plan_tokens.add(tok)
                                    if tok not in mapa_plan_por_ped:
                                        mapa_plan_por_ped[tok] = (idx_pe, r_pe)
    
                    hoje_dt = pd.Timestamp(datetime.now(FUSO_BR).date())
                    linhas_analise = list()
                    cidades_sem_lt = set()
                    alteracoes_entrega = list()
    
                    for ped_k_raw in ordem_pedidos_bi:
                        comp = pedidos_compilados[ped_k_raw]
                        ped_val = comp["ped_exib"]
                        ped_k = limpar_texto(ped_val)
                        fil_val = comp["filial"]
                        cli_val = comp["cliente"]
                        uf_val = limpar_texto(comp["uf"])
                        cid_val = limpar_texto(comp["cidade"])
                        valor_num = comp["valor_num"]
                        vol_num = comp["vol_num"]
                        qtd_skus_ped = comp["qtd_itens"]
                        nf_raw = " | ".join(comp["nfs"])
                        dt_c = comp["dt_c"]
                        dt_e = comp["dt_e"]
    
                        lt_info = mapa_lt.get((uf_val, cid_val))
                        if lt_info is None and (uf_val or cid_val):
                            cidades_sem_lt.add(f"{cid_val}/{uf_val}")
    
                        if pd.notna(dt_c) and pd.notna(dt_e) and lt_info is not None:
                            lt_dias, dias_rota, km_val, fc_val, ft_val = calcular_dias_rota_efetivos(lt_info)
                            km_tag_bi = f" • {int(round(km_val))}km" if km_val is not None else ""
                            veic_sug = "CARRETA" if vol_num > 1800 else "TRUCK"
                            frete_sug_num = (fc_val if veic_sug == "CARRETA" else ft_val) or 0.0
                            frete_sug_fmt = f"R$ {frete_sug_num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if frete_sug_num > 0 else "-"
                            dt_sug_carreg = subtrair_dias_uteis(dt_e, dias_rota, feriados_sys)
                            uteis_desde_criacao = contar_dias_uteis_entre(dt_c, hoje_dt, feriados_sys)
                            uteis_ate_carreg = contar_dias_uteis_entre(hoje_dt, dt_sug_carreg, feriados_sys)
                            janela_exp = uteis_ate_carreg
    
                            if uteis_ate_carreg < 0:
                                status_sla = "🔴 Atrasado p/ Carregar"
                                ordem_prio = 1
                            elif uteis_ate_carreg == 0:
                                status_sla = "🟠 Carregar Hoje"
                                ordem_prio = 2
                            elif uteis_ate_carreg <= limite_critico or uteis_desde_criacao > 1:
                                status_sla = "🟡 Atenção / Operação Apertada"
                                ordem_prio = 3
                            else:
                                status_sla = "🟢 Viável / No Prazo"
                                ordem_prio = 4
    
                            dt_lim_str = dt_sug_carreg.strftime("%d/%m/%Y")
                            obs_criacao = f"{uteis_desde_criacao}d úteis (SLA 1d)" if uteis_desde_criacao <= 1 else f"⚠️ {uteis_desde_criacao}d úteis (perdeu {uteis_desde_criacao - 1}d)"
                            rota_str = f"{lt_dias}d ({dias_rota}d rota{km_tag_bi})"
                        else:
                            janela_exp = None
                            dt_lim_str = "-"
                            obs_criacao = "-"
                            veic_sug = "CARRETA" if vol_num > 1800 else "TRUCK"
                            frete_sug_fmt = "-"
                            lt_tot_exib = lt_info[0] if isinstance(lt_info, tuple) else lt_info
                            rota_str = f"{lt_tot_exib}d" if lt_tot_exib is not None else "-"
                            status_sla = "⚪ Sem Lead Time / Data Inválida"
                            ordem_prio = 5
    
                        esta_no_plan = (ped_k in peds_plan_exatos) or (ped_k in peds_plan_tokens)
                        ja_wms = "🚚 Já no Planejamento" if esta_no_plan else "🆕 Novo (Fora do WMS)"
                        valor_fmt = f"R$ {valor_num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    
                        if esta_no_plan and pd.notna(dt_e) and ped_k in mapa_plan_por_ped:
                            nova_ent_str = dt_e.strftime("%d/%m/%Y")
                            idx_pe, r_pe = mapa_plan_por_ped[ped_k]
                            ent_ant_str = formatar_data_br_str(r_pe.get("Data da entrega", ""))
                            if ent_ant_str != nova_ent_str:
                                alteracoes_entrega.append({
                                    "idx_plan": idx_pe,
                                    "Pedido": ped_val,
                                    "Cliente": cli_val or str(r_pe.get("Cliente", "")),
                                    "Entrega Anterior": ent_ant_str if ent_ant_str else "- (Sem data)",
                                    "Nova Entrega (BI)": nova_ent_str,
                                    "Nova Sugestão Carreg.": dt_lim_str
                                })
    
                        linhas_analise.append({
                            "Programar": False,
                            "Prioridade": ordem_prio,
                            "Status SLA": status_sla,
                            "Filial": fil_val if fil_val else "-",
                            "Pedido": ped_val,
                            "SKUs": qtd_skus_ped,
                            "Nota Fiscal": nf_raw if nf_raw else "-",
                            "NF_Raw": nf_raw,
                            "Cliente": cli_val,
                            "Cidade": cid_val,
                            "UF": uf_val,
                            "Valor_Num": valor_num,
                            "Valor (R$)": valor_fmt,
                            "Volumes": vol_num,
                            "Criação": dt_c.strftime("%d/%m/%Y") if pd.notna(dt_c) else "-",
                            "Tempo Parado": obs_criacao,
                            "Entrega": dt_e.strftime("%d/%m/%Y") if pd.notna(dt_e) else "-",
                            "LT Total (Rota)": rota_str,
                            "Dias Úteis p/ Carregar": janela_exp,
                            "Sugestão Carregamento": dt_lim_str,
                            "Veículo Sugerido": veic_sug,
                            "Frete Tabela": frete_sug_fmt,
                            "Situação WMS": ja_wms
                        })
    
                    df_res_bi = pd.DataFrame(linhas_analise)
    
                    if not df_res_bi.empty:
                        df_res_bi = df_res_bi.sort_values(by=["Prioridade", "Dias Úteis p/ Carregar"], ascending=[True, True], na_position="last").reset_index(drop=True)
    
                        if total_linhas_lidas > len(df_res_bi):
                            st.info(f"🧩 **Compilação automática:** {total_linhas_lidas} linhas de itens do BI foram consolidadas em **{len(df_res_bi)} pedido(s) único(s)** com valores e volumes somados.")

                        if cidades_sem_lt:
                            st.warning(f"⚠️ **{len(cidades_sem_lt)} cidade(s)** não encontrada(s) na aba `lead time`: {', '.join(sorted(list(cidades_sem_lt))[:10])}")

                        qtd_atrasados_bi = int(df_res_bi["Prioridade"].isin([1, 2]).sum())
                        qtd_atencao_bi = int((df_res_bi["Prioridade"] == 3).sum())
                        qtd_prazo_bi = int((df_res_bi["Prioridade"] == 4).sum())
                        tot_val_str = f"R$ {df_res_bi['Valor_Num'].sum():,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                        tot_vol_str = f"{int(df_res_bi['Volumes'].sum()):,}".replace(",", ".")

                        def _card_kpi_bi(titulo, valor, bg, borda, cor_tit, cor_val):
                            return (
                                f"<div style='background:{bg}; border:1px solid {borda}44; border-left:4px solid {borda}; "
                                f"border-radius:10px; padding:8px 12px; margin-bottom:10px; box-shadow:0 2px 5px rgba(0,0,0,0.03);'>"
                                f"<div style='font-size:0.67rem; text-transform:uppercase; letter-spacing:0.04em; font-weight:700; color:{cor_tit}; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;'>{titulo}</div>"
                                f"<div style='font-size:1.28rem; font-weight:800; color:{cor_val}; margin-top:2px;'>{valor}</div>"
                                f"</div>"
                            )

                        k1, k2, k3, k4, k5, k6 = st.columns(6, gap="small")
                        k1.markdown(_card_kpi_bi("📦 Pedidos Únicos", f"{len(df_res_bi):,}".replace(",", "."), "#FAF8F5", "#1B5E20", "#4A544D", "#141A16"), unsafe_allow_html=True)
                        k2.markdown(_card_kpi_bi("🔴/🟠 Críticos/Hoje", qtd_atrasados_bi, "#FEF2F2", "#DC2626", "#991B1B", "#7F1D1D"), unsafe_allow_html=True)
                        k3.markdown(_card_kpi_bi("🟡 Atenção", qtd_atencao_bi, "#FFFBEB", "#D97706", "#92400E", "#78350F"), unsafe_allow_html=True)
                        k4.markdown(_card_kpi_bi("🟢 No Prazo", qtd_prazo_bi, "#ECFDF5", "#059669", "#065F46", "#064E3B"), unsafe_allow_html=True)
                        k5.markdown(_card_kpi_bi("💰 Valor Carteira", tot_val_str, "linear-gradient(135deg, #141A16 0%, #1E3323 100%)", "#4CAF50", "#A5D6A7", "#FFFFFF"), unsafe_allow_html=True)
                        k6.markdown(_card_kpi_bi("🧊 Total Volumes", tot_vol_str, "#F0F9FF", "#0284C7", "#075985", "#0C4A6E"), unsafe_allow_html=True)

                        df_com_nf = df_res_bi[(df_res_bi["NF_Raw"] != "") & (df_res_bi["Situação WMS"] == "🚚 Já no Planejamento")]
                        lista_previa_nf = list()
                        if not df_com_nf.empty and not df_plan_exist.empty:
                            for _, r_nf_p in df_com_nf.iterrows():
                                ped_alvo_p = r_nf_p["Pedido"]
                                nf_nova_p = f"NF {r_nf_p['NF_Raw']}" if not str(r_nf_p["NF_Raw"]).upper().startswith("NF") else str(r_nf_p["NF_Raw"])
                                for idx_pp, r_pp in df_plan_exist.iterrows():
                                    if pedido_contido_no_planejamento(ped_alvo_p, r_pp.get("Nº Pedido", "")):
                                        atual_nf_p = str(r_pp.get("Nota Fiscal", "")).strip()
                                        if atual_nf_p.lower() in ("nan", "none", "-"):
                                            atual_nf_p = ""
                                        partes_nf_p = [x.strip() for x in atual_nf_p.split("|") if x.strip()]
                                        if nf_nova_p not in partes_nf_p:
                                            lista_previa_nf.append({
                                                "Pedido": ped_alvo_p,
                                                "Cliente": r_nf_p["Cliente"] or str(r_pp.get("Cliente", "")),
                                                "NF Atual no WMS": atual_nf_p if atual_nf_p else "— (Sem NF)",
                                                "Nova NF (BI)": nf_nova_p
                                            })

                        tab_bi_alerta, tab_bi_nf, tab_bi_cart = st.tabs([
                            "🚨 1. Alerta Comercial",
                            "🧾 2. Notas Fiscais",
                            "📦 3. Carteira & Imputar Pedidos"
                        ])

                        with tab_bi_alerta:
                            total_no_wms_al = int((df_res_bi["Situação WMS"] == "🚚 Já no Planejamento").sum())
                            total_com_ent_al = int((df_res_bi["Entrega"] != "-").sum())

                            if alteracoes_entrega:
                                col_card_al_err, _ = st.columns((2.5, 1.5))
                                with col_card_al_err.container(border=False):
                                    st.markdown(
                                        """
                                        <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                                            <span style="background:#B91C1C; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🚨 ALERTA COMERCIAL</span>
                                            <span style="color:#7F1D1D; font-size:0.84rem; font-weight:700;">Divergência de Data de Entrega detectada</span>
                                        </div>
                                        """,
                                        unsafe_allow_html=True
                                    )
                                    ka1, ka2, ka3 = st.columns(3, gap="small")
                                    ka1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🚚 Ativos no WMS</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{total_no_wms_al} no Planejamento</div></div>", unsafe_allow_html=True)
                                    ka2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📅 Datas Conferidas</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{total_com_ent_al} pedido(s) no BI</div></div>", unsafe_allow_html=True)
                                    ka3.markdown(f"<div style='background:#FEF2F2; border:1px solid #EF4444; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#991B1B; text-transform:uppercase;'>⚠️ Alterações</div><div style='font-size:0.86rem; font-weight:800; color:#991B1B; margin-top:2px;'>{len(alteracoes_entrega)} pedido(s) alterado(s)</div></div>", unsafe_allow_html=True)
                                st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

                                with st.container(border=True):
                                    st.dataframe(pd.DataFrame(alteracoes_entrega).drop(columns=["idx_plan"]), use_container_width=True, hide_index=True)

                                    enviar_notif_bi = st.checkbox(
                                        "🔔 Disparar alerta de notificação para toda a equipe no sistema",
                                        value=True,
                                        key="chk_enviar_notif_bi"
                                    )

                                    if st.button("🔄 Atualizar Datas no Planejamento", type="primary"):
                                        limpar_cache_operacional()
                                        df_p_alt = carregar_dados("planejamento")
                                        for col_p_a in COLUNAS_PLANEJAMENTO:
                                            if col_p_a not in df_p_alt.columns:
                                                df_p_alt[col_p_a] = ""
                                        df_p_alt["Data da entrega"] = df_p_alt["Data da entrega"].astype(object)
                                        df_p_alt["Notificação"] = df_p_alt["Notificação"].fillna("").astype(object)

                                        updates_por_linha = {}
                                        for item_alt in alteracoes_entrega:
                                            i_p = item_alt["idx_plan"]
                                            if i_p in df_p_alt.index:
                                                updates_por_linha.setdefault(i_p, list()).append(item_alt)

                                        qtd_alt = 0
                                        for i_p, itens_linha in updates_por_linha.items():
                                            item_principal = min(
                                                itens_linha,
                                                key=lambda x: datetime.strptime(x["Nova Entrega (BI)"], "%d/%m/%Y")
                                            )
                                            df_p_alt.at[i_p, "Data da entrega"] = item_principal["Nova Entrega (BI)"]

                                            if enviar_notif_bi:
                                                for item_alt in itens_linha:
                                                    aviso_com = f"[PARA: TODOS] ⚠️ COMERCIAL ALTEROU DATA DE ENTREGA DO PEDIDO {item_alt['Pedido']}: DE {item_alt['Entrega Anterior']} PARA {item_alt['Nova Entrega (BI)']} (NOVA SUGESTÃO CARREG.: {item_alt['Nova Sugestão Carreg.']}) (SISTEMA BI)"
                                                    nt_atual = str(df_p_alt.at[i_p, "Notificação"]).strip()
                                                    if nt_atual and nt_atual.lower() not in ("nan", "none", "null"):
                                                        if aviso_com not in nt_atual:
                                                            df_p_alt.at[i_p, "Notificação"] = f"{nt_atual} || {aviso_com}"
                                                    else:
                                                        df_p_alt.at[i_p, "Notificação"] = aviso_com
                                            qtd_alt += 1

                                        if qtd_alt > 0:
                                            salvar_dados(df_p_alt[COLUNAS_PLANEJAMENTO], "planejamento")
                                            limpar_cache_operacional()
                                            msg_ok_bi = f"🔔 {qtd_alt} linha(s) atualizada(s) e notificação disparada!" if enviar_notif_bi else f"✅ {qtd_alt} linha(s) atualizada(s) silenciosamente (sem notificação)!"
                                            st.success(msg_ok_bi)
                                            st.rerun()
                            else:
                                col_card_al_ok, _ = st.columns((2.5, 1.5))
                                with col_card_al_ok.container(border=False):
                                    st.markdown(
                                        """
                                        <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                                            <span style="background:#1B5E20; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🛡️ AUDITORIA DE PRAZOS COMERCIAIS</span>
                                            <span style="color:#141A16; font-size:0.84rem; font-weight:700;">Verificação concluída</span>
                                        </div>
                                        """,
                                        unsafe_allow_html=True
                                    )
                                    ka1, ka2, ka3 = st.columns(3, gap="small")
                                    ka1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🚚 Ativos no WMS</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{total_no_wms_al} no Planejamento</div></div>", unsafe_allow_html=True)
                                    ka2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📅 Datas Conferidas</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{total_com_ent_al} pedido(s) no BI</div></div>", unsafe_allow_html=True)
                                    ka3.markdown("<div style='background:#E8F5E9; border:1px solid #66BB6A; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#1B5E20; text-transform:uppercase;'>✅ Situação</div><div style='font-size:0.86rem; font-weight:800; color:#1B5E20; margin-top:2px;'>Nenhuma data alterada</div></div>", unsafe_allow_html=True)

                        with tab_bi_nf:
                            total_nfs_bi = int((df_res_bi["NF_Raw"] != "").sum())
                            total_no_wms_nf = int((df_res_bi["Situação WMS"] == "🚚 Já no Planejamento").sum())

                            if lista_previa_nf:
                                col_card_nf_pend, _ = st.columns((2.5, 1.5))
                                with col_card_nf_pend.container(border=False):
                                    st.markdown(
                                        """
                                        <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                                            <span style="background:#0284C7; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🧾 CONCILIAÇÃO DE NOTAS FISCAIS</span>
                                            <span style="color:#0C4A6E; font-size:0.84rem; font-weight:700;">Notas prontas para vínculo no WMS</span>
                                        </div>
                                        """,
                                        unsafe_allow_html=True
                                    )
                                    kn1, kn2, kn3 = st.columns(3, gap="small")
                                    kn1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📄 NFs no Arquivo BI</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{total_nfs_bi} pedido(s) com NF</div></div>", unsafe_allow_html=True)
                                    kn2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🚚 Ativos no WMS</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{total_no_wms_nf} no Planejamento</div></div>", unsafe_allow_html=True)
                                    kn3.markdown(f"<div style='background:#E0F2FE; border:1px solid #38BDF8; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#0369A1; text-transform:uppercase;'>🔔 Pendentes de Vínculo</div><div style='font-size:0.86rem; font-weight:800; color:#0C4A6E; margin-top:2px;'>{len(lista_previa_nf)} NF(s) nova(s)</div></div>", unsafe_allow_html=True)
                                st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                                with st.container(border=True):
                                    st.dataframe(pd.DataFrame(lista_previa_nf), use_container_width=True, hide_index=True)
                                    if st.button("🧾 Vincular Notas Fiscais no Planejamento e Gestão de Pedidos", type="primary"):
                                        df_p_nf = carregar_dados("planejamento")
                                        if "Nota Fiscal" not in df_p_nf.columns:
                                            df_p_nf["Nota Fiscal"] = ""
                                        df_p_nf["Nota Fiscal"] = df_p_nf["Nota Fiscal"].fillna("").astype(str)

                                        qtd_vinc = 0
                                        for _, r_nf in df_com_nf.iterrows():
                                            ped_alvo = r_nf["Pedido"]
                                            nf_nova = f"NF {r_nf['NF_Raw']}" if not r_nf["NF_Raw"].upper().startswith("NF") else r_nf["NF_Raw"]
                                            for idx_p, r_p in df_p_nf.iterrows():
                                                if pedido_contido_no_planejamento(ped_alvo, r_p.get("Nº Pedido", "")):
                                                    atual_nf = str(df_p_nf.at[idx_p, "Nota Fiscal"]).strip()
                                                    if atual_nf.lower() in ("nan", "none", "-"):
                                                        atual_nf = ""
                                                    partes_nf = [x.strip() for x in atual_nf.split("|") if x.strip()]
                                                    if nf_nova not in partes_nf:
                                                        partes_nf.append(nf_nova)
                                                        df_p_nf.at[idx_p, "Nota Fiscal"] = " | ".join(partes_nf)
                                                        qtd_vinc += 1

                                                        if "Status" not in df_p_nf.columns:
                                                            df_p_nf["Status"] = ""
                                                        df_p_nf["Status"] = df_p_nf["Status"].fillna("").astype(object)
                                                        if limpar_texto(df_p_nf.at[idx_p, "Status"]) != limpar_texto("✅ Carregado / Liberado"):
                                                            df_p_nf.at[idx_p, "Status"] = "✅ Carregado / Liberado"

                                        if qtd_vinc > 0:
                                            salvar_dados(df_p_nf[COLUNAS_PLANEJAMENTO], "planejamento")
                                            limpar_cache_operacional()
                                            st.success(f"✅ {qtd_vinc} Nota(s) Fiscal(is) vinculada(s) e status atualizado para '✅ Carregado / Liberado'!")
                                            st.rerun()
                                        else:
                                            st.warning("Todas essas Notas Fiscais já estavam vinculadas no Planejamento.")
                            else:
                                col_card_nf_ok, _ = st.columns((2.5, 1.5))
                                with col_card_nf_ok.container(border=False):
                                    st.markdown(
                                        """
                                        <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                                            <span style="background:#1B5E20; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🧾 CONCILIAÇÃO DE NOTAS FISCAIS</span>
                                            <span style="color:#141A16; font-size:0.84rem; font-weight:700;">Verificação concluída</span>
                                        </div>
                                        """,
                                        unsafe_allow_html=True
                                    )
                                    kn1, kn2, kn3 = st.columns(3, gap="small")
                                    kn1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📄 NFs no Arquivo BI</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{total_nfs_bi} pedido(s) com NF</div></div>", unsafe_allow_html=True)
                                    kn2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🚚 Ativos no WMS</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{total_no_wms_nf} no Planejamento</div></div>", unsafe_allow_html=True)
                                    kn3.markdown("<div style='background:#E8F5E9; border:1px solid #66BB6A; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#1B5E20; text-transform:uppercase;'>✅ Situação</div><div style='font-size:0.86rem; font-weight:800; color:#1B5E20; margin-top:2px;'>Nenhuma NF pendente</div></div>", unsafe_allow_html=True)

                        with tab_bi_cart:
                            st.markdown(
                                """
                                <style>
                                div[data-testid="stMultiSelect"]:has(input[aria-label*="Filtrar"]) span[data-baseweb="tag"] {
                                    font-size: 0.72rem !important;
                                    padding: 1px 6px !important;
                                    margin: 2px 3px 2px 0 !important;
                                    height: auto !important;
                                    max-width: 100% !important;
                                }
                                div[data-testid="stMultiSelect"]:has(input[aria-label*="Filtrar"]) span[data-baseweb="tag"] span {
                                    white-space: normal !important;
                                    line-height: 1.2 !important;
                                }
                                </style>
                                """,
                                unsafe_allow_html=True
                            )
                            f_bi1, f_bi2, f_bi3 = st.columns((1.75, 1.15, 0.85), gap="small")
                            filtro_sla = f_bi1.multiselect(
                                "Filtrar por Indicador de Prazo:",
                                options=df_res_bi["Status SLA"].unique().tolist(),
                                default=df_res_bi["Status SLA"].unique().tolist()
                            )
                            filtro_wms_bi = f_bi2.multiselect(
                                "Filtrar por Situação WMS:",
                                options=df_res_bi["Situação WMS"].unique().tolist(),
                                default=df_res_bi["Situação WMS"].unique().tolist()
                            )
                            filiais_opcoes_bi = sorted(df_res_bi["Filial"].unique().tolist())
                            filtro_filial_bi = f_bi3.multiselect(
                                "Filtrar por Filial:",
                                options=filiais_opcoes_bi,
                                default=filiais_opcoes_bi
                            )

                            col_uf_bi = "UF" if "UF" in df_res_bi.columns else next((c for c in df_res_bi.columns if "UF" in str(c).upper() or "ESTADO" in str(c).upper()), None)
                            col_cli_bi = "Cliente" if "Cliente" in df_res_bi.columns else next((c for c in df_res_bi.columns if "CLIENTE" in str(c).upper()), None)

                            fa1, fa2, fa3, fa4 = st.columns((0.75, 1.55, 1.15, 1.85), gap="small")
                            if col_uf_bi:
                                ufs_opcoes_bi = sorted([str(x).strip() for x in df_res_bi[col_uf_bi].dropna().unique().tolist() if str(x).strip()])
                                filtro_uf_bi = fa1.multiselect("UF:", options=ufs_opcoes_bi, default=list(), placeholder="Todas as UFs")
                            else:
                                filtro_uf_bi = list()

                            if col_cli_bi:
                                clientes_opcoes_bi = sorted([str(x).strip() for x in df_res_bi[col_cli_bi].dropna().unique().tolist() if str(x).strip()])
                                filtro_cli_bi = fa2.multiselect("Cliente:", options=clientes_opcoes_bi, default=list(), placeholder="Todos os clientes")
                            else:
                                filtro_cli_bi = list()

                            filtro_nf_bi = fa3.selectbox(
                                "🧾 Nota Fiscal:",
                                options=["Todas", "Sem Nota Fiscal (Em branco)", "Com Nota Fiscal"],
                                index=0,
                                key="filtro_nf_bi_sel"
                            )

                            col_escolhida_bi = "(Todas as colunas)"
                            termo_busca_bi = fa4.text_input("🔍 Buscar na carteira:", placeholder="Digite pedido, cidade, NF, SKU...", key="txt_busca_col_bi").strip()

                            cond_bi = (
                                (df_res_bi["Status SLA"].isin(filtro_sla)) &
                                (df_res_bi["Situação WMS"].isin(filtro_wms_bi)) &
                                (df_res_bi["Filial"].isin(filtro_filial_bi))
                            )
                            if col_uf_bi and filtro_uf_bi:
                                cond_bi = cond_bi & (df_res_bi[col_uf_bi].astype(str).str.strip().isin(filtro_uf_bi))
                            if col_cli_bi and filtro_cli_bi:
                                cond_bi = cond_bi & (df_res_bi[col_cli_bi].astype(str).str.strip().isin(filtro_cli_bi))
                            if filtro_nf_bi == "Sem Nota Fiscal (Em branco)":
                                cond_bi = cond_bi & (df_res_bi["NF_Raw"].astype(str).str.strip() == "")
                            elif filtro_nf_bi == "Com Nota Fiscal":
                                cond_bi = cond_bi & (df_res_bi["NF_Raw"].astype(str).str.strip() != "")

                            df_exib_bi = df_res_bi[cond_bi].drop(columns=["Prioridade", "Valor_Num", "NF_Raw"], errors="ignore").copy()

                            if termo_busca_bi:
                                termo_bi_norm = termo_busca_bi.lower()
                                if col_escolhida_bi == "(Todas as colunas)":
                                    mask_busca_bi = df_exib_bi.astype(str).apply(
                                        lambda col: col.str.lower().str.contains(termo_bi_norm, regex=False, na=False)
                                    ).any(axis=1)
                                else:
                                    mask_busca_bi = df_exib_bi[col_escolhida_bi].astype(str).str.lower().str.contains(
                                        termo_bi_norm, regex=False, na=False
                                    )
                                df_exib_bi = df_exib_bi[mask_busca_bi].copy()

                            df_pagina_bi = df_exib_bi.head(300).copy()

                            def _cor_linha_sla_bi(row_bi):
                                st_txt = str(row_bi.get("Status SLA", ""))
                                if "Atrasado" in st_txt:
                                    bg = "#FEE2E2"
                                elif "Hoje" in st_txt:
                                    bg = "#FFEDD5"
                                elif "Atenção" in st_txt:
                                    bg = "#FEF9C3"
                                elif "Viável" in st_txt or "Prazo" in st_txt:
                                    bg = "#DCFCE7"
                                else:
                                    bg = "#F8FAFC"
                                return [f"background-color: {bg}; color: #111827;" for _ in row_bi]

                            st.caption("☑️ **Marque a caixinha `Programar` na primeira coluna** nos pedidos que deseja enviar ao Planejamento Logística:")
                            cols_readonly_bi = [c for c in df_exib_bi.columns if c != "Programar"]
                            df_editado_bi = st.data_editor(
                                df_pagina_bi.style.apply(_cor_linha_sla_bi, axis=1),
                                key="editor_flags_analise_bi",
                                use_container_width=True,
                                hide_index=True,
                                disabled=cols_readonly_bi,
                                column_config={
                                    "Programar": st.column_config.CheckboxColumn("☑️ Programar", help="Marque para enviar este pedido ao Planejamento Logística", default=False, width=115),
                                    "Status SLA": st.column_config.TextColumn("🚦 Status SLA", width=215),
                                    "Filial": st.column_config.TextColumn("🏭 Filial", width=95),
                                    "Pedido": st.column_config.TextColumn("📦 Pedido", width=110),
                                    "SKUs": st.column_config.NumberColumn("🏷️ SKUs", width=90),
                                    "Nota Fiscal": st.column_config.TextColumn("🧾 NF", width=110),
                                    "Cliente": st.column_config.TextColumn("🏢 Cliente", width=220),
                                    "Cidade": st.column_config.TextColumn("📍 Cidade", width=165),
                                    "UF": st.column_config.TextColumn("🗺️ UF", width=80),
                                    "Valor (R$)": st.column_config.TextColumn("💰 Valor Total", width=135),
                                    "Volumes": st.column_config.NumberColumn("🧊 Volumes", width=110),
                                    "Criação": st.column_config.TextColumn("📅 Criação", width=115),
                                    "Tempo Parado": st.column_config.TextColumn("⏳ Tempo Parado", width=195),
                                    "Entrega": st.column_config.TextColumn("🏁 Entrega", width=115),
                                    "LT Total (Rota)": st.column_config.TextColumn("⏱️ Lead Time", width=185),
                                    "Dias Úteis p/ Carregar": st.column_config.NumberColumn("📆 Dias Úteis", width=115),
                                    "Sugestão Carregamento": st.column_config.TextColumn("🎯 Sugestão Carreg.", width=145),
                                    "Veículo Sugerido": st.column_config.TextColumn("🚛 Veículo", width=110),
                                    "Frete Tabela": st.column_config.TextColumn("💵 Frete Tabela", width=130),
                                    "Situação WMS": st.column_config.TextColumn("📋 Situação WMS", width=180),
                                }
                            )

                            df_flagados_novos = df_editado_bi[
                                (df_editado_bi["Programar"] == True) &
                                (df_editado_bi["Situação WMS"] == "🆕 Novo (Fora do WMS)")
                            ]
                            df_flagados_ja_wms = df_editado_bi[
                                (df_editado_bi["Programar"] == True) &
                                (df_editado_bi["Situação WMS"] != "🆕 Novo (Fora do WMS)")
                            ]

                            if not df_flagados_ja_wms.empty:
                                st.warning(f"⚠️ {len(df_flagados_ja_wms)} pedido(s) flagado(s) já estão no Planejamento Logística e serão ignorados para evitar duplicidade.")

                            c_act1, c_act2 = st.columns((2, 1.5), vertical_alignment="center")
                            with c_act1:
                                qtd_flag_ok = len(df_flagados_novos)
                                if st.button(f"🚚 Imputar {qtd_flag_ok} Pedido(s) Flagado(s) no Planejamento Logística", type="primary", disabled=(qtd_flag_ok == 0), use_container_width=True):
                                    limpar_cache_operacional()
                                    df_p_atual = carregar_dados("planejamento")
                                    if df_p_atual is None:
                                        st.error("⚠️ Falha temporária ao ler a aba 'planejamento' no Google Sheets. Tente clicar novamente em 3 segundos.")
                                        st.stop()

                                    for c_p in COLUNAS_PLANEJAMENTO:
                                        if c_p not in df_p_atual.columns:
                                            df_p_atual[c_p] = ""

                                    df_p_atual = df_p_atual.dropna(how="all").fillna("")
                                    peds_existentes_agora = df_p_atual["Nº Pedido"].astype(str).tolist()
                                    novos_plan = list()

                                    for p_esc in df_flagados_novos["Pedido"].tolist():
                                        if any(pedido_contido_no_planejamento(p_esc, p_ex) for p_ex in peds_existentes_agora):
                                            continue
                                        linhas_match = df_res_bi[df_res_bi["Pedido"] == p_esc].to_dict(orient="records")
                                        if not linhas_match:
                                            continue
                                        r_esc = linhas_match.pop(0)
                                        nova_l = {c_p: "" for c_p in COLUNAS_PLANEJAMENTO}
                                        nova_l["Data"] = r_esc["Sugestão Carregamento"] if r_esc["Sugestão Carregamento"] != "-" else ""
                                        nova_l["Local de Carregamento"] = r_esc["Filial"] if r_esc.get("Filial", "-") != "-" else ""
                                        nova_l["Nº Pedido"] = r_esc["Pedido"]
                                        nova_l["Valor Pedido"] = r_esc["Valor (R$)"]
                                        nova_l["Cliente"] = r_esc["Cliente"]
                                        nova_l["UF"] = r_esc["UF"]
                                        nova_l["Cidade"] = r_esc["Cidade"]
                                        nova_l["Data da entrega"] = formatar_data_br_str(r_esc["Entrega"]) if r_esc["Entrega"] != "-" else ""
                                        nova_l["Observação"] = f"SLA BI | {r_esc['SKUs']} SKUs | {r_esc['Volumes']} vol | LT: {r_esc['LT Total (Rota)']} | {r_esc['Tempo Parado']}"
                                        nova_l["Status"] = "⏳ Aguardando Veículo"
                                        nova_l["Nota Fiscal"] = f"NF {r_esc['NF_Raw']}" if r_esc.get("NF_Raw") else ""
                                        nova_l["Tipo de Veículo"] = r_esc.get("Veículo Sugerido", "")
                                        nova_l["Valor de Frete"] = r_esc.get("Frete Tabela", "") if r_esc.get("Frete Tabela", "-") != "-" else ""
                                        novos_plan.append(nova_l)

                                    if novos_plan:
                                        df_p_final = pd.concat([df_p_atual[COLUNAS_PLANEJAMENTO], pd.DataFrame(novos_plan)], ignore_index=True)
                                        salvar_dados(df_p_final[COLUNAS_PLANEJAMENTO], "planejamento")
                                        limpar_cache_operacional()
                                        st.session_state.pop("editor_flags_analise_bi", None)
                                        st.success(f"🎉 {len(novos_plan)} pedido(s) consolidado(s) adicionado(s) ao Planejamento sem duplicidade!")
                                        st.rerun()

                            with c_act2:
                                buf_bi = io.BytesIO()
                                with pd.ExcelWriter(buf_bi, engine="openpyxl") as writer:
                                    df_exib_bi.drop(columns=["Programar"], errors="ignore").to_excel(writer, index=False, sheet_name="Analise_Lead_Time")
                                st.download_button(
                                    "📥 Baixar Análise Consolidada (.xlsx)",
                                    data=buf_bi.getvalue(),
                                    file_name=f"Analise_Pedidos_LeadTime_{datetime.now(FUSO_BR).strftime('%d%m%Y')}.xlsx",
                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                    use_container_width=True
                                )
    
            except Exception as e_bi:
                st.error(f"Erro ao ler a planilha do BI: {e_bi}")
                
    with sub_tz:
        st.markdown(
            """
            <div style="background:#FAF8F5; border:1px solid rgba(217,119,6,0.35); border-left:5px solid #D97706; border-radius:10px; padding:10px 14px; margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:0.92rem; font-weight:800; color:#78350F;">🚚 2. Portal Trizy (.xls / .xlsx)</span>
                    <span style="background:#FEF3C7; color:#92400E; font-size:0.64rem; font-weight:800; padding:2px 8px; border-radius:6px; text-transform:uppercase;">ID × Observação</span>
                </div>
                <div style="font-size:0.76rem; color:#5A635C; margin-top:3px;">Suba a planilha exportada do Trizy para cruzar o ID/Demanda com a Observação do planejamento e atualizar datas de entrega.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        with st.container(border=True):
            arq_trizy = st.file_uploader("📂 Planilha do Portal Trizy (.csv, .xls ou .xlsx):", type=("csv", "xls", "xlsx"), key="up_trizy_analise")
            if arq_trizy is not None:
                try:
                    if arq_trizy.name.lower().endswith(".csv"):
                        primeira_linha_tz = arq_trizy.readline().decode("utf-8-sig", errors="ignore")
                        arq_trizy.seek(0)
                        sep_tz = ";" if primeira_linha_tz.count(";") > primeira_linha_tz.count(",") else ","
                        try:
                            df_tz_raw = pd.read_csv(arq_trizy, sep=sep_tz, dtype=str, encoding="utf-8-sig", on_bad_lines="skip").dropna(how="all").fillna("")
                        except Exception:
                            arq_trizy.seek(0)
                            df_tz_raw = pd.read_csv(arq_trizy, sep=sep_tz, dtype=str, encoding="latin-1", on_bad_lines="skip").dropna(how="all").fillna("")
                    else:
                        xl_trizy = pd.ExcelFile(arq_trizy)
                        abas_trizy = xl_trizy.sheet_names
                        idx_aba_tz = next(
                            (i for i, nm in enumerate(abas_trizy) if "DEMANDA" in limpar_texto(nm) or "AGEND" in limpar_texto(nm)),
                            0
                        )
                        aba_trizy_sel = st.selectbox(
                            "📑 Selecione a aba da planilha Trizy:",
                            options=abas_trizy,
                            index=idx_aba_tz,
                            key="sel_aba_trizy"
                        )
                        df_tz_raw = xl_trizy.parse(aba_trizy_sel, dtype=str).dropna(how="all").fillna("")

                    if df_tz_raw.empty:
                        st.warning("A planilha do Trizy está vazia.")
                    else:
                        cols_tz = list(df_tz_raw.columns)
                        col_obs_sug = achar_col_bi(cols_tz, ("OBS. CRIACAO", "OBS CRIACAO", "OBSERVACAO", "OBS"))
                        idx_obs_tz = cols_tz.index(col_obs_sug) if col_obs_sug in cols_tz else max(0, len(cols_tz) - 1)

                        col_dt_sug = achar_col_bi(cols_tz, ("DATA DE AGENDAMENTO", "DATA DO AGENDAMENTO", "DATA AGENDAMENTO", "AGENDAMENTO"))
                        idx_dt_tz = cols_tz.index(col_dt_sug) if col_dt_sug in cols_tz else min(1, len(cols_tz) - 1)

                        col_dem_sug = next((c for c in cols_tz if limpar_texto(c) == "ID"), achar_col_bi(cols_tz, ("ID DEMANDA", "DEMANDA", "ID")))
                        idx_dem_tz = cols_tz.index(col_dem_sug) if col_dem_sug in cols_tz else 0

                        col_ag_sug = achar_col_bi(cols_tz, ("ID DE AGENDAMENTO", "ID AGENDAMENTO"))
                        idx_ag_tz = (cols_tz.index(col_ag_sug) + 1) if col_ag_sug in cols_tz else 0

                        tz_c1, tz_c2, tz_c3, tz_c4 = st.columns((1.4, 1.1, 1.0, 1.1))
                        col_obs_tz = tz_c1.selectbox("📝 Coluna Pedido Grano (Obs. Criação):", options=cols_tz, index=idx_obs_tz, key="map_col_obs_tz")
                        col_dt_tz = tz_c2.selectbox("📅 Data de Agendamento:", options=cols_tz, index=idx_dt_tz, key="map_col_dt_tz")
                        col_dem_tz = tz_c3.selectbox("🔢 Coluna ID Demanda:", options=cols_tz, index=idx_dem_tz, key="map_col_dem_tz")
                        col_ag_tz = tz_c4.selectbox("🗓️ ID Agendamento (Opc.):", options=["(Ignorar)"] + cols_tz, index=idx_ag_tz, key="map_col_ag_tz")

                        mapa_trizy_ped = {}
                        for _, r_tz in df_tz_raw.iterrows():
                            obs_tz_val = limpar_texto(r_tz.get(col_obs_tz, ""))
                            if not obs_tz_val:
                                continue

                            nums_grano = re.findall(r"PEDIDOS?\s+GRANO\s*[:\-]?\s*(\d+)", obs_tz_val)
                            if not nums_grano:
                                m_ped_ini = re.match(r"^PEDIDOS?\s*[:\-]?\s*(\d+)", obs_tz_val)
                                if m_ped_ini:
                                    nums_grano = [m_ped_ini.group(1)]
                            if not nums_grano:
                                continue

                            dt_raw_tz = str(r_tz.get(col_dt_tz, "")).strip()
                            dt_fmt_tz = ""
                            if dt_raw_tz and dt_raw_tz.lower() not in ("nan", "none", "null", "nat", "-"):
                                dt_parsed_tz = _parse_data_bi_segura(dt_raw_tz)
                                dt_fmt_tz = dt_parsed_tz.strftime("%d/%m/%Y") if pd.notna(dt_parsed_tz) else formatar_data_br_str(dt_raw_tz)
                                if "/" not in dt_fmt_tz:
                                    dt_fmt_tz = ""

                            id_dem_val = limpar_texto(r_tz.get(col_dem_tz, ""))
                            id_ag_val = limpar_texto(r_tz.get(col_ag_tz, "")) if col_ag_tz != "(Ignorar)" else ""

                            for num_p in nums_grano:
                                atual_m = mapa_trizy_ped.get(num_p, {"data": "", "id_dem": "", "id_ag": ""})
                                if dt_fmt_tz:
                                    atual_m["data"] = dt_fmt_tz
                                if id_dem_val:
                                    atual_m["id_dem"] = id_dem_val
                                if id_ag_val:
                                    atual_m["id_ag"] = id_ag_val
                                mapa_trizy_ped[num_p] = atual_m
                        if not mapa_trizy_ped:
                            col_card_tz_vazio, _ = st.columns((2.5, 1.5))
                            with col_card_tz_vazio.container(border=False):
                                st.markdown(
                                    """
                                    <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; margin-top:6px;">
                                        <span style="background:#D97706; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🚚 PORTAL TRIZY • LEITURA</span>
                                        <span style="color:#78350F; font-size:0.84rem; font-weight:700;">Nenhum 'PEDIDO GRANO' identificado</span>
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )
                                ktz1, ktz2, ktz3 = st.columns(3, gap="small")
                                ktz1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📄 Linhas Lidas</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{len(df_tz_raw)} registro(s)</div></div>", unsafe_allow_html=True)
                                ktz2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📝 Coluna Mapeada</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{col_obs_tz}</div></div>", unsafe_allow_html=True)
                                ktz3.markdown("<div style='background:#FFFBEB; border:1px solid #F59E0B; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#92400E; text-transform:uppercase;'>⚠️ Situação</div><div style='font-size:0.86rem; font-weight:800; color:#78350F; margin-top:2px;'>Verifique a coluna acima</div></div>", unsafe_allow_html=True)
                        else:
                            df_plan_tz = carregar_dados("planejamento")
                            if df_plan_tz is None or df_plan_tz.empty:
                                st.warning("Nenhum pedido cadastrado no Planejamento Logística para cruzar.")
                            else:
                                for col_req_tz in COLUNAS_PLANEJAMENTO:
                                    if col_req_tz not in df_plan_tz.columns:
                                        df_plan_tz[col_req_tz] = ""

                                matches_tz = list()
                                for idx_ptz, row_ptz in df_plan_tz.iterrows():
                                    ped_plan_tz = limpar_texto(row_ptz.get("Nº Pedido", ""))
                                    if not ped_plan_tz:
                                        continue
                                    nums_plan = re.findall(r"\d+", ped_plan_tz)
                                    ped_encontrado = next((n for n in nums_plan if n in mapa_trizy_ped), None)
                                    if ped_encontrado:
                                        dados_tz = mapa_trizy_ped[ped_encontrado]
                                        nova_dt_tz = dados_tz.get("data", "")
                                        id_dem_tz = dados_tz.get("id_dem", "")
                                        id_ag_tz = dados_tz.get("id_ag", "")
                                        ent_atual_tz = formatar_data_br_str(row_ptz.get("Data da entrega", ""))
                                        obs_atual_tz = str(row_ptz.get("Observação", "")).strip()

                                        precisa_dt = bool(nova_dt_tz and ent_atual_tz != nova_dt_tz)
                                        precisa_dem = bool(id_dem_tz and id_dem_tz not in obs_atual_tz)
                                        precisa_ag = bool(id_ag_tz and id_ag_tz not in obs_atual_tz)
                                        precisa_atualizar = precisa_dt or precisa_dem or precisa_ag

                                        matches_tz.append({
                                            "_idx": idx_ptz,
                                            "Ordem": str(row_ptz.get("Ordem de Carregamento", "")).strip(),
                                            "Pedido": ped_plan_tz,
                                            "Cliente": str(row_ptz.get("Cliente", "")).strip(),
                                            "ID Demanda": id_dem_tz or "—",
                                            "ID Agendamento": id_ag_tz or "—",
                                            "Entrega Atual": ent_atual_tz if ent_atual_tz else "—",
                                            "Nova Data Trizy": nova_dt_tz if nova_dt_tz else "⏳ Aguardando Agend.",
                                            "Situação": "🔄 Atualizar no WMS" if precisa_atualizar else "✅ Já Atualizado",
                                            "_alterar": precisa_atualizar,
                                            "_nova_dt": nova_dt_tz,
                                            "_id_dem": id_dem_tz,
                                            "_id_ag": id_ag_tz
                                        })
                                if not matches_tz:
                                    col_card_tz_nomatch, _ = st.columns((2.5, 1.5))
                                    with col_card_tz_nomatch.container(border=False):
                                        st.markdown(
                                            """
                                            <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; margin-top:6px;">
                                                <span style="background:#D97706; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🚚 PORTAL TRIZY • CRUZAMENTO</span>
                                                <span style="color:#78350F; font-size:0.84rem; font-weight:700;">Nenhum pedido ativo correspondente no WMS</span>
                                            </div>
                                            """,
                                            unsafe_allow_html=True
                                        )
                                        ktz1, ktz2, ktz3 = st.columns(3, gap="small")
                                        ktz1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📦 Pedidos no Trizy</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{len(mapa_trizy_ped)} pedido(s) lido(s)</div></div>", unsafe_allow_html=True)
                                        ktz2.markdown("<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🚚 Vínculo WMS</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>0 no Planejamento</div></div>", unsafe_allow_html=True)
                                        ktz3.markdown("<div style='background:#FFFBEB; border:1px solid #F59E0B; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#92400E; text-transform:uppercase;'>ℹ️ Situação</div><div style='font-size:0.86rem; font-weight:800; color:#78350F; margin-top:2px;'>Fora da agenda ativa</div></div>", unsafe_allow_html=True)
                                else:
                                    df_prev_tz = pd.DataFrame(matches_tz)
                                    qtd_upd_tz = int(df_prev_tz["_alterar"].sum())

                                    col_card_tz_ok, _ = st.columns((2.5, 1.5))
                                    with col_card_tz_ok.container(border=False):
                                        st.markdown(
                                            """
                                            <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; margin-top:6px;">
                                                <span style="background:#1B5E20; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🚚 PORTAL TRIZY • CONCILIAÇÃO</span>
                                                <span style="color:#141A16; font-size:0.84rem; font-weight:700;">Cruzamento concluído</span>
                                            </div>
                                            """,
                                            unsafe_allow_html=True
                                        )
                                        ktz1, ktz2, ktz3 = st.columns(3, gap="small")
                                        ktz1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📦 Pedidos no Trizy</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{len(mapa_trizy_ped)} lido(s)</div></div>", unsafe_allow_html=True)
                                        ktz2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🚚 Localizados WMS</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{len(df_prev_tz)} pedido(s)</div></div>", unsafe_allow_html=True)
                                        ktz3.markdown(f"<div style='background:#E8F5E9; border:1px solid #66BB6A; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#1B5E20; text-transform:uppercase;'>🔄 Para Atualizar</div><div style='font-size:0.86rem; font-weight:800; color:#1B5E20; margin-top:2px;'>{qtd_upd_tz} registro(s) novo(s)</div></div>", unsafe_allow_html=True)
                                    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

                                    st.dataframe(
                                        df_prev_tz[["Ordem", "Pedido", "Cliente", "ID Demanda", "ID Agendamento", "Entrega Atual", "Nova Data Trizy", "Situação"]],
                                        use_container_width=True,
                                        hide_index=True
                                    )
                                    if qtd_upd_tz > 0:
                                        if st.button(f"💾 Confirmar e Atualizar {qtd_upd_tz} Pedido(s) no Planejamento", type="primary", key="btn_confirmar_trizy"):
                                            with st.spinner("Gravando demandas e agendamentos do Trizy no Planejamento..."):
                                                limpar_cache_operacional()
                                                df_plan_gravar = carregar_dados("planejamento")
                                                if df_plan_gravar is None or df_plan_gravar.empty:
                                                    st.error("⚠️ Falha temporária ao ler a aba 'planejamento'. Tente novamente em 3 segundos.")
                                                    st.stop()
                                                for c_pl_tz in COLUNAS_PLANEJAMENTO:
                                                    if c_pl_tz not in df_plan_gravar.columns:
                                                        df_plan_gravar[c_pl_tz] = ""
                                                df_plan_gravar["Data da entrega"] = df_plan_gravar["Data da entrega"].astype(object)
                                                df_plan_gravar["Observação"] = df_plan_gravar["Observação"].fillna("").astype(object)
                                                for item_tz in matches_tz:
                                                    if item_tz["_alterar"] and item_tz["_idx"] in df_plan_gravar.index:
                                                        i_tz = item_tz["_idx"]
                                                        if item_tz["_nova_dt"]:
                                                            df_plan_gravar.at[i_tz, "Data da entrega"] = item_tz["_nova_dt"]
                                                        obs_ant = str(df_plan_gravar.at[i_tz, "Observação"]).strip()
                                                        if obs_ant.lower() in ("nan", "none", "null"):
                                                            obs_ant = ""
                                                        tags_novas = list()
                                                        if item_tz["_id_dem"] and item_tz["_id_dem"] not in obs_ant:
                                                            tags_novas.append(f"DEMANDA TRIZY: {item_tz['_id_dem']}")
                                                        if item_tz["_id_ag"] and item_tz["_id_ag"] not in obs_ant:
                                                            tags_novas.append(f"AGEND. TRIZY: {item_tz['_id_ag']}")
                                                        if tags_novas:
                                                            sufixo = " | ".join(tags_novas)
                                                            df_plan_gravar.at[i_tz, "Observação"] = f"{obs_ant} | {sufixo}".strip(" |")
                                                salvar_dados(df_plan_gravar[COLUNAS_PLANEJAMENTO], "planejamento")
                                                limpar_cache_operacional()
                                            st.success(f"🎉 {qtd_upd_tz} pedido(s) atualizado(s) com sucesso!")
                                            st.rerun()

                except Exception as e_tz:
                    st.error(f"Erro ao processar a planilha do Trizy: {e_tz}")
                    
    with sub_at:
        st.markdown(
            """
            <div style="background:#FAF8F5; border:1px solid rgba(2,132,199,0.35); border-left:5px solid #0284C7; border-radius:10px; padding:10px 14px; margin-bottom:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:0.92rem; font-weight:800; color:#0C4A6E;">🛒 3. Portal Atacadão (.csv / .xls / .xlsx)</span>
                    <span style="background:#E0F2FE; color:#0369A1; font-size:0.64rem; font-weight:800; padding:2px 8px; border-radius:6px; text-transform:uppercase;">Senha × Observação</span>
                </div>
                <div style="font-size:0.76rem; color:#5A635C; margin-top:3px;">Suba a planilha exportada do Portal Atacadão para cruzar a Senha com a Observação do planejamento e atualizar datas.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        with st.container(border=True):
            arq_atacadao = st.file_uploader("📂 Planilha do Portal Atacadão (.csv, .xls ou .xlsx):", type=("csv", "xls", "xlsx"), key="up_atacadao_analise")
            if arq_atacadao is not None:
                try:
                    if arq_atacadao.name.lower().endswith(".csv"):
                        primeira_linha_at = arq_atacadao.readline().decode("utf-8-sig", errors="ignore")
                        arq_atacadao.seek(0)
                        sep_at = ";" if primeira_linha_at.count(";") >= primeira_linha_at.count(",") else ","
                        try:
                            df_at_raw = pd.read_csv(arq_atacadao, sep=sep_at, dtype=str, encoding="utf-8-sig", on_bad_lines="skip").dropna(how="all").fillna("")
                        except Exception:
                            arq_atacadao.seek(0)
                            df_at_raw = pd.read_csv(arq_atacadao, sep=sep_at, dtype=str, encoding="latin-1", on_bad_lines="skip").dropna(how="all").fillna("")
                    else:
                        df_at_raw = pd.read_excel(arq_atacadao, dtype=str).dropna(how="all").fillna("")
    
                    if df_at_raw.empty:
                        st.warning("A planilha do Portal Atacadão está vazia.")
                    else:
                        cols_at = list(df_at_raw.columns)
                        col_senha_sug = achar_col_bi(cols_at, ("SENHA", "SENHA AGENDAMENTO", "CODIGO", "PROTOCOLO"))
                        idx_senha_at = cols_at.index(col_senha_sug) if col_senha_sug in cols_at else 0
    
                        cols_at_rest = [c for c in cols_at if c != cols_at[idx_senha_at]] or cols_at
                        col_dt_at_sug = achar_col_bi(cols_at_rest, ("DATA AGENDAMENTO", "DATA DO AGENDAMENTO", "DATA DESEJADA", "AGENDAMENTO", "DATA"))
                        idx_dt_at = cols_at.index(col_dt_at_sug) if col_dt_at_sug in cols_at else min(1, len(cols_at) - 1)
    
                        at_c1, at_c2 = st.columns(2)
                        col_senha_at = at_c1.selectbox("🔑 Coluna da Senha (para buscar na Observação):", options=cols_at, index=idx_senha_at, key="map_col_senha_at")
                        col_dt_at = at_c2.selectbox("📅 Coluna da Data do Agendamento:", options=cols_at, index=idx_dt_at, key="map_col_dt_at")
    
                        mapa_atacadao = {}
                        for _, r_at in df_at_raw.iterrows():
                            senha_val = limpar_texto(r_at.get(col_senha_at, ""))
                            if not senha_val or senha_val in ("NAN", "NONE", "NULL", "-", "***"):
                                continue
    
                            dt_raw_at = str(r_at.get(col_dt_at, "")).strip()
                            if not dt_raw_at or dt_raw_at.lower() in ("nan", "none", "null", "nat", "-"):
                                continue
    
                            dt_parsed_at = pd.to_datetime(dt_raw_at, dayfirst=True, errors="coerce")
                            dt_fmt_at = dt_parsed_at.strftime("%d/%m/%Y") if pd.notna(dt_parsed_at) else formatar_data_br_str(dt_raw_at)
    
                            if senha_val and dt_fmt_at and "/" in dt_fmt_at:
                                mapa_atacadao[senha_val] = dt_fmt_at
    
                        if not mapa_atacadao:
                            col_card_at_vazio, _ = st.columns((2.5, 1.5))
                            with col_card_at_vazio.container(border=False):
                                st.markdown(
                                    """
                                    <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; margin-top:6px;">
                                        <span style="background:#D97706; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🛒 PORTAL ATACADÃO • LEITURA</span>
                                        <span style="color:#78350F; font-size:0.84rem; font-weight:700;">Nenhuma Senha / Data válida identificada</span>
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )
                                kat1, kat2, kat3 = st.columns(3, gap="small")
                                kat1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📄 Linhas Lidas</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{len(df_at_raw)} registro(s)</div></div>", unsafe_allow_html=True)
                                kat2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🔑 Coluna Senha</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{col_senha_at}</div></div>", unsafe_allow_html=True)
                                kat3.markdown("<div style='background:#FFFBEB; border:1px solid #F59E0B; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#92400E; text-transform:uppercase;'>⚠️ Situação</div><div style='font-size:0.86rem; font-weight:800; color:#78350F; margin-top:2px;'>Verifique as colunas acima</div></div>", unsafe_allow_html=True)
                        else:
                            df_plan_at = carregar_dados("planejamento")
                            if df_plan_at is None or df_plan_at.empty:
                                st.warning("Nenhum pedido cadastrado no Planejamento Logística para cruzar.")
                            else:
                                for col_req_at in COLUNAS_PLANEJAMENTO:
                                    if col_req_at not in df_plan_at.columns:
                                        df_plan_at[col_req_at] = ""

                                matches_at = list()
                                for idx_pat, row_pat in df_plan_at.iterrows():
                                    obs_limpa_at = limpar_texto(row_pat.get("Observação", ""))
                                    if not obs_limpa_at:
                                        continue
                                    tokens_obs_at = re.findall(r"[A-Z0-9]+", obs_limpa_at)
                                    senha_encontrada = next((tk for tk in tokens_obs_at if tk in mapa_atacadao), None)
                                    if not senha_encontrada:
                                        senha_encontrada = next((s_k for s_k in mapa_atacadao if len(s_k) >= 4 and s_k in obs_limpa_at), None)

                                    if senha_encontrada:
                                        nova_dt_at = mapa_atacadao[senha_encontrada]
                                        ent_atual_at = formatar_data_br_str(row_pat.get("Data da entrega", ""))
                                        precisa_atualizar_at = (ent_atual_at != nova_dt_at)
                                        matches_at.append({
                                            "_idx": idx_pat,
                                            "Ordem": str(row_pat.get("Ordem de Carregamento", "")).strip(),
                                            "Pedido": str(row_pat.get("Nº Pedido", "")).strip(),
                                            "Cliente": str(row_pat.get("Cliente", "")).strip(),
                                            "Senha Atacadão": senha_encontrada,
                                            "Data Anterior": ent_atual_at if ent_atual_at else "—",
                                            "Data Atual": nova_dt_at,
                                            "Situação": "🔄 Atualizar Data" if precisa_atualizar_at else "✅ Já Atualizada",
                                            "_alterar": precisa_atualizar_at
                                        })
                                if not matches_at:
                                    col_card_at_nomatch, _ = st.columns((2.5, 1.5))
                                    with col_card_at_nomatch.container(border=False):
                                        st.markdown(
                                            """
                                            <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; margin-top:6px;">
                                                <span style="background:#D97706; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🛒 PORTAL ATACADÃO • CRUZAMENTO</span>
                                                <span style="color:#78350F; font-size:0.84rem; font-weight:700;">Nenhuma Senha localizada na Observação do WMS</span>
                                            </div>
                                            """,
                                            unsafe_allow_html=True
                                        )
                                        kat1, kat2, kat3 = st.columns(3, gap="small")
                                        kat1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🔑 Senhas no Arquivo</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{len(mapa_atacadao)} registro(s)</div></div>", unsafe_allow_html=True)
                                        kat2.markdown("<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🚚 Vínculo WMS</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>0 na Observação</div></div>", unsafe_allow_html=True)
                                        kat3.markdown("<div style='background:#FFFBEB; border:1px solid #F59E0B; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#92400E; text-transform:uppercase;'>ℹ️ Situação</div><div style='font-size:0.86rem; font-weight:800; color:#78350F; margin-top:2px;'>Sem correspondência ativa</div></div>", unsafe_allow_html=True)
                                else:
                                    df_prev_at = pd.DataFrame(matches_at)
                                    qtd_upd_at = int(df_prev_at["_alterar"].sum())

                                    col_card_at_ok, _ = st.columns((2.5, 1.5))
                                    with col_card_at_ok.container(border=False):
                                        st.markdown(
                                            """
                                            <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px; margin-top:6px;">
                                                <span style="background:#0284C7; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">🛒 PORTAL ATACADÃO • CONCILIAÇÃO</span>
                                                <span style="color:#0C4A6E; font-size:0.84rem; font-weight:700;">Cruzamento concluído</span>
                                            </div>
                                            """,
                                            unsafe_allow_html=True
                                        )
                                        kat1, kat2, kat3 = st.columns(3, gap="small")
                                        kat1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🔑 Senhas Lidas</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{len(mapa_atacadao)} registro(s)</div></div>", unsafe_allow_html=True)
                                        kat2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🚚 Localizados WMS</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{len(df_prev_at)} pedido(s)</div></div>", unsafe_allow_html=True)
                                        kat3.markdown(f"<div style='background:#E0F2FE; border:1px solid #38BDF8; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#0369A1; text-transform:uppercase;'>🔄 Para Atualizar</div><div style='font-size:0.86rem; font-weight:800; color:#0C4A6E; margin-top:2px;'>{qtd_upd_at} data(s) diferente(s)</div></div>", unsafe_allow_html=True)
                                    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                                    st.dataframe(
                                        df_prev_at[["Ordem", "Pedido", "Cliente", "Senha Atacadão", "Data Anterior", "Data Atual", "Situação"]],
                                        use_container_width=True,
                                        hide_index=True
                                    )
                                    if qtd_upd_at > 0:
                                        if st.button(f"💾 Confirmar e Atualizar {qtd_upd_at} Data(s) de Entrega no Planejamento", type="primary", key="btn_confirmar_atacadao"):
                                            with st.spinner("Gravando datas de agendamento do Portal Atacadão no Planejamento..."):
                                                limpar_cache_operacional()
                                                df_plan_gravar_at = carregar_dados("planejamento")
                                                if df_plan_gravar_at is None or df_plan_gravar_at.empty:
                                                    st.error("⚠️ Falha temporária ao ler a aba 'planejamento'. Tente novamente em 3 segundos.")
                                                    st.stop()
                                                for c_pl_at in COLUNAS_PLANEJAMENTO:
                                                    if c_pl_at not in df_plan_gravar_at.columns:
                                                        df_plan_gravar_at[c_pl_at] = ""
                                                df_plan_gravar_at["Data da entrega"] = df_plan_gravar_at["Data da entrega"].astype(object)
                                                for item_at in matches_at:
                                                    if item_at["_alterar"] and item_at["_idx"] in df_plan_gravar_at.index:
                                                        df_plan_gravar_at.at[item_at["_idx"], "Data da entrega"] = item_at["Data Atual"]
                                                salvar_dados(df_plan_gravar_at[COLUNAS_PLANEJAMENTO], "planejamento")
                                                limpar_cache_operacional()
                                            st.success(f"🎉 {qtd_upd_at} pedido(s) atualizado(s) com a Data do Agendamento do Portal Atacadão!")
                                            st.rerun()

                except Exception as e_at:
                    st.error(f"Erro ao processar a planilha do Portal Atacadão: {e_at}")

    def _mostrar_analista_vazio(subtitulo):
        components.html(
            """
            <style>
            body { margin: 0; padding: 0; background: transparent; overflow: hidden; }
            @keyframes digitarEsq {
                0%, 100% { transform: translateY(0px) rotate(0deg); }
                50% { transform: translateY(-3px) rotate(-8deg); }
            }
            @keyframes digitarDir {
                0%, 100% { transform: translateY(-3px) rotate(8deg); }
                50% { transform: translateY(0px) rotate(0deg); }
            }
            @keyframes cabecaAnalisa {
                0%, 100% { transform: rotate(-1.5deg) translateY(0px); }
                50% { transform: rotate(2.5deg) translateY(-1.8px); }
            }
            @keyframes piscaNerd {
                0%, 44%, 48%, 100% { transform: scaleY(1); }
                46% { transform: scaleY(0.1); }
            }
            @keyframes barraSobe1 { 0%, 100% { transform: scaleY(0.45); } 50% { transform: scaleY(1); } }
            @keyframes barraSobe2 { 0%, 100% { transform: scaleY(0.95); } 50% { transform: scaleY(0.4); } }
            @keyframes barraSobe3 { 0%, 100% { transform: scaleY(0.6); } 50% { transform: scaleY(1.1); } }
            @keyframes vaporCafe {
                0% { transform: translateY(0px); opacity: 0; }
                50% { opacity: 0.85; }
                100% { transform: translateY(-12px); opacity: 0; }
            }
            @keyframes dadoFlutua1 {
                0%, 100% { transform: translateY(0px) scale(0.96); opacity: 0.85; }
                50% { transform: translateY(-6px) scale(1.05); opacity: 1; }
            }
            @keyframes dadoFlutua2 {
                0%, 100% { transform: translateY(-5px) scale(1.05); opacity: 1; }
                50% { transform: translateY(1px) scale(0.96); opacity: 0.85; }
            }
            .analista-wrap {
                width: 100%;
                max-width: 480px;
                margin: 18px auto 0 auto;
                text-align: center;
                font-family: sans-serif;
            }
            .cabeca-nerd { transform-box: fill-box; transform-origin: bottom center; animation: cabecaAnalisa 2.4s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
            .olho-nerd { transform-box: fill-box; transform-origin: center; animation: piscaNerd 3.4s ease-in-out infinite; }
            .braco-esq { transform-box: fill-box; transform-origin: top left; animation: digitarEsq 0.38s ease-in-out infinite; }
            .braco-dir { transform-box: fill-box; transform-origin: top left; animation: digitarDir 0.38s ease-in-out infinite; }
            .b-g1 { transform-box: fill-box; transform-origin: bottom center; animation: barraSobe1 1.4s ease-in-out infinite; }
            .b-g2 { transform-box: fill-box; transform-origin: bottom center; animation: barraSobe2 1.7s ease-in-out infinite; }
            .b-g3 { transform-box: fill-box; transform-origin: bottom center; animation: barraSobe3 1.5s ease-in-out infinite; }
            .fumaca-cafe { animation: vaporCafe 2.1s ease-in-out infinite; }
            .flut-1 { animation: dadoFlutua1 2.6s ease-in-out infinite; }
            .flut-2 { animation: dadoFlutua2 2.9s ease-in-out infinite; }
            </style>
            <div class="analista-wrap">
                <svg width="320" height="172" viewBox="0 0 320 172" fill="none" style="filter: drop-shadow(0 5px 8px rgba(20, 26, 22, 0.14));">
                    <defs>
                        <linearGradient id="nerdCaule3D" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#DCEDC8"/>
                            <stop offset="55%" stop-color="#AED581"/>
                            <stop offset="100%" stop-color="#7CB342"/>
                        </linearGradient>
                        <linearGradient id="nerdCopa3D" x1="20%" y1="0%" x2="80%" y2="100%">
                            <stop offset="0%" stop-color="#81C784"/>
                            <stop offset="55%" stop-color="#388E3C"/>
                            <stop offset="100%" stop-color="#1B5E20"/>
                        </linearGradient>
                        <linearGradient id="nerdNoteTampa" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#37474F"/>
                            <stop offset="100%" stop-color="#141A16"/>
                        </linearGradient>
                        <linearGradient id="nerdTelaLuz" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#C8E6C9" stop-opacity="0.48"/>
                            <stop offset="100%" stop-color="#C8E6C9" stop-opacity="0"/>
                        </linearGradient>
                        <linearGradient id="nerdCaneca3D" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#FFFFFF"/>
                            <stop offset="65%" stop-color="#F1F8E9"/>
                            <stop offset="100%" stop-color="#C5E1A5"/>
                        </linearGradient>
                        <linearGradient id="nerdLenteAzul" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#FFFFFF"/>
                            <stop offset="50%" stop-color="#E1F5FE"/>
                            <stop offset="100%" stop-color="#B3E5FC"/>
                        </linearGradient>
                        <linearGradient id="nerdBaseTeclado" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stop-color="#CFD8DC"/>
                            <stop offset="100%" stop-color="#90A4AE"/>
                        </linearGradient>
                    </defs>

                    <ellipse cx="160" cy="153" rx="132" ry="4.5" fill="#141A16" opacity="0.14"/>
                    <ellipse cx="47" cy="146" rx="12" ry="2.6" fill="#141A16" opacity="0.32"/>
                    <ellipse cx="109.5" cy="146" rx="21" ry="3.2" fill="#141A16" opacity="0.34"/>
                    <ellipse cx="185" cy="146" rx="52" ry="3.4" fill="#141A16" opacity="0.34"/>
                    <ellipse cx="261" cy="146" rx="18" ry="2.8" fill="#141A16" opacity="0.32"/>

                    <polygon points="180,86 122,76 122,124 174,132" fill="url(#nerdTelaLuz)"/>

                    <g class="flut-1">
                        <rect x="184" y="30" width="24" height="17" rx="4.5" fill="#43A047" stroke="#141A16" stroke-width="1.5"/>
                        <path d="M190.5 38.5 L194.2 42.2 L201.5 34.8" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </g>
                    <g class="flut-2">
                        <circle cx="226" cy="45" r="11" fill="#FDD835" stroke="#141A16" stroke-width="1.5"/>
                        <text x="226" y="48.8" text-anchor="middle" font-family="sans-serif" font-size="9.5" font-weight="900" fill="#141A16">BI</text>
                    </g>

                    <g>
                        <path class="fumaca-cafe" d="M44 116 Q42 110 45 104 M51 116 Q49 110 52 104" stroke="#6D4C41" stroke-width="1.5" stroke-linecap="round"/>
                        <rect x="38" y="121" width="18" height="24" rx="3" fill="url(#nerdCaneca3D)" stroke="#141A16" stroke-width="1.8"/>
                        <path d="M56 126 H60.5 C64 126 64 139 60.5 139 H56" stroke="#141A16" stroke-width="1.8"/>
                        <circle cx="47" cy="133" r="5" fill="#E8F5E9" stroke="#1B5E20" stroke-width="1.2"/>
                        <text x="47" y="135.4" text-anchor="middle" font-family="sans-serif" font-size="6.8" font-weight="900" fill="#1B5E20">G</text>
                    </g>
                    <g>
                        <path d="M89 76 L92 145 H127 L122 76 Z" fill="url(#nerdCaule3D)" stroke="#141A16" stroke-width="1.9" stroke-linejoin="round"/>
                        <path d="M89 76 L92 145 H101 L98 76 Z" fill="#558B2F" opacity="0.35"/>
                        <path d="M89 83 Q106 89 122 83 L122 88 Q106 93 89 88 Z" fill="#1B5E20" opacity="0.24"/>

                        <g class="cabeca-nerd">
                            <circle cx="77" cy="69" r="16" fill="#2E7D32" stroke="#141A16" stroke-width="1.8"/>
                            <circle cx="129" cy="67" r="15" fill="#2E7D32" stroke="#141A16" stroke-width="1.8"/>
                            <circle cx="104" cy="50" r="19" fill="#43A047" stroke="#141A16" stroke-width="1.8"/>

                            <path d="M72 84 C62 78 66 58 79 58 C83 44 99 40 108 47 C118 40 132 46 132 60 C142 64 141 80 130 84 Q104 88 72 84 Z" fill="url(#nerdCopa3D)" stroke="#141A16" stroke-width="1.9" stroke-linejoin="round"/>

                            <path d="M81 66 C85 61 92 61 95 66" stroke="#A5D6A7" stroke-width="1.7" stroke-linecap="round"/>
                            <path d="M106 60 C110 55 117 55 120 60" stroke="#A5D6A7" stroke-width="1.7" stroke-linecap="round"/>
                            <path d="M93 75 C97 71 103 71 106 75" stroke="#81C784" stroke-width="1.5" stroke-linecap="round"/>
                            <circle cx="86" cy="53" r="1.6" fill="#C8E6C9"/>
                            <circle cx="115" cy="50" r="1.6" fill="#C8E6C9"/>
                        </g>

                        <g style="filter: drop-shadow(0 1.8px 1.6px rgba(20, 26, 22, 0.28));">
                            <rect x="98.5" y="88.5" width="13.5" height="10.2" rx="3.4" fill="url(#nerdLenteAzul)" stroke="#141A16" stroke-width="1.75"/>
                            <rect x="115" y="88.5" width="13.5" height="10.2" rx="3.4" fill="url(#nerdLenteAzul)" stroke="#141A16" stroke-width="1.75"/>
                            <path d="M112 93 Q113.5 91.5 115 93" stroke="#141A16" stroke-width="1.75" fill="none"/>
                            <line x1="91" y1="91.5" x2="98.5" y2="92.5" stroke="#141A16" stroke-width="1.7" stroke-linecap="round"/>
                        </g>

                        <g class="olho-nerd">
                            <circle cx="107.2" cy="93.8" r="2.1" fill="#141A16"/>
                            <circle cx="106.5" cy="93.1" r="0.75" fill="#FFFFFF"/>
                            <circle cx="123.7" cy="93.8" r="2.1" fill="#141A16"/>
                            <circle cx="123" cy="93.1" r="0.75" fill="#FFFFFF"/>
                        </g>
                        <line x1="101" y1="90.8" x2="103.5" y2="96.2" stroke="#FFFFFF" stroke-width="1.4" stroke-linecap="round" opacity="0.92"/>
                        <line x1="117.5" y1="90.8" x2="120" y2="96.2" stroke="#FFFFFF" stroke-width="1.4" stroke-linecap="round" opacity="0.92"/>
                        <path d="M110.5 104.5 Q115.5 108.2 120.5 104" stroke="#141A16" stroke-width="1.65" stroke-linecap="round"/>
                        <path class="braco-esq" d="M118 115 L139 132 L154 135" stroke="#689F38" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
                        <path class="braco-esq" d="M118 115 L139 132 L154 135" stroke="#141A16" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
                        <circle class="braco-esq" cx="155" cy="135" r="3.8" fill="#AED581" stroke="#141A16" stroke-width="1.5"/>

                        <path class="braco-dir" d="M120 121 L141 137 L160 139" stroke="#689F38" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
                        <path class="braco-dir" d="M120 121 L141 137 L160 139" stroke="#141A16" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
                        <circle class="braco-dir" cx="161" cy="139" r="3.8" fill="#AED581" stroke="#141A16" stroke-width="1.5"/>
                    </g>

                    <g>
                        <polygon points="178,84 232,78 225,135 171,135" fill="url(#nerdNoteTampa)" stroke="#141A16" stroke-width="2" stroke-linejoin="round"/>
                        <polygon points="182,88 227,83 221,130 176,130" fill="#1B3322"/>
                        <rect class="b-g1" x="184" y="111" width="6.5" height="15" rx="1.2" fill="#4FC3F7"/>
                        <rect class="b-g2" x="193.5" y="101" width="6.5" height="25" rx="1.2" fill="#FDD835"/>
                        <rect class="b-g3" x="203" y="93" width="6.5" height="33" rx="1.2" fill="#66BB6A"/>
                        <line x1="212.5" y1="96" x2="221" y2="95" stroke="#A5D6A7" stroke-width="1.8" stroke-linecap="round"/>
                        <line x1="212" y1="103" x2="219.5" y2="102" stroke="#FDD835" stroke-width="1.8" stroke-linecap="round"/>
                        <line x1="211.5" y1="110" x2="219" y2="109" stroke="#4FC3F7" stroke-width="1.8" stroke-linecap="round"/>

                        <polygon points="142,135 225,135 234,145 136,145" fill="url(#nerdBaseTeclado)" stroke="#141A16" stroke-width="1.9" stroke-linejoin="round"/>
                        <line x1="147" y1="138.5" x2="218" y2="138.5" stroke="#546E7A" stroke-width="1.5" stroke-linecap="round"/>
                        <line x1="144" y1="141.5" x2="221" y2="141.5" stroke="#546E7A" stroke-width="1.5" stroke-linecap="round"/>
                    </g>

                    <g>
                        <rect x="246" y="140" width="30" height="5" rx="1.2" fill="#1E88E5" stroke="#141A16" stroke-width="1.5"/>
                        <rect x="248" y="135" width="26" height="5" rx="1.2" fill="#FDD835" stroke="#141A16" stroke-width="1.5"/>
                        <rect x="250" y="130" width="22" height="5" rx="1.2" fill="#43A047" stroke="#141A16" stroke-width="1.5"/>
                    </g>

                    <line x1="22" y1="146" x2="298" y2="146" stroke="#141A16" stroke-width="2.4" stroke-linecap="round"/>
                </svg>
                <div style="font-size: 0.92rem; font-weight: 800; color: #141A16; margin-top: 4px;">Aguardando planilha para análise</div>
                <div style="font-size:0.78rem; color:#5A635C; margin-top:4px;">__SUBTITULO__</div>
            </div>
            """.replace("__SUBTITULO__", subtitulo),
            height=252
        )
        
    with sub_bi:
        if arquivo_bi is None:
            _mostrar_analista_vazio("Selecione acima a <b>Planilha de Pedidos do BI</b> para compilar os itens e analisar o SLA.")
    with sub_tz:
        if arq_trizy is None:
            _mostrar_analista_vazio("Selecione acima a planilha do <b>Portal Trizy</b> para cruzar as demandas.")
    with sub_at:
        if arq_atacadao is None:
            _mostrar_analista_vazio("Selecione acima a planilha do <b>Portal Atacadão</b> para iniciar o cruzamento.")
     
elif aba == "🚚 Planejamento Logística":
    st.markdown(
        """
        <div style="background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:6px solid #4CAF50; border-radius:12px; padding:14px 20px; margin-bottom:14px; box-shadow:0 4px 12px rgba(20,26,22,0.12);">
            <div style="display:flex; align-items:center; gap:8px; margin-bottom:4px;">
                <span style="background:#2E7D32; color:#FFFFFF; font-size:0.65rem; font-weight:800; padding:2px 8px; border-radius:6px; letter-spacing:0.06em; text-transform:uppercase;">Visão Executiva</span>
                <span style="color:#A5D6A7; font-size:0.75rem; font-weight:600;">Programação • Frota • Frete • Ranking</span>
            </div>
            <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; letter-spacing:-0.01em;">📡 Monitoramento e Indicadores de Pedidos</div>
            <div style="font-size:0.8rem; color:#CBD5E1; margin-top:2px;">Acompanhe o volume programado, faturamento, custo de frete e concentração por unidade e cliente.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    df_plan = carregar_dados("planejamento")

    if df_plan.empty:
        df_plan = pd.DataFrame(columns=COLUNAS_PLANEJAMENTO)
    else:
        for col in COLUNAS_PLANEJAMENTO:
            if col not in df_plan.columns:
                df_plan[col] = ""

    df_plan = df_plan.fillna("").astype(object)
    for col_p in COLUNAS_PLANEJAMENTO:
        if col_p in df_plan.columns:
            df_plan[col_p] = df_plan[col_p].apply(
                lambda v: "" if str(v).strip().upper() in ("NAN", "NONE", "<NA>") else (
                    str(v).strip()[:-2] if str(v).strip().endswith(".0") else str(v).strip()
                )
            )
    for col_dt in ("Data", "Data da entrega"):
        if col_dt in df_plan.columns:
            df_plan[col_dt] = df_plan[col_dt].apply(formatar_data_br_str)
    if "Hora" in df_plan.columns:
        df_plan["Hora"] = df_plan["Hora"].apply(formatar_hora_br_str)
    for col_vl in ("Valor Pedido", "Valor de Frete"):
        if col_vl in df_plan.columns:
            df_plan[col_vl] = df_plan[col_vl].apply(formatar_moeda_br_str)

    df_plan["Nº Pedido"] = df_plan["Nº Pedido"].apply(limpar_texto)
    status_padrao = STATUS_PLANEJAMENTO.copy().pop(0)
    df_plan["Status"] = df_plan["Status"].apply(lambda s: s if str(s).strip() != "" else status_padrao)
    def _carga_bate_com_pedido(id_carga_limpo, campo_plan_limpo):
        if not id_carga_limpo or not campo_plan_limpo:
            return False
        if id_carga_limpo == campo_plan_limpo:
            return True
        return bool(re.search(r"(?<![A-Z0-9])" + re.escape(id_carga_limpo) + r"(?![A-Z0-9])", campo_plan_limpo))

    def sincronizar_status_planejamento_auto(df_p_in):
        if df_p_in.empty:
            return df_p_in
        df_c_sync = carregar_dados("cargas")
        status_cargas_map = {}
        if not df_c_sync.empty and "id_carga" in df_c_sync.columns:
            df_c_sync["pedido_real"] = pd.to_numeric(df_c_sync["pedido_real"], errors="coerce").fillna(0).astype(int)
            df_c_sync["bipado"] = pd.to_numeric(df_c_sync["bipado"], errors="coerce").fillna(0).astype(int)
            for cid_s, grp_s in df_c_sync.groupby("id_carga", sort=False):
                cid_k = limpar_texto(cid_s)
                if cid_k:
                    status_cargas_map[cid_k] = {
                        "bipado": int(grp_s["bipado"].sum()),
                        "concluida": verificar_carga_100_concluida(grp_s)
                    }

        pedidos_checkin_patio = set()
        try:
            df_chk_sync = carregar_dados("checkin")
            if df_chk_sync is not None and not df_chk_sync.empty and "Nota Fiscal / Pedido" in df_chk_sync.columns:
                for _, r_ck in df_chk_sync.iterrows():
                    tipo_ck = limpar_texto(r_ck.get("Tipo", ""))
                    if tipo_ck in ("", "CARREGAMENTO"):
                        doc_ck = limpar_texto(r_ck.get("Nota Fiscal / Pedido", ""))
                        if doc_ck:
                            pedidos_checkin_patio.add(doc_ck)
                            for tk_ck in re.findall(r"[A-Z0-9-]+", doc_ck):
                                if len(tk_ck) >= 3:
                                    pedidos_checkin_patio.add(tk_ck)
        except Exception:
            pass

        agora_sp = datetime.now(FUSO_BR)
        alterou_algo = False
        df_p_out = df_p_in.copy()
        df_p_out["Status"] = df_p_out["Status"].astype(object)

        for idx_s, row_s in df_p_out.iterrows():
            ped_s = limpar_texto(row_s.get("Nº Pedido", ""))
            idc_s = limpar_texto(row_s.get("id_carga", ""))
            st_atual = str(row_s.get("Status", "")).strip()
            st_atual_limpo = limpar_texto(st_atual)
            val_s = str(row_s.get("validado", "")).strip()
            esta_auditada = bool(val_s and val_s.lower() not in ("nan", "none", "null", "nao", "não"))

            info_c = status_cargas_map.get(idc_s) or status_cargas_map.get(ped_s)
            if info_c is None and ped_s:
                for k_cid, v_inf in status_cargas_map.items():
                    if _carga_bate_com_pedido(k_cid, ped_s):
                        info_c = v_inf
                        break

            fez_checkin = False
            if pedidos_checkin_patio:
                for p_ck in pedidos_checkin_patio:
                    if _carga_bate_com_pedido(p_ck, ped_s) or (idc_s and _carga_bate_com_pedido(p_ck, idc_s)):
                        fez_checkin = True
                        break

            novo_st = st_atual

            if esta_auditada and (info_c is None or info_c["concluida"]):
                novo_st = "✅ Carregado / Liberado"
            elif info_c is not None and info_c["bipado"] > 0 and st_atual != "✅ Carregado / Liberado":
                novo_st = "📦 Em Conferência"
            elif fez_checkin and st_atual_limpo in (limpar_texto("⏳ Aguardando Veículo"), limpar_texto("⚠️ Atrasado / Ocorrência")):
                novo_st = "🚚 Veículo no Pátio"
            elif st_atual_limpo == limpar_texto("⏳ Aguardando Veículo"):
                dt_ag = interpretar_data_br(row_s.get("Data", ""))
                hr_ag = formatar_hora_br_str(row_s.get("Hora", ""))
                if dt_ag is not None and (agora_sp.date() - dt_ag).days <= 7:
                    if hr_ag and ":" in hr_ag:
                        hh, mm = [int(x) for x in hr_ag.split(":")[:2]]
                        dt_hr_ag = datetime(dt_ag.year, dt_ag.month, dt_ag.day, hh, mm, tzinfo=FUSO_BR)
                        if agora_sp > (dt_hr_ag - pd.Timedelta(hours=1)):
                            novo_st = "⚠️ Atrasado / Ocorrência"
                    elif agora_sp.date() > dt_ag:
                        novo_st = "⚠️ Atrasado / Ocorrência"

            if novo_st != st_atual:
                df_p_out.at[idx_s, "Status"] = novo_st
                alterou_algo = True

        if alterou_algo:
            salvar_dados(df_p_out[COLUNAS_PLANEJAMENTO], "planejamento")
        return df_p_out

    df_plan = sincronizar_status_planejamento_auto(df_plan)    
    MESES_PT = {
        "01": "Janeiro", "02": "Fevereiro", "03": "Março", "04": "Abril",
        "05": "Maio", "06": "Junho", "07": "Julho", "08": "Agosto",
        "09": "Setembro", "10": "Outubro", "11": "Novembro", "12": "Dezembro"
    }

    REV_MESES_PT = {v: k for k, v in MESES_PT.items()}

    def extrair_mes_ano_label(data_str):
        s = str(data_str).strip()
        partes = s.split("/")
        if len(partes) == 3 and len(partes[1]) == 2 and len(partes[2]) == 4:
            nome_m = MESES_PT.get(partes[1], partes[1])
            return f"{nome_m}/{partes[2]}"
        return ""

    df_plan_hist_kpi = carregar_dados("planejamento_historico")
    if df_plan_hist_kpi is not None and not df_plan_hist_kpi.empty:
        for col_h in COLUNAS_PLANEJAMENTO:
            if col_h not in df_plan_hist_kpi.columns:
                df_plan_hist_kpi[col_h] = ""
        df_plan_hist_kpi = df_plan_hist_kpi[COLUNAS_PLANEJAMENTO].fillna("").astype(object)
        df_plan_hist_kpi["Nº Pedido"] = df_plan_hist_kpi["Nº Pedido"].apply(limpar_texto)
        df_plan_hist_kpi["Data"] = df_plan_hist_kpi["Data"].apply(formatar_data_br_str)
        for col_vl_h in ("Valor Pedido", "Valor de Frete"):
            df_plan_hist_kpi[col_vl_h] = df_plan_hist_kpi[col_vl_h].apply(formatar_moeda_br_str)
        df_plan_total_kpi = pd.concat([df_plan[COLUNAS_PLANEJAMENTO], df_plan_hist_kpi], ignore_index=True)
    else:
        df_plan_total_kpi = df_plan[COLUNAS_PLANEJAMENTO].copy()

    df_plan_total_kpi["_mes_ano_kpi"] = df_plan_total_kpi["Data"].apply(extrair_mes_ano_label)
    meses_disponiveis = sorted(
        [m for m in df_plan_total_kpi["_mes_ano_kpi"].unique() if m != ""],
        key=lambda x: (x.split("/")[1], REV_MESES_PT.get(x.split("/")[0], "00"))
    )

    col_f_mes, _ = st.columns([1.6, 3.4])
    meses_escolhidos = col_f_mes.multiselect(
        "📅 Período (Mês):",
        options=meses_disponiveis,
        default=[],
        placeholder="Todos os meses...",
        key="kpi_plan_meses_selecionados"
    )

    df_plan_ativos = df_plan_total_kpi[df_plan_total_kpi["Nº Pedido"].astype(str).str.strip() != ""].copy()
    df_kpi_plan = df_plan_ativos.copy() if not meses_escolhidos else df_plan_ativos[df_plan_ativos["_mes_ano_kpi"].isin(meses_escolhidos)].copy()

    total_prog_kpi = int(len(df_kpi_plan))
    soma_pedidos_kpi = float(pd.to_numeric(df_kpi_plan["Valor Pedido"].apply(converter_moeda_para_float), errors="coerce").fillna(0.0).sum()) if not df_kpi_plan.empty else 0.0
    soma_frete_kpi = float(pd.to_numeric(df_kpi_plan["Valor de Frete"].apply(converter_moeda_para_float), errors="coerce").fillna(0.0).sum()) if not df_kpi_plan.empty else 0.0
    perc_frete_kpi = (soma_frete_kpi / soma_pedidos_kpi * 100.0) if soma_pedidos_kpi > 0 else 0.0
    
    fmt_pedidos_kpi = f"R$ {soma_pedidos_kpi:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    fmt_frete_kpi = f"R$ {soma_frete_kpi:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    st.markdown("<div style='font-size:0.72rem; font-weight:800; text-transform:uppercase; letter-spacing:0.07em; color:#4A544D; margin:10px 0 6px 2px;'>📊 Volumetria e Indicadores Financeiros</div>", unsafe_allow_html=True)
    k_top1, k_top2, k_top3 = st.columns(3, gap="medium")
    k_top1.markdown(
        f"<div style='background:#FAF8F5; border:1px solid rgba(27,94,32,0.3); border-left:5px solid #1B5E20; border-radius:10px; padding:8px 14px; box-shadow:0 2px 6px rgba(0,0,0,0.04);'>"
        f"<div style='font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; color:#4A544D; font-weight:700;'>📋 Total Programado</div>"
        f"<div style='font-size:1.38rem; font-weight:800; color:#141A16; margin-top:1px;'>{total_prog_kpi} <span style='font-size:0.78rem; font-weight:600; color:#5A635C;'>pedidos</span></div>"
        f"</div>",
        unsafe_allow_html=True
    )
    k_top2.markdown(
        f"<div style='background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:5px solid #4CAF50; border-radius:10px; padding:8px 14px; box-shadow:0 4px 12px rgba(20,26,22,0.12);'>"
        f"<div style='font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; color:#A5D6A7; font-weight:700;'>💰 Valor Total dos Pedidos</div>"
        f"<div style='font-size:1.38rem; font-weight:800; color:#FFFFFF; margin-top:1px;'>{fmt_pedidos_kpi}</div>"
        f"</div>",
        unsafe_allow_html=True
    )
    perc_fr_str = f"{perc_frete_kpi:.1f}".replace(".", ",")
    k_top3.markdown(
        f"<div style='background:#FAF8F5; border:1px solid rgba(2,132,199,0.35); border-left:5px solid #0284C7; border-radius:10px; padding:8px 14px; box-shadow:0 2px 6px rgba(0,0,0,0.04);'>"
        f"<div style='display:flex; justify-content:space-between; align-items:center;'>"
        f"<span style='font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; color:#0369A1; font-weight:700;'>🚛 Valor Total de Frete</span>"
        f"<span style='background:#FEE2E2; color:#991B1B; border:1px solid #FCA5A5; font-size:0.68rem; font-weight:800; padding:1px 7px; border-radius:10px;'>{perc_fr_str}% s/ pedidos</span>"
        f"</div>"
        f"<div style='font-size:1.38rem; font-weight:800; color:#0C4A6E; margin-top:1px;'>{fmt_frete_kpi}</div>"
        f"</div>",
        unsafe_allow_html=True
    )

    st.markdown("<div style='font-size:0.72rem; font-weight:800; text-transform:uppercase; letter-spacing:0.07em; color:#4A544D; margin:14px 0 6px 2px;'>📍 Distribuição Operacional e Concentração de Clientes</div>", unsafe_allow_html=True)

    c_locais, c_top_clientes = st.columns(2, gap="medium")
    with c_locais:
        df_loc_kpi = df_kpi_plan.copy()
        df_loc_kpi["_loc_limpo"] = df_loc_kpi["Local de Carregamento"].astype(str).str.strip()
        df_loc_validos = df_loc_kpi[df_loc_kpi["_loc_limpo"] != ""].copy()

        if not df_loc_validos.empty:
            df_loc_validos["_eh_transf"] = df_loc_validos["Nº Pedido"].apply(eh_pedido_transferencia)
            dados_loc_sort = list()
            for loc_nome, grupo_loc in df_loc_validos.groupby("_loc_limpo", sort=False):
                qtd_tot_loc = int(len(grupo_loc))
                qtd_tr_loc = int(grupo_loc["_eh_transf"].sum())
                dados_loc_sort.append((qtd_tot_loc, loc_nome, qtd_tr_loc))
            dados_loc_sort.sort(key=lambda x: x[0], reverse=True)

            badges_loc_html = ""
            for q_loc, nm_loc, q_tr in dados_loc_sort:
                tr_tag = f" <span style='color:#1B5E20; font-size:0.72rem;'>({q_tr} transf.)</span>" if q_tr > 0 else ""
                badges_loc_html += (
                    f"<span style='display:inline-flex; align-items:center; gap:5px; background:#FFFFFF; border:1px solid rgba(27,94,32,0.3); "
                    f"border-radius:8px; padding:4px 10px; font-size:0.78rem; color:#141A16;'>"
                    f"<b>{nm_loc}</b><span style='background:#E8F5E9; color:#1B5E20; font-weight:800; padding:1px 7px; border-radius:6px;'>{q_loc}</span>{tr_tag}</span>"
                )
            st.markdown(
                f"<div style='background:#FAF8F5; border:1px solid rgba(27,94,32,0.28); border-radius:12px; padding:12px 16px; height:100%;'>"
                f"<div style='font-size:0.8rem; font-weight:800; color:#141A16; margin-bottom:8px;'>🏭 Quantidade por Local de Carregamento</div>"
                f"<div style='display:flex; flex-wrap:wrap; gap:6px;'>{badges_loc_html}</div></div>",
                unsafe_allow_html=True
            )
        else:
            st.info("Nenhum local de carregamento informado neste período.")

    with c_top_clientes:
        mask_nao_transf = ~df_kpi_plan["Nº Pedido"].apply(eh_pedido_transferencia)
        clientes_series = df_kpi_plan.loc[mask_nao_transf, "Cliente"].astype(str).str.strip()
        clientes_validos = clientes_series[clientes_series != ""]

        if not clientes_validos.empty:
            top3_cli = clientes_validos.value_counts().head(3)
            medalhas = ["🥇", "🥈", "🥉"]
            cores_med = ["#FEF3C7", "#F1F5F9", "#FFEDD5"]
            bordas_med = ["#F59E0B", "#94A3B8", "#F97316"]
            badges_cli_html = ""
            for idx_c, (cli, qtd) in enumerate(top3_cli.items()):
                badges_cli_html += (
                    f"<span style='display:inline-flex; align-items:center; gap:6px; background:{cores_med[idx_c]}; border:1px solid {bordas_med[idx_c]}; "
                    f"border-radius:8px; padding:4px 10px; font-size:0.78rem; color:#141A16;'>"
                    f"<span>{medalhas[idx_c]}</span><b>{cli}</b>"
                    f"<span style='background:#FFFFFF; color:#141A16; font-weight:800; padding:1px 7px; border-radius:6px;'>{qtd}</span></span>"
                )
            st.markdown(
                f"<div style='background:#FAF8F5; border:1px solid rgba(27,94,32,0.28); border-radius:12px; padding:12px 16px; height:100%;'>"
                f"<div style='font-size:0.8rem; font-weight:800; color:#141A16; margin-bottom:8px;'>🏆 Top 3 Clientes Mais Atendidos</div>"
                f"<div style='display:flex; flex-wrap:wrap; gap:6px;'>{badges_cli_html}</div></div>",
                unsafe_allow_html=True
            )
        else:
            st.info("Nenhum cliente comercial registrado neste período.")

    df_plan.drop(columns=["_mes_ano_kpi"], inplace=True, errors="ignore")

    st.divider()

    sub_exp, sub_op, sub_calc, sub_inc, sub_ed, sub_tr, sub_chk = st.tabs([
        "📋 Painel de Expedição",
        "⚡ Atualização & Avisos",
        "🧮 Calculadora de Frete",
        "➕ Incluir Pedido",
        "✏️ Editar / Excluir",
        "🚚 Espelho Transportadora",
        "🪪 Check-in de Liberação"
    ])
    
    with sub_exp:    
        st.markdown(
            """
            <div style="background:linear-gradient(135deg, #0F172A 0%, #1E293B 100%); border:1px solid #334155; border-left:6px solid #38BDF8; border-radius:12px; padding:12px 18px; margin-bottom:12px; box-shadow:0 4px 12px rgba(15,23,42,0.12);">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:1.08rem; font-weight:800; color:#FFFFFF;">🗓️ Painel de Expedição</span>
                    <span style="background:rgba(56,189,248,0.18); color:#7DD3FC; border:1px solid rgba(56,189,248,0.35); font-size:0.65rem; font-weight:800; padding:2px 9px; border-radius:6px; text-transform:uppercase; letter-spacing:0.05em;">Operação Diária</span>
                </div>
                <div style="font-size:0.77rem; color:#CBD5E1; margin-top:3px;">Filtre por data, status ou cliente para gerenciar cargas programadas, horários, motoristas e observações.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        df_exibir_plan = df_plan[df_plan["Nº Pedido"].astype(str).str.strip() != ""][COLUNAS_PLANEJAMENTO].copy()
    
        df_plan["Notificação"] = df_plan["Notificação"].astype(str).str.strip()
        login_atual_nt = st.session_state.get("login_usuario", "")
        nome_atual_nt = st.session_state.get("nome_usuario", "")
    
        def extrair_minhas_notifs(txt_raw):
            s_nt = str(txt_raw).strip()
            if not s_nt or s_nt.lower() in ("nan", "none", "null"):
                return list()
            login_u = limpar_texto(st.session_state.login_usuario)
            nome_u = limpar_texto(st.session_state.nome_usuario)
            minhas = list()
            for parte in s_nt.split(" || "):
                p_limpa = parte.strip()
                if not p_limpa:
                    continue
                lidos_set = set()
                if "[LIDO:" in p_limpa:
                    trecho_lidos = p_limpa.split("[LIDO:").pop(1).split("]").pop(0)
                    lidos_set = {limpar_texto(u) for u in trecho_lidos.split(",") if limpar_texto(u)}
                if login_u in lidos_set or nome_u in lidos_set:
                    continue
                if "[PARA:" not in p_limpa:
                    minhas.append(p_limpa)
                else:
                    destino = limpar_texto(p_limpa.split("[PARA:").pop(1).split("]").pop(0))
                    if destino in ("TODOS", login_u, nome_u):
                        minhas.append(p_limpa)
            return minhas
    
        lista_alertas_plan = list()
        for idx_nt, row_nt in df_plan.iterrows():
            for msg_bruta in extrair_minhas_notifs(row_nt.get("Notificação", "")):
                lista_alertas_plan.append((idx_nt, row_nt, msg_bruta))
    
        if lista_alertas_plan:
            with st.container(border=True):
                st.error(f"🔔 **Você tem {len(lista_alertas_plan)} notificação(ões) importante(s)!**")
                st.markdown(
                    """
                    <style>
                    div[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stAlert"]) div.stButton > button {
                        background-color: #C65353 !important;
                        border: 1px solid #A83E3E !important;
                        color: #FFFFFF !important;
                    }
                    div[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stAlert"]) div.stButton > button p {
                        color: #FFFFFF !important;
                        font-weight: 600 !important;
                    }
                    div[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stAlert"]) div.stButton > button:hover {
                        background-color: #B24343 !important;
                    }
                    </style>
                    """,
                    unsafe_allow_html=True
                )
                for seq_nt, (idx_nt, row_nt, msg_bruta) in enumerate(lista_alertas_plan):
                    c_nt_txt, c_nt_btn = st.columns((4, 1), vertical_alignment="center")
                    msg_exibir = re.sub(r"^\[PARA:\s*[^\]]+\]\s*", "", msg_bruta).strip()
                    msg_exibir = re.sub(r"\s*\[LIDO:\s*[^\]]+\]", "", msg_exibir).strip()
                    msg_exibir = msg_exibir.replace("(DE: ", "(")
                    c_nt_txt.markdown(
                        f"📌 **Pedido {row_nt['Nº Pedido']}** ({row_nt['Cliente']} - {row_nt['Data']} {row_nt['Hora']}): "
                        f"<span style='color: #0D3B16; font-weight: bold;'>{msg_exibir}</span>",
                        unsafe_allow_html=True
                    )
                    if c_nt_btn.button("✔️ Marcar como Lido", key=f"btn_ler_notif_{idx_nt}_{seq_nt}", use_container_width=True):
                        df_plan["Notificação"] = df_plan["Notificação"].fillna("").astype(object)
                        partes_atuais = [x.strip() for x in str(df_plan.at[idx_nt, "Notificação"]).split(" || ") if x.strip()]
                        if msg_bruta in partes_atuais:
                            idx_msg = partes_atuais.index(msg_bruta)
                            if "[PARA: TODOS]" in msg_bruta.upper():
                                login_leitor = limpar_texto(st.session_state.login_usuario)
                                if "[LIDO:" in msg_bruta:
                                    base_m, resto_m = msg_bruta.split("[LIDO:", 1)
                                    lidos_atual = resto_m.split("]", 1).pop(0).strip()
                                    novos_lidos = f"{lidos_atual}, {login_leitor}" if lidos_atual else login_leitor
                                    partes_atuais[idx_msg] = f"{base_m.strip()} [LIDO: {novos_lidos}]"
                                else:
                                    partes_atuais[idx_msg] = f"{msg_bruta} [LIDO: {login_leitor}]"
                            else:
                                partes_atuais.remove(msg_bruta)
                        df_plan.at[idx_nt, "Notificação"] = " || ".join(partes_atuais)
                        salvar_dados(df_plan[COLUNAS_PLANEJAMENTO], "planejamento")
                        st.toast(f"✔️ Notificação do pedido {row_nt['Nº Pedido']} concluída!", icon="✔️")
                        st.rerun()
                        
        ferramenta_plan_sel = ""
        if not df_exibir_plan.empty:
            st.markdown("<div style='font-size:0.72rem; font-weight:800; text-transform:uppercase; letter-spacing:0.07em; color:#334155; margin:4px 0 4px 2px;'>🎯 Filtros Rápidos da Programação</div>", unsafe_allow_html=True)        
            f_col1, f_col2, _ = st.columns([1.7, 2.5, 1.8], gap="small")
            with f_col1:
                datas_carreg = sorted(
                    [d for d in df_exibir_plan["Data"].dropna().unique().tolist() if str(d).strip() != ""],
                    key=lambda x: datetime.strptime(x, "%d/%m/%Y") if len(x.split("/")) == 3 else datetime.max
                )
                filtro_data_carreg = st.multiselect(
                    "Data de Carregamento:",
                    options=datas_carreg,
                    default=[],
                    placeholder="Todas as datas...",
                    key="filtro_fila_datas_carreg"
                )
            with f_col2:
                filtro_status_plan = st.multiselect(
                    "Status:",
                    STATUS_PLANEJAMENTO,
                    default=[],
                    placeholder="Todos os status",
                    key="filtro_fila_status"
                )
    
            if filtro_data_carreg:
                df_exibir_plan = df_exibir_plan[df_exibir_plan["Data"].isin(filtro_data_carreg)]
            if filtro_status_plan:
                status_sel_norm = [limpar_texto(s) for s in filtro_status_plan]
                df_exibir_plan = df_exibir_plan[df_exibir_plan["Status"].apply(limpar_texto).isin(status_sel_norm)]
    
            st_norm = df_exibir_plan["Status"].apply(limpar_texto)
            tr_norm = df_exibir_plan["Transportadora"].apply(limpar_texto)
            qtd_st1 = int((st_norm == limpar_texto("⏳ Aguardando Veículo")).sum())
            qtd_st2 = int((st_norm == limpar_texto("🚚 Veículo no Pátio")).sum())
            qtd_st3 = int((st_norm == limpar_texto("📦 Em Conferência")).sum())
            qtd_st4 = int((st_norm == limpar_texto("✅ Carregado / Liberado")).sum())
            qtd_st5 = int((st_norm == limpar_texto("⚠️ Atrasado / Ocorrência")).sum())
            qtd_contratar = int(tr_norm.str.contains("CONTRATAR", na=False).sum())
    
            def _card_status_exp(icone, titulo, valor, bg, borda, cor_tit, cor_val):
                return (
                    f"<div style='background:{bg}; border:1px solid {borda}55; border-left:4px solid {borda}; "
                    f"border-radius:10px; padding:8px 10px; margin-bottom:8px; box-shadow:0 2px 5px rgba(0,0,0,0.03);'>"
                    f"<div style='font-size:0.68rem; font-weight:700; color:{cor_tit}; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;'>{icone} {titulo}</div>"
                    f"<div style='font-size:1.35rem; font-weight:800; color:{cor_val}; margin-top:2px;'>{valor}</div>"
                    f"</div>"
                )
    
            st.markdown("<div style='font-size:0.72rem; font-weight:800; text-transform:uppercase; letter-spacing:0.07em; color:#334155; margin:10px 0 6px 2px;'>🚛 Situação das Cargas no Filtro Atual</div>", unsafe_allow_html=True)        
            k1, k2, k3, k4, k5, k6 = st.columns(6, gap="small")
            k1.markdown(_card_status_exp("⏳", "Aguardando Veículo", qtd_st1, "#FFFBEB", "#D97706", "#92400E", "#78350F"), unsafe_allow_html=True)
            k2.markdown(_card_status_exp("🚚", "Veículo no Pátio", qtd_st2, "#F0F9FF", "#0284C7", "#075985", "#0C4A6E"), unsafe_allow_html=True)
            k3.markdown(_card_status_exp("📦", "Em Conferência", qtd_st3, "#EEF2FF", "#4F46E5", "#3730A3", "#312E81"), unsafe_allow_html=True)
            k4.markdown(_card_status_exp("✅", "Carregado / Liberado", qtd_st4, "#ECFDF5", "#059669", "#065F46", "#064E3B"), unsafe_allow_html=True)
            k5.markdown(_card_status_exp("⚠️", "Atrasado / Ocorrência", qtd_st5, "#FEF2F2", "#DC2626", "#991B1B", "#7F1D1D"), unsafe_allow_html=True)
            k6.markdown(_card_status_exp("📝", "Contratar Transp.", qtd_contratar, "#FFF7ED", "#EA580C", "#9A3412", "#7C2D12"), unsafe_allow_html=True)
                 
            feriados_plan = obter_feriados_sistema()
            mapa_lt_plan = obter_mapa_lead_time()
    
            def calc_lt_e_sugestao(row_p):
                u_p = limpar_texto(row_p.get("UF", ""))
                c_p = limpar_texto(row_p.get("Cidade", ""))
                lt_info_p = mapa_lt_plan.get((u_p, c_p))
                if lt_info_p is None:
                    return "-", "-"
                lt_v, rota_v, km_v, _, _ = calcular_dias_rota_efetivos(lt_info_p)
                km_tag = f" • {int(round(km_v))}km" if km_v is not None else ""
                dt_ent_p = pd.to_datetime(str(row_p.get("Data da entrega", "")).strip(), dayfirst=True, errors="coerce")
                if pd.isna(dt_ent_p):
                    return f"{lt_v}d ({rota_v}d rota{km_tag})", "-"
                dt_sug_p = subtrair_dias_uteis(dt_ent_p, rota_v, feriados_plan)
                return f"{lt_v}d ({rota_v}d rota{km_tag})", dt_sug_p.strftime("%d/%m/%Y")
    
            df_tab_plan = df_exibir_plan.drop(columns=["Notificação"], errors="ignore").copy()
            res_lt_plan = [list(t) for t in df_tab_plan.apply(calc_lt_e_sugestao, axis=1).tolist()]
            df_tab_plan["Lead Time"] = [t[0] for t in res_lt_plan]
            df_tab_plan["Sugestão Carreg."] = [t[1] for t in res_lt_plan]
    
            st.html('<span class="filtro-expedicao-azul"></span>')        
            renderizar_tabela_wms(
                df_tab_plan,
                "planejamento_geral",
    
                use_container_width=True,
                hide_index=True,
                    column_order=[
                        "Data", "Hora", "Data da entrega", "Local de Carregamento",
                        "Ordem de Carregamento", "Nº Pedido", "Valor Pedido", "Cliente",
                        "Transportadora", "Placa do veículo", "Tipo de Veículo",
                        "Valor de Frete", "UF", "Cidade", "CIF/FOB",
                        "Veículo compartilhado", "Lead Time", "Sugestão Carreg.",
                        "Observação", "Status", "Nota Fiscal"
                    ],                
                column_config={
                    "Data": st.column_config.TextColumn("📅 Data", width="small"),
                    "Hora": st.column_config.TextColumn("⏰ Hora", width="small"),
                    "Local de Carregamento": st.column_config.TextColumn("🏭 Local", width="small"),
                    "Ordem de Carregamento": st.column_config.TextColumn("📄 Ordem", width="small"),
                    "Nº Pedido": st.column_config.TextColumn("📦 Pedido / Carga", width="medium"),
                    "Valor Pedido": st.column_config.TextColumn("💰 Valor Pedido", width="small"),
                    "Cliente": st.column_config.TextColumn("🏢 Cliente", width="medium"),
                    "Transportadora": st.column_config.TextColumn("🚚 Transportadora", width="medium"),
                    "Placa do veículo": st.column_config.TextColumn("🚛 Placa", width="small"),
                    "Tipo de Veículo": st.column_config.TextColumn("🚐 Veículo", width="small"),
                    "Valor de Frete": st.column_config.TextColumn("💵 Frete", width="small"),
                    "UF": st.column_config.TextColumn("🗺️ UF", width="small"),
                    "Cidade": st.column_config.TextColumn("📍 Cidade", width="medium"),
                    "CIF/FOB": st.column_config.TextColumn("🔄 CIF/FOB", width="small"),
                    "Veículo compartilhado": st.column_config.TextColumn("🤝 Compartilhado", width="small"),
                    "Data da entrega": st.column_config.TextColumn("🏁 Entrega", width="small"),
                    "Lead Time": st.column_config.TextColumn("⏱️ Lead Time", width="small"),
                    "Sugestão Carreg.": st.column_config.TextColumn("🎯 Sugestão Carreg.", width="small"),
                    "Observação": st.column_config.TextColumn("📝 Observação", width="large"),
                    "Status": st.column_config.TextColumn("🚦 Status", width="medium"),
                    "Nota Fiscal": st.column_config.TextColumn("🧾 Nota Fiscal", width="small"),
                }
            )
            if not df_tab_plan.empty:
                cols_exp_plan = [
                    "Data", "Hora", "Data da entrega", "Local de Carregamento",
                    "Ordem de Carregamento", "Nº Pedido", "Valor Pedido", "Cliente",
                    "Transportadora", "Placa do veículo", "Tipo de Veículo",
                    "Valor de Frete", "UF", "Cidade", "CIF/FOB",
                    "Veículo compartilhado", "Lead Time", "Sugestão Carreg.",
                    "Observação", "Status", "Nota Fiscal"
                ]
                cols_validas_plan = [c for c in cols_exp_plan if c in df_tab_plan.columns]
                buf_plan_xlsx = io.BytesIO()
                with pd.ExcelWriter(buf_plan_xlsx, engine="openpyxl") as writer:
                    df_tab_plan[cols_validas_plan].to_excel(writer, index=False, sheet_name="Planejamento")
                st.download_button(
                    label="📥 Exportar Planejamento (Excel)",
                    data=buf_plan_xlsx.getvalue(),
                    file_name=f"planejamento_expedicao_{datetime.now().strftime('%d_%m_%Y')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    key="btn_dl_plan_xlsx"
                )            
    with sub_op:    
        st.markdown(
            """
            <div style="background:linear-gradient(135deg, #1E1B4B 0%, #312E81 100%); border:1px solid #4338CA; border-left:6px solid #818CF8; border-radius:12px; padding:12px 18px; margin-bottom:12px; box-shadow:0 4px 12px rgba(30,27,75,0.14);">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:1.08rem; font-weight:800; color:#FFFFFF;">⚡ Atualização Rápida & Avisos Operacionais</span>
                    <span style="background:rgba(129,140,248,0.22); color:#C7D2FE; border:1px solid rgba(129,140,248,0.40); font-size:0.65rem; font-weight:800; padding:2px 9px; border-radius:6px; text-transform:uppercase; letter-spacing:0.05em;">Ação Rápida</span>
                </div>
                <div style="font-size:0.77rem; color:#E0E7FF; margin-top:3px;">Altere o status de qualquer carga em 1 clique ou dispare alertas diretos para a equipe e conferentes.</div>
            </div>
            """,
            unsafe_allow_html=True
        )     
        st.markdown(
            """
            <style>
            div[data-testid="stElementContainer"]:has(.marc-azul) + div[data-testid="stExpander"] > details > summary {
                background: linear-gradient(90deg, #E0F2FE 0%, #F8FAFC 100%) !important;
                border-left: 6px solid #0284C7 !important;
            }
            div[data-testid="stElementContainer"]:has(.marc-verde) + div[data-testid="stExpander"] > details > summary {
                background: linear-gradient(90deg, #DCFCE7 0%, #F8FAF8 100%) !important;
                border-left: 6px solid #2E7D32 !important;
            }
            div[data-testid="stElementContainer"]:has(.marc-ambar) + div[data-testid="stExpander"] > details > summary {
                background: linear-gradient(90deg, #FEF3C7 0%, #FFFBEB 100%) !important;
                border-left: 6px solid #D97706 !important;
            }
            </style>
            """,
            unsafe_allow_html=True
        )

        col_op_st, col_op_nt = st.columns(2, gap="medium")

        with col_op_st:
            with st.container(border=True, height="stretch"):
                st.markdown(
                    "<div style='background:#ECFDF5; border:1px solid rgba(27,94,32,0.25); border-left:5px solid #1B5E20; border-radius:8px; padding:8px 12px; margin-bottom:10px;'>"
                    "<div style='font-size:0.86rem; font-weight:800; color:#064E3B;'>⚡ Atualização Rápida de Status</div>"
                    "<div style='font-size:0.74rem; color:#065F46;'>Altere a etapa operacional de qualquer pedido em 1 clique</div>"
                    "</div>",
                    unsafe_allow_html=True
                )
                opcoes_rapidas = {
                    f"Pedido {r['Nº Pedido']} — {r['Cliente']} ({r['Status']})": idx
                    for idx, r in df_exibir_plan.iterrows()
                }
                if opcoes_rapidas:
                    sel_rapida = st.selectbox("Selecione o Pedido:", list(opcoes_rapidas.keys()), key="sel_status_rapido")
                    idx_rapido = opcoes_rapidas[sel_rapida]
                    status_atual_item = df_plan.at[idx_rapido, "Status"]
                    idx_st_padrao = STATUS_PLANEJAMENTO.index(status_atual_item) if status_atual_item in STATUS_PLANEJAMENTO else 0
                    st_b1, st_b2 = st.columns((2, 1.1), vertical_alignment="bottom")
                    novo_status_rapido = st_b1.selectbox("Novo Status:", STATUS_PLANEJAMENTO, index=idx_st_padrao, key="novo_status_rapido")
                    if st_b2.button("💾 Atualizar", type="primary", use_container_width=True, key="btn_status_rapido"):
                        df_plan["Status"] = df_plan["Status"].astype(object)
                        df_plan.at[idx_rapido, "Status"] = novo_status_rapido
                        salvar_dados(df_plan[COLUNAS_PLANEJAMENTO], "planejamento")
                        st.toast(f"Status do pedido '{df_plan.at[idx_rapido, 'Nº Pedido']}' alterado para {novo_status_rapido.replace('✅ ', '')}!", icon="✅")
                        st.rerun()

        with col_op_nt:
            if tem_permissao("🔔 Lançar Notificações"):
                with st.container(border=True, height="stretch"):
                    st.markdown(
                        "<div style='background:#FFFBEB; border:1px solid rgba(217,119,6,0.30); border-left:5px solid #D97706; border-radius:8px; padding:8px 12px; margin-bottom:10px;'>"
                        "<div style='font-size:0.86rem; font-weight:800; color:#78350F;'>🔔 Lançar Notificação no Pedido</div>"
                        "<div style='font-size:0.74rem; color:#92400E;'>Dispare alertas diretos para a equipe ou conferente</div>"
                        "</div>",
                        unsafe_allow_html=True
                    )
                    opcoes_notif = {
                        f"Pedido {r['Nº Pedido']} — {r['Cliente']}": idx
                        for idx, r in df_exibir_plan.iterrows()
                    }
                    df_users_nt = carregar_usuarios_sistema()
                    df_users_ativos_nt = df_users_nt[df_users_nt["ativo"].apply(limpar_texto) == "SIM"]
                    opcoes_destino_nt = {"👥 TODOS OS USUÁRIOS": "TODOS"}
                    for _, u_nt in df_users_ativos_nt.iterrows():
                        opcoes_destino_nt[f"👤 {limpar_texto(u_nt['nome'])} ({limpar_texto(u_nt['login'])})"] = limpar_texto(u_nt["login"])

                    if opcoes_notif:
                        with st.form("form_lancar_notif", clear_on_submit=True, border=False):
                            nt_c1, nt_c2 = st.columns(2)
                            sel_nt_ped = nt_c1.selectbox("Pedido:", list(opcoes_notif.keys()))
                            sel_nt_dest = nt_c2.selectbox("Para quem?", list(opcoes_destino_nt.keys()))
                            nt_m1, nt_m2 = st.columns((2.3, 1.0), vertical_alignment="bottom")
                            txt_nova_notif = nt_m1.text_input("Mensagem:", placeholder="Ex: PRIORIDADE DE CARREGAMENTO...")
                            btn_enviar_notif = nt_m2.form_submit_button("🔔 Notificar", type="primary", use_container_width=True)

                            if btn_enviar_notif:
                                if txt_nova_notif.strip():
                                    idx_nt_alvo = opcoes_notif[sel_nt_ped]
                                    dest_codigo = opcoes_destino_nt[sel_nt_dest]
                                    df_plan["Notificação"] = df_plan["Notificação"].fillna("").astype(object)
                                    nova_msg_nt = f"[PARA: {dest_codigo}] {txt_nova_notif.strip().upper()} (DE: {st.session_state.nome_usuario})"
                                    atual_nt = str(df_plan.at[idx_nt_alvo, "Notificação"]).strip()
                                    if atual_nt and atual_nt.lower() not in ("nan", "none", "null"):
                                        df_plan.at[idx_nt_alvo, "Notificação"] = f"{atual_nt} || {nova_msg_nt}"
                                    else:
                                        df_plan.at[idx_nt_alvo, "Notificação"] = nova_msg_nt
                                    salvar_dados(df_plan[COLUNAS_PLANEJAMENTO], "planejamento")
                                    st.toast("🔔 Notificação enviada com sucesso!", icon="🔔")
                                    st.rerun()
                                else:
                                    st.error("⚠️ Digite a mensagem da notificação antes de salvar.")
    with sub_calc:
        st.markdown("""<style>
            div[data-testid="stExpander"]:has(div[data-testid="stElementContainer"] .calc-frete-banner) { background: linear-gradient(180deg, #F4F7F4 0%, #EAECE7 100%) !important; border: 1.5px solid #2E7D32 !important; border-radius: 14px !important; box-shadow: 0 4px 14px rgba(20, 26, 22, 0.06) !important; }
            div.stButton > button[key="btn_undo_parada_fr"], div[class*="st-key-btn_undo_parada_fr"] button { background-color: #FEF3C7 !important; border: 1px solid #D97706 !important; color: #92400E !important; }
            div[class*="st-key-btn_undo_parada_fr"] button p { color: #92400E !important; font-weight: 700 !important; }
            div[class*="st-key-btn_limpar_parada_fr"] button { background-color: #FEE2E2 !important; border: 1px solid #DC2626 !important; color: #991B1B !important; }
            div[class*="st-key-btn_limpar_parada_fr"] button p { color: #991B1B !important; font-weight: 700 !important; }
            </style><div class="calc-frete-banner" style="background:linear-gradient(90deg, #042F2E 0%, #115E59 100%); border:1px solid #0F766E; border-left:6px solid #2DD4BF; border-radius:10px; padding:11px 16px; margin-bottom:10px; display:flex; align-items:center; justify-content:space-between;"><div><div style="color:#5EEAD4; font-size:0.72rem; font-weight:800; letter-spacing:0.06em; text-transform:uppercase;">🧮 Simulador Logístico de Roteiros</div><div style="color:#FFFFFF; font-size:0.86rem; font-weight:600; margin-top:2px;">Rota direta pela Tabela Oficial com paradas, cobra a rota mais longa + R$ 1.000,00 por parada acima de 100 km.</div></div></div>""", unsafe_allow_html=True)

        @st.cache_data(ttl=43200, show_spinner=False)
        def carregar_tabela_frete_oficial():
            df_tf = conn.read(worksheet="tabela frete", ttl=0).dropna(how="all").fillna("")
            if df_tf is None or df_tf.empty:
                return {}, list()
            c_fil = next((c for c in df_tf.columns if "FILIAL" in limpar_texto(c)), None)
            c_uf = next((c for c in df_tf.columns if limpar_texto(c) in ("ESTADO", "UF")), None)
            c_cid = next((c for c in df_tf.columns if "CIDADE" in limpar_texto(c) or "MUNICIPIO" in limpar_texto(c)), None)
            c_km = next((c for c in df_tf.columns if "DISTANCIA" in limpar_texto(c)), None)
            c_fc = next((c for c in df_tf.columns if "CARRETA" in limpar_texto(c) and "KM" not in limpar_texto(c)), None)
            c_ft = next((c for c in df_tf.columns if "TRUCK" in limpar_texto(c) and "KM" not in limpar_texto(c)), None)
            mapa_tf, filiais_set = {}, set()
            if c_fil and c_cid and (c_fc or c_ft):
                for _, rt in df_tf.iterrows():
                    fil_n = str(rt[c_fil]).strip()
                    fil_k, cid_k = limpar_texto(fil_n), limpar_texto(rt[c_cid])
                    uf_k = limpar_texto(rt[c_uf]) if c_uf else ""
                    if not fil_k or not cid_k:
                        continue
                    filiais_set.add(fil_n)
                    dest_lbl = f"{cid_k}/{uf_k}" if uf_k else cid_k
                    km_v = converter_moeda_para_float(rt[c_km]) if c_km else 0.0
                    fc_v = converter_moeda_para_float(rt[c_fc]) if c_fc else 0.0
                    ft_v = converter_moeda_para_float(rt[c_ft]) if c_ft else 0.0
                    mapa_tf[(fil_k, dest_lbl)] = {
                        "km": km_v, "frete_carreta": fc_v, "frete_truck": ft_v,
                        "r_km_carreta": round(fc_v / km_v, 2) if km_v > 0 else 0.0,
                        "r_km_truck": round(ft_v / km_v, 2) if km_v > 0 else 0.0
                    }
            return mapa_tf, sorted(list(filiais_set))
        @st.cache_data(ttl=86400, show_spinner=False)
        def obter_coord_cidade_br(cidade_uf):
            try:
                partes = [p.strip() for p in str(cidade_uf).split("/") if p.strip()]
                if not partes:
                    return None
                cid, *resto = partes
                uf = next(iter(resto), "")
                q = f"{cid}, {uf}, Brasil" if uf else f"{cid}, Brasil"
                url_nom = "https://nominatim." + "openstreetmap.org/search"
                resp = requests.get(url_nom, params={"q": q, "format": "json", "limit": 1, "countrycodes": "br"}, headers={"User-Agent": "WMS-Grano-Logistica/2.0"}, timeout=6)
                primeiro = next(iter(resp.json()), None)
                if isinstance(primeiro, dict) and "lat" in primeiro and "lon" in primeiro:
                    return float(primeiro["lat"]), float(primeiro["lon"])
            except Exception:
                pass
            return None

        @st.cache_data(ttl=86400, show_spinner=False)
        def calcular_km_rodovia_cidades(cidade_origem, cidade_destino):
            if limpar_texto(cidade_origem) == limpar_texto(cidade_destino):
                return 0.0
            c1, c2 = obter_coord_cidade_br(cidade_origem), obter_coord_cidade_br(cidade_destino)
            if not c1 or not c2:
                return 0.0
            try:
                lat1, lon1 = c1
                lat2, lon2 = c2
                url_osrm = "http://router." + f"project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}"
                resp = requests.get(url_osrm, params={"overview": "false"}, timeout=6)
                dados = resp.json()
                rota_p = next(iter(dados.get("routes") or list()), None)
                if dados.get("code") == "Ok" and isinstance(rota_p, dict):
                    return round(float(rota_p.get("distance", 0.0)) / 1000.0, 1)
            except Exception:
                pass
            return 0.0

        try:
            mapa_frete_of, lista_filiais_of = carregar_tabela_frete_oficial()
        except Exception as e_tf:
            mapa_frete_of, lista_filiais_of = {}, list()
            st.error(f"Erro ao ler aba 'tabela frete': {e_tf}")

        if not mapa_frete_of:
            st.warning("⚠️ Nenhuma rota encontrada na aba `'tabela frete'`.")
        else:
            if "roteiro_frete_paradas" not in st.session_state:
                st.session_state.roteiro_frete_paradas = list()
            filiais_tags = [f"🏭 {f}" for f in lista_filiais_of]
            opcoes_pontos_fr = filiais_tags + sorted(list({dest for (_, dest) in mapa_frete_of.keys()}))
            sede_para_filial = {"ESTEIO/RS": "FRIOZEM", "SAPUCAIA DO SUL/RS": "FRIOZEM", "SERAFINA CORREA/RS": "FABRICA", "COLOMBO/PR": "COLOMBO", "ITUPEVA/SP": "BRASFRIGO"}
            filial_para_sede = {"FRIOZEM": "ESTEIO/RS", "FABRICA": "SERAFINA CORREA/RS", "COLOMBO": "COLOMBO/PR", "BRASFRIGO": "ITUPEVA/SP"}

            def _resolver_filial_e_cidade(ponto_str):
                if ponto_str.startswith("🏭 "):
                    fn = limpar_texto(ponto_str.replace("🏭 ", "", 1))
                    return fn, filial_para_sede.get(fn, "")
                cid_l = limpar_texto(ponto_str)
                return sede_para_filial.get(cid_l, ""), cid_l

            def _consultar_rota_direta_tabela(origem_str, destino_str, eh_carreta_flag, fil_fallback):
                eh_orig_f = origem_str.startswith("🏭 ")
                eh_dest_f = destino_str.startswith("🏭 ")
                fil_o, cid_o = _resolver_filial_e_cidade(origem_str)
                fil_d, cid_d = _resolver_filial_e_cidade(destino_str)
                fil_use = fil_o or fil_fallback

                if eh_orig_f and not eh_dest_f and (fil_o, cid_d) in mapa_frete_of:
                    d = mapa_frete_of[(fil_o, cid_d)]
                    return d["km"], (d["frete_carreta"] if eh_carreta_flag else d["frete_truck"]), "Tabela Oficial"
                if not eh_orig_f and eh_dest_f and (fil_d, cid_o) in mapa_frete_of:
                    d = mapa_frete_of[(fil_d, cid_o)]
                    return d["km"], (d["frete_carreta"] if eh_carreta_flag else d["frete_truck"]), "Tabela Oficial"
                if fil_use and cid_d and (fil_use, cid_d) in mapa_frete_of:
                    d = mapa_frete_of[(fil_use, cid_d)]
                    return d["km"], (d["frete_carreta"] if eh_carreta_flag else d["frete_truck"]), "Tabela Oficial"

                orig_g = cid_o or origem_str.replace("🏭 ", "")
                dest_g = cid_d or destino_str.replace("🏭 ", "")
                km_calc = calcular_km_rodovia_cidades(orig_g, dest_g)
                info_d = mapa_frete_of.get((fil_use, dest_g)) or next((v for (_, c), v in mapa_frete_of.items() if c == dest_g), None)
                r_km_u = (info_d["r_km_carreta"] if eh_carreta_flag else info_d["r_km_truck"]) if info_d else (10.23 if eh_carreta_flag else 8.18)
                return km_calc, round(km_calc * r_km_u, 2), f"Estimado (R$ {r_km_u:.2f}/km)"

            with st.container(border=True):
                cf1, cf2, cf3, cf4, cf5 = st.columns((1.5, 1.2, 1.8, 0.9, 0.9), vertical_alignment="bottom")
                ponto_saida_fr = cf1.selectbox("🚩 Ponto de Saída (1ª Origem):", options=opcoes_pontos_fr, index=0, key="calc_fr_saida")
                veic_calc_fr = cf2.selectbox("🚛 Tipo de Veículo:", options=["CARRETA", "TRUCK / BI-TRUCK"], key="calc_fr_veic")
                prox_parada_fr = cf3.selectbox("📍 Próxima Parada (Coleta / Entrega):", options=opcoes_pontos_fr, key="calc_fr_prox")
                if cf4.button("➕ Adicionar", type="primary", use_container_width=True, key="btn_add_parada_fr"):
                    st.session_state.roteiro_frete_paradas.append(prox_parada_fr)
                    st.rerun()
                if cf5.button("🔄 Tabela", use_container_width=True, key="btn_reload_tab_frete", help="Recarregar valores da aba tabela frete"):
                    carregar_tabela_frete_oficial.clear()
                    st.rerun()
            if st.session_state.roteiro_frete_paradas:
                paradas_atuais = st.session_state.roteiro_frete_paradas
                eh_carreta = (veic_calc_fr == "CARRETA")
                filial_base, cid_saida_geo = _resolver_filial_e_cidade(ponto_saida_fr)
                if not filial_base and lista_filiais_of:
                    filial_base = limpar_texto(next(iter(lista_filiais_of), ""))
                orig_geo_base = cid_saida_geo or ponto_saida_fr.replace("🏭 ", "")

                rotas_candidatas = list()
                for idx_p_c, p_cand in enumerate(paradas_atuais):
                    km_c, val_c, reg_c = _consultar_rota_direta_tabela(ponto_saida_fr, p_cand, eh_carreta, filial_base)
                    rotas_candidatas.append({"idx": idx_p_c, "ponto": p_cand, "km": km_c, "valor": val_c, "regra": reg_c})

                rota_mais_longa = max(rotas_candidatas, key=lambda x: (x["valor"], x["km"], x["idx"]))
                destino_principal = rota_mais_longa["ponto"]
                idx_principal = rota_mais_longa["idx"]
                km_rota_base = rota_mais_longa["km"]
                valor_rota_base = rota_mais_longa["valor"]
                _, cid_dest_prin = _resolver_filial_e_cidade(destino_principal)
                dest_geo_prin = cid_dest_prin or destino_principal.replace("🏭 ", "")

                linhas_trechos = list()
                linhas_trechos.append({
                    "Etapa": "Rota Principal",
                    "De (Saída/Parada)": ponto_saida_fr,
                    "Para (Parada/Destino)": destino_principal,
                    "Regra Aplicada": f"{rota_mais_longa['regra']} (Mais Longa)",
                    "KM / Desvio": round(km_rota_base, 1),
                    "Valor (R$)": round(valor_rota_base, 2)
                })

                seq_extra = 0
                for idx_par, parada_extra in enumerate(paradas_atuais):
                    if idx_par == idx_principal:
                        continue
                    seq_extra += 1
                    _, cid_par_ex = _resolver_filial_e_cidade(parada_extra)
                    par_geo_ex = cid_par_ex or parada_extra.replace("🏭 ", "")

                    km_orig_par = calcular_km_rodovia_cidades(orig_geo_base, par_geo_ex)
                    km_par_dest = calcular_km_rodovia_cidades(par_geo_ex, dest_geo_prin)
                    km_direto_ref = km_rota_base if km_rota_base > 0 else calcular_km_rodovia_cidades(orig_geo_base, dest_geo_prin)
                    desvio_km = round(max(0.0, (km_orig_par + km_par_dest) - km_direto_ref), 1)

                    if desvio_km > 100.0:
                        adicional_par = 1000.0
                        regra_par = "Adicional > 100 km (+R$ 1.000)"
                    else:
                        adicional_par = 0.0
                        regra_par = "Isento (Dentro de 100 km)"

                    linhas_trechos.append({
                        "Etapa": f"Parada {seq_extra}",
                        "De (Saída/Parada)": ponto_saida_fr,
                        "Para (Parada/Destino)": parada_extra,
                        "Regra Aplicada": regra_par,
                        "KM / Desvio": desvio_km,
                        "Valor (R$)": adicional_par
                    })
                nos_rota_html = f"<div style='display:inline-flex; align-items:center; gap:6px; background:#141A16; color:#FFFFFF; padding:6px 13px; border-radius:20px; font-size:0.78rem; font-weight:700; border:1.5px solid #4CAF50;'><span style='color:#81C784;'>🚩 SAÍDA</span><span>{ponto_saida_fr.replace('🏭 ', '')}</span></div>"
                for idx_no, p_no in enumerate(paradas_atuais, start=1):
                    eh_prin_no = (idx_no - 1 == idx_principal)
                    bg_no, bd_no, cor_tag, cor_txt, tag_no = ("#E0F2FE", "#0284C7", "#0369A1", "#0C4A6E", "🏁 ROTA BASE (MAIS LONGA)") if eh_prin_no else ("#FEF3C7", "#D97706", "#B45309", "#78350F", f"📍 PARADA {idx_no}")
                    nos_rota_html += f"<span style='color:#2E7D32; font-weight:900; font-size:0.95rem;'>➔</span><div style='display:inline-flex; align-items:center; gap:6px; background:{bg_no}; color:{cor_txt}; padding:6px 13px; border-radius:20px; font-size:0.78rem; font-weight:700; border:1.5px solid {bd_no};'><span style='color:{cor_tag};'>{tag_no}</span><span>{p_no.replace('🏭 ', '')}</span></div>"
                st.markdown(f"<div style='background:#FFFFFF; border:1px solid #C8D6C9; border-radius:12px; padding:10px 14px; margin:8px 0 10px 0; display:flex; flex-wrap:wrap; align-items:center; gap:8px;'>{nos_rota_html}</div>", unsafe_allow_html=True)

                st.caption("✏️ **Detalhamento Editável:** Rota base pelo destino mais longo + R$ 1.000,00 por parada com desvio acima de 100 km:")
                df_trechos_edit = st.data_editor(
                    pd.DataFrame(linhas_trechos),
                    key="editor_trechos_frete", use_container_width=True, hide_index=True,
                    disabled=["Etapa", "De (Saída/Parada)", "Para (Parada/Destino)", "Regra Aplicada"],
                    column_config={
                        "Etapa": st.column_config.TextColumn("Etapa", width="small"),
                        "De (Saída/Parada)": st.column_config.TextColumn("🚩 Origem", width="medium"),
                        "Para (Parada/Destino)": st.column_config.TextColumn("📍 Destino / Parada", width="medium"),
                        "Regra Aplicada": st.column_config.TextColumn("⚙️ Regra Aplicada", width="medium"),
                        "KM / Desvio": st.column_config.NumberColumn("🛣️ KM / Desvio", min_value=0.0, step=1.0, format="%.1f km"),
                        "Valor (R$)": st.column_config.NumberColumn("💰 Valor (R$)", min_value=0.0, step=50.0, format="R$ %.2f"),
                    }
                )

                for idx_ed, row_ed_t in df_trechos_edit.iterrows():
                    if str(row_ed_t["Etapa"]).startswith("Parada ") and row_ed_t["KM / Desvio"] != linhas_trechos[idx_ed]["KM / Desvio"] and row_ed_t["Valor (R$)"] == linhas_trechos[idx_ed]["Valor (R$)"]:
                        df_trechos_edit.at[idx_ed, "Valor (R$)"] = 1000.0 if float(row_ed_t["KM / Desvio"]) > 100.0 else 0.0

                total_frete_rota = float(pd.to_numeric(df_trechos_edit["Valor (R$)"], errors="coerce").fillna(0.0).sum())
                total_km_rota = float(pd.to_numeric(df_trechos_edit["KM / Desvio"], errors="coerce").fillna(0.0).sum())
                tot_fr_fmt = f"R$ {total_frete_rota:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

                c_kpi_f1, c_kpi_f2, c_kpi_f3, c_btns_fr = st.columns((1.6, 1.2, 1.0, 1.5), vertical_alignment="center")
                c_kpi_f1.markdown(f"<div style='background:linear-gradient(135deg, #1B4332 0%, #081C15 100%); border:1.5px solid #40916C; border-left:6px solid #74C69D; border-radius:12px; padding:10px 16px; box-shadow:0 3px 10px rgba(0,0,0,0.1);'><div style='font-size:0.72rem; text-transform:uppercase; letter-spacing:0.05em; color:#B7E4C7; font-weight:800;'>💰 Frete Total Estimado</div><div style='font-size:1.45rem; font-weight:800; color:#FFFFFF; margin-top:2px;'>{tot_fr_fmt}</div></div>", unsafe_allow_html=True)
                c_kpi_f2.markdown(f"<div style='background:#E0F2FE; border:1.5px solid #38BDF8; border-left:5px solid #0284C7; border-radius:12px; padding:10px 14px;'><div style='font-size:0.72rem; text-transform:uppercase; color:#0369A1; font-weight:800;'>🛣️ KM Base + Desvios</div><div style='font-size:1.35rem; font-weight:800; color:#0C4A6E; margin-top:2px;'>{int(round(total_km_rota))} km</div></div>", unsafe_allow_html=True)
                c_kpi_f3.markdown(f"<div style='background:#FEF3C7; border:1.5px solid #FBBF24; border-left:5px solid #D97706; border-radius:12px; padding:10px 14px;'><div style='font-size:0.72rem; text-transform:uppercase; color:#B45309; font-weight:800;'>📍 Destinos</div><div style='font-size:1.35rem; font-weight:800; color:#78350F; margin-top:2px;'>{len(paradas_atuais)}</div></div>", unsafe_allow_html=True)
                with c_btns_fr:
                    cb_u1, cb_u2 = st.columns(2)
                    if cb_u1.button("↩️ Desfazer", use_container_width=True, key="btn_undo_parada_fr"):
                        st.session_state.roteiro_frete_paradas.pop()
                        st.rerun()
                    if cb_u2.button("🗑️ Limpar", use_container_width=True, key="btn_limpar_parada_fr"):
                        st.session_state.roteiro_frete_paradas = list()
                        st.rerun()

                if "opcoes_rapidas" in locals() and opcoes_rapidas and total_frete_rota > 0:
                    with st.container(border=True):
                        st.markdown("<div style='font-size:0.74rem; font-weight:800; text-transform:uppercase; letter-spacing:0.05em; color:#0C4A6E; margin-bottom:4px;'>💾 Aplicar Resultado da Simulação no Planejamento</div>", unsafe_allow_html=True)
                        ca_p1, ca_p2, _ = st.columns((2.2, 1.0, 2.2), vertical_alignment="bottom")
                        ped_aplicar_fr = ca_p1.selectbox("📌 Vincular e gravar este frete no pedido:", list(opcoes_rapidas.keys()), key="sel_aplicar_frete_ped")
                        if ca_p2.button("✅ Aplicar Frete", type="primary", use_container_width=True, key="btn_gravar_frete_ped"):
                            idx_fr_alvo = opcoes_rapidas[ped_aplicar_fr]
                            df_plan["Valor de Frete"] = df_plan["Valor de Frete"].astype(object)
                            df_plan["Veículo compartilhado"] = df_plan["Veículo compartilhado"].astype(object)
                            df_plan.at[idx_fr_alvo, "Valor de Frete"] = formatar_moeda_br_str(f"{total_frete_rota:.2f}")
                            if len(paradas_atuais) > 1:
                                df_plan.at[idx_fr_alvo, "Veículo compartilhado"] = "SIM"
                            salvar_dados(df_plan[COLUNAS_PLANEJAMENTO], "planejamento")
                            st.toast(f"💰 Frete {tot_fr_fmt} gravado no pedido {df_plan.at[idx_fr_alvo, 'Nº Pedido']}!", icon="💰")
                            st.rerun()
            else:
                st.info("Selecione o **Ponto de Saída**, o **Tipo de Veículo** e clique em **➕ Adicionar** para montar as paradas do roteiro.")                        

    with sub_inc:
        st.markdown(
            """
            <div style="background:linear-gradient(90deg, #0C4A6E 0%, #0369A1 100%); border:1px solid #0284C7; border-left:6px solid #38BDF8; border-radius:10px; padding:11px 16px; margin-bottom:12px;">
                <div style="color:#BAE6FD; font-size:0.72rem; font-weight:800; letter-spacing:0.06em; text-transform:uppercase;">➕ Cadastro Manual de Programação</div>
                <div style="color:#FFFFFF; font-size:0.86rem; font-weight:600; margin-top:2px;">Consulte o Lead Time e o frete de referência antes de preencher os dados da nova programação.</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.container(border=True):
            st.markdown("<div style='font-size:0.8rem; font-weight:700; color:#1B5E20; margin-bottom:6px;'>🔍 Consulta Rápida de Lead Time e Frete Tabela</div>", unsafe_allow_html=True)
            q_c1, q_c2, q_c3 = st.columns((0.8, 1.8, 1.4))
            q_uf = q_c1.text_input("UF p/ Consulta:", placeholder="Ex: RS", key="q_lt_uf")
            q_cid = q_c2.text_input("Cidade p/ Consulta:", placeholder="Ex: PORTO ALEGRE", key="q_lt_cid")
            q_ent = q_c3.text_input("Data Entrega Prevista:", placeholder="DD/MM/AAAA", key="q_lt_ent")

            if q_uf.strip() and q_cid.strip():
                mapa_lt_q = obter_mapa_lead_time()
                feriados_q = obter_feriados_sistema()
                lt_q = mapa_lt_q.get((limpar_texto(q_uf), limpar_texto(q_cid)))
                if lt_q is not None:
                    lt_tot_q, dias_rota_q, km_q, fc_q, ft_q = calcular_dias_rota_efetivos(lt_q)
                    km_txt_q = f"{int(round(km_q))} km" if km_q is not None else "—"
                    ft_str_q = f"R$ {ft_q:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if ft_q else "—"
                    fc_str_q = f"R$ {fc_q:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if fc_q else "—"

                    dt_q_parsed = pd.to_datetime(q_ent.strip(), dayfirst=True, errors="coerce") if q_ent.strip() else pd.NaT
                    dt_sug_q_str = subtrair_dias_uteis(dt_q_parsed, dias_rota_q, feriados_q).strftime("%d/%m/%Y") if pd.notna(dt_q_parsed) else "Informe a entrega"

                    kq1, kq2, kq3, kq4 = st.columns(4)
                    kq1.markdown(
                        f"<div style='background:#FAF8F5; border:1px solid rgba(27,94,32,0.3); border-left:4px solid #1B5E20; border-radius:10px; padding:8px 12px;'>"
                        f"<div style='font-size:0.68rem; text-transform:uppercase; color:#5A635C; font-weight:700;'>⏱️ Lead Time / Rota</div>"
                        f"<div style='font-size:1.05rem; font-weight:800; color:#141A16; margin-top:2px;'>{lt_tot_q}d ({dias_rota_q}d • {km_txt_q})</div></div>",
                        unsafe_allow_html=True
                    )
                    kq2.markdown(
                        f"<div style='background:#FAF8F5; border:1px solid rgba(27,94,32,0.3); border-left:4px solid #2E7D32; border-radius:10px; padding:8px 12px;'>"
                        f"<div style='font-size:0.68rem; text-transform:uppercase; color:#5A635C; font-weight:700;'>🚚 Frete Truck</div>"
                        f"<div style='font-size:1.05rem; font-weight:800; color:#141A16; margin-top:2px;'>{ft_str_q}</div></div>",
                        unsafe_allow_html=True
                    )
                    kq3.markdown(
                        f"<div style='background:#FAF8F5; border:1px solid rgba(27,94,32,0.3); border-left:4px solid #2E7D32; border-radius:10px; padding:8px 12px;'>"
                        f"<div style='font-size:0.68rem; text-transform:uppercase; color:#5A635C; font-weight:700;'>🚛 Frete Carreta</div>"
                        f"<div style='font-size:1.05rem; font-weight:800; color:#141A16; margin-top:2px;'>{fc_str_q}</div></div>",
                        unsafe_allow_html=True
                    )
                    kq4.markdown(
                        f"<div style='background:linear-gradient(135deg, #1B4332 0%, #081C15 100%); border:1px solid #40916C; border-left:5px solid #74C69D; border-radius:10px; padding:8px 12px;'>"
                        f"<div style='font-size:0.68rem; text-transform:uppercase; color:#B7E4C7; font-weight:800;'>🎯 Sugestão Carreg.</div>"
                        f"<div style='font-size:1.05rem; font-weight:800; color:#FFFFFF; margin-top:2px;'>{dt_sug_q_str}</div></div>",
                        unsafe_allow_html=True
                    )
                else:
                    st.warning(f"⚠️ Cidade **{limpar_texto(q_cid)}/{limpar_texto(q_uf)}** não encontrada na aba `lead time`.")

        with st.form("form_novo_planejamento", clear_on_submit=True):
            st.markdown("<div style='font-size:0.82rem; font-weight:800; color:#141A16; border-bottom:1px solid rgba(27,94,32,0.2); padding-bottom:4px; margin-bottom:8px;'>📦 1. Dados da Programação e Datas</div>", unsafe_allow_html=True)
            r1c1, r1c2, r1c3, r1c4 = st.columns(4)
            in_data = r1c1.text_input("Data Carregamento (DD/MM/AAAA):", placeholder="Ex: 18/11/2026")
            in_hora = r1c2.text_input("Hora:", placeholder="Ex: 08:30")
            in_pedido = r1c3.text_input("Nº Pedido (ID da Carga)*:", placeholder="Ex: 106915")
            in_ordem = r1c4.text_input("Ordem de Carregamento:", placeholder="Ex: OC-450")

            r2c1, r2c2, r2c3 = st.columns((1.5, 1.2, 1.3))
            LOCAIS_CARREGAMENTO = ["A DEFINIR", "MATRIZ", "FRIOSUL", "COLOMBO", "SAPUCAIA", "SUPERFRIO", "SERBOM", "BRASFRIGO", "FRIOZEM RECIFE"]
            in_local = r2c1.selectbox("Local de Carregamento:", LOCAIS_CARREGAMENTO, index=0, accept_new_options=True)            
            in_data_ent = r2c2.text_input("Data da entrega (DD/MM/AAAA):", placeholder="Ex: 20/11/2026")
            in_status = r2c3.selectbox("Status Inicial:", STATUS_PLANEJAMENTO)

            st.markdown("<div style='font-size:0.82rem; font-weight:800; color:#141A16; border-bottom:1px solid rgba(27,94,32,0.2); padding-bottom:4px; margin:12px 0 8px 0;'>🏢 2. Cliente, Destino e Modalidade</div>", unsafe_allow_html=True)
            r3c1, r3c2, r3c3, r3c4 = st.columns((2.0, 1.2, 0.7, 1.5))
            in_cliente = r3c1.text_input("Cliente:", placeholder="Nome do cliente")
            in_val_ped = r3c2.text_input("Valor Pedido (R$):", placeholder="Ex: 15.800,00")
            in_uf = r3c3.text_input("UF:", placeholder="Ex: RS")
            in_cidade = r3c4.text_input("Cidade:", placeholder="Ex: Porto Alegre")

            st.markdown("<div style='font-size:0.82rem; font-weight:800; color:#141A16; border-bottom:1px solid rgba(27,94,32,0.2); padding-bottom:4px; margin:12px 0 8px 0;'>🚛 3. Transporte, Frete e Observações</div>", unsafe_allow_html=True)
            r4c1, r4c2, r4c3, r4c4 = st.columns(4)
            in_transp = r4c1.selectbox("Transportadora:", ["A CONTRATAR"], index=0, accept_new_options=True)
            in_placa = r4c2.text_input("Placa do veículo:", placeholder="Ex: ABC1D23")
            in_tipo_veic = r4c3.text_input("Tipo de Veículo:", placeholder="Ex: Carreta / Truck")
            in_val_frete = r4c4.text_input("Valor de Frete (R$):", placeholder="Ex: 3.200,00")

            r5c1, r5c2, r5c3 = st.columns((1.0, 1.0, 2.5))
            in_cif_fob = r5c1.selectbox("CIF/FOB:", ["CIF", "FOB", "OUTRO"])
            in_compart = r5c2.selectbox("Veículo compartilhado:", ["NÃO", "SIM"])
            in_obs = r5c3.text_input("Observação:", placeholder="Observações gerais do agendamento...")

            salvar_novo_plan = st.form_submit_button("➕ Incluir Pedido na Programação", type="primary", use_container_width=True)

            if salvar_novo_plan:
                ped_limpo = limpar_texto(in_pedido)
                if not ped_limpo:
                    st.error("⚠️ O campo **Nº Pedido** é obrigatório!")
                elif ped_limpo in df_plan["Nº Pedido"].values:
                    st.error(f"🚫 O pedido **'{ped_limpo}'** já está cadastrado na agenda! Use a opção de editar abaixo.")
                else:
                    frete_final_manual = formatar_moeda_br_str(in_val_frete)
                    if not frete_final_manual and in_uf.strip() and in_cidade.strip() and in_tipo_veic.strip():
                        lt_m = obter_mapa_lead_time().get((limpar_texto(in_uf), limpar_texto(in_cidade)))
                        if lt_m is not None:
                            _, _, _, fc_m, ft_m = calcular_dias_rota_efetivos(lt_m)
                            v_norm = limpar_texto(in_tipo_veic)
                            val_m = fc_m if "CARRETA" in v_norm else (ft_m if ("TRUCK" in v_norm or "BITRUCK" in v_norm or "BI-TRUCK" in v_norm) else None)
                            if val_m and val_m > 0:
                                frete_final_manual = f"R$ {val_m:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") 
                            
                    nova_linha_plan = pd.DataFrame([{
                        "Data": formatar_data_br_str(in_data),
                        "Hora": formatar_hora_br_str(in_hora),
                        "Local de Carregamento": in_local.strip(),
                        "Ordem de Carregamento": limpar_texto(in_ordem),
                        "Nº Pedido": ped_limpo,
                        "Valor Pedido": formatar_moeda_br_str(in_val_ped),
                        "Cliente": in_cliente.strip(),
                        "Transportadora": in_transp.strip(),
                        "Placa do veículo": limpar_texto(in_placa),
                        "Tipo de Veículo": in_tipo_veic.strip(),
                        "Valor de Frete": frete_final_manual,
                        "UF": limpar_texto(in_uf),
                        "Cidade": in_cidade.strip(),
                        "CIF/FOB": in_cif_fob,
                        "Veículo compartilhado": in_compart,
                        "Data da entrega": formatar_data_br_str(in_data_ent),
                        "Observação": in_obs.strip(),
                        "Status": in_status,
                        "Notificação": "",
                        "Nota Fiscal": ""
                    }])
                    df_plan_atualizado = pd.concat([df_plan, nova_linha_plan], ignore_index=True)
                    salvar_dados(df_plan_atualizado[COLUNAS_PLANEJAMENTO], "planejamento")
                    st.success(f"✅ Pedido **'{ped_limpo}'** adicionado ao planejamento!")
                    st.rerun()
                    
    with sub_ed:
        st.markdown(
            """
            <div style="background:linear-gradient(90deg, #272014 0%, #3B2F18 100%); border:1px solid #B45309; border-left:6px solid #F59E0B; border-radius:10px; padding:11px 16px; margin-bottom:12px;">
                <div style="color:#FDE68A; font-size:0.72rem; font-weight:800; letter-spacing:0.06em; text-transform:uppercase;">✏️ Manutenção & Ajuste de Programação</div>
                <div style="color:#FFFFFF; font-size:0.86rem; font-weight:600; margin-top:2px;">Selecione o pedido na lista abaixo para alterar horários, transportadora, frete, status ou excluir o registro.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if not df_plan.empty:
            opcoes_plan = {
                f"Pedido: {r['Nº Pedido']} | Cliente: {r['Cliente']} | Data: {r['Data']} {r['Hora']} | Status: {r['Status']}": idx
                for idx, r in df_plan.iterrows()
            }
            sel_label = st.selectbox("📌 Selecione o agendamento para editar:", list(opcoes_plan.keys()), key="sel_edit_plan")
            idx_plan = opcoes_plan[sel_label]
            row_ed = df_plan.loc[idx_plan]

            with st.form("form_editar_planejamento"):
                st.markdown("<div style='font-size:0.82rem; font-weight:800; color:#141A16; border-bottom:1px solid rgba(27,94,32,0.2); padding-bottom:4px; margin-bottom:8px;'>📦 1. Dados da Programação e Datas</div>", unsafe_allow_html=True)
                e1c1, e1c2, e1c3, e1c4 = st.columns(4)
                ed_data = e1c1.text_input("Data:", value=str(row_ed["Data"]))
                ed_hora = e1c2.text_input("Hora:", value=str(row_ed["Hora"]))
                ed_pedido = e1c3.text_input("Nº Pedido:", value=str(row_ed["Nº Pedido"]))
                ed_ordem = e1c4.text_input("Ordem de Carregamento:", value=str(row_ed["Ordem de Carregamento"]))

                e2c1, e2c2, e2c3 = st.columns((1.5, 1.2, 1.3))
                LOCAIS_CARREGAMENTO = ["A DEFINIR", "MATRIZ", "FRIOSUL", "COLOMBO", "SAPUCAIA", "SUPERFRIO", "SERBOM", "BRASFRIGO", "FRIOZEM RECIFE"]
                loc_atual_ed = limpar_texto(row_ed["Local de Carregamento"])
                opcoes_loc_ed = LOCAIS_CARREGAMENTO if (not loc_atual_ed or loc_atual_ed in LOCAIS_CARREGAMENTO) else [loc_atual_ed] + LOCAIS_CARREGAMENTO
                idx_loc_ed = opcoes_loc_ed.index(loc_atual_ed) if loc_atual_ed in opcoes_loc_ed else 0
                ed_local = e2c1.selectbox("Local de Carregamento:", opcoes_loc_ed, index=idx_loc_ed, accept_new_options=True)                
                ed_data_ent = e2c2.text_input("Data da entrega:", value=str(row_ed["Data da entrega"]))
                idx_st = STATUS_PLANEJAMENTO.index(row_ed["Status"]) if row_ed["Status"] in STATUS_PLANEJAMENTO else 0
                ed_status = e2c3.selectbox("Status:", STATUS_PLANEJAMENTO, index=idx_st)

                st.markdown("<div style='font-size:0.82rem; font-weight:800; color:#141A16; border-bottom:1px solid rgba(27,94,32,0.2); padding-bottom:4px; margin:12px 0 8px 0;'>🏢 2. Cliente, Destino e Modalidade</div>", unsafe_allow_html=True)
                e3c1, e3c2, e3c3, e3c4 = st.columns((2.0, 1.2, 0.7, 1.5))
                ed_cliente = e3c1.text_input("Cliente:", value=str(row_ed["Cliente"]))
                ed_val_ped = e3c2.text_input("Valor Pedido:", value=str(row_ed["Valor Pedido"]))
                ed_uf = e3c3.text_input("UF:", value=str(row_ed["UF"]))
                ed_cidade = e3c4.text_input("Cidade:", value=str(row_ed["Cidade"]))

                st.markdown("<div style='font-size:0.82rem; font-weight:800; color:#141A16; border-bottom:1px solid rgba(27,94,32,0.2); padding-bottom:4px; margin:12px 0 8px 0;'>🚛 3. Transporte, Frete e Observações</div>", unsafe_allow_html=True)
                e4c1, e4c2, e4c3, e4c4 = st.columns(4)
                tr_atual_ed = limpar_texto(row_ed["Transportadora"])
                opcoes_tr_ed = ["A CONTRATAR"] if (not tr_atual_ed or tr_atual_ed == "A CONTRATAR") else [tr_atual_ed, "A CONTRATAR"]
                ed_transp = e4c1.selectbox("Transportadora:", opcoes_tr_ed, index=0, accept_new_options=True)
                
                ed_placa = e4c2.text_input("Placa do veículo:", value=str(row_ed["Placa do veículo"]))
                ed_tipo_veic = e4c3.text_input("Tipo de Veículo:", value=str(row_ed["Tipo de Veículo"]))
                ed_val_frete = e4c4.text_input("Valor de Frete:", value=str(row_ed["Valor de Frete"]))

                e5c1, e5c2, e5c3 = st.columns((1.0, 1.0, 2.5))
                idx_cf = ["CIF", "FOB"].index(row_ed["CIF/FOB"]) if row_ed["CIF/FOB"] in ["CIF", "FOB"] else 0
                ed_cif_fob = e5c1.selectbox("CIF/FOB:", ["CIF", "FOB"], index=idx_cf)
                idx_cp = ["NÃO", "SIM"].index(row_ed["Veículo compartilhado"]) if row_ed["Veículo compartilhado"] in ["NÃO", "SIM"] else 0
                ed_compart = e5c2.selectbox("Veículo compartilhado:", ["NÃO", "SIM"], index=idx_cp)
                ed_obs = e5c3.text_input("Observação:", value=str(row_ed["Observação"]))

                st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
                if tem_permissao("🗑️ Excluir Cargas e Pedidos"):
                    col_b1, col_b2 = st.columns((3, 1.2))
                    btn_atualizar_plan = col_b1.form_submit_button("💾 Salvar Alterações", type="primary", use_container_width=True)
                    btn_excluir_plan = col_b2.form_submit_button("🗑️ Excluir este Pedido", use_container_width=True)
                else:
                    btn_atualizar_plan = st.form_submit_button("💾 Salvar Alterações", type="primary", use_container_width=True)
                    btn_excluir_plan = False

                if btn_atualizar_plan:
                    dados_editados = {
                        "Data": formatar_data_br_str(ed_data),
                        "Hora": formatar_hora_br_str(ed_hora),
                        "Local de Carregamento": ed_local.strip(),
                        "Ordem de Carregamento": limpar_texto(ed_ordem),
                        "Nº Pedido": limpar_texto(ed_pedido),
                        "Valor Pedido": formatar_moeda_br_str(ed_val_ped),
                        "Cliente": ed_cliente.strip(),
                        "Transportadora": ed_transp.strip(),
                        "Placa do veículo": limpar_texto(ed_placa),
                        "Tipo de Veículo": ed_tipo_veic.strip(),
                        "Valor de Frete": formatar_moeda_br_str(ed_val_frete),
                        "UF": limpar_texto(ed_uf),
                        "Cidade": ed_cidade.strip(),
                        "CIF/FOB": limpar_texto(ed_cif_fob),
                        "Veículo compartilhado": limpar_texto(ed_compart),
                        "Data da entrega": formatar_data_br_str(ed_data_ent),
                        "Observação": ed_obs.strip(),
                        "Status": ed_status
                    }
                    for col_nome, novo_valor in dados_editados.items():
                        df_plan[col_nome] = df_plan[col_nome].astype(object)
                        df_plan.at[idx_plan, col_nome] = novo_valor

                    salvar_dados(df_plan[COLUNAS_PLANEJAMENTO], "planejamento")
                    st.session_state.toast_global = f"Agendamento do pedido '{limpar_texto(ed_pedido)}' atualizado com sucesso!"
                    st.session_state.pop("sel_edit_plan", None)
                    st.rerun()

                if btn_excluir_plan:
                    df_plan_rest = df_plan.drop(idx_plan)
                    if df_plan_rest.empty:
                        df_plan_rest = pd.DataFrame(columns=COLUNAS_PLANEJAMENTO)
                    salvar_dados(df_plan_rest[COLUNAS_PLANEJAMENTO], "planejamento")
                    st.session_state.toast_global = "Agendamento removido da agenda com sucesso!"
                    st.rerun()
        else:
            st.info("Nenhum agendamento cadastrado na planilha ainda.")
    with sub_tr:
        st.markdown(
            """
            <div style="background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:6px solid #4CAF50; border-radius:12px; padding:12px 18px; margin-bottom:12px; box-shadow:0 4px 12px rgba(20,26,22,0.12);">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:1.08rem; font-weight:800; color:#FFFFFF;">🚚 Programação de Embarque — Espelho Transportadora</span>
                    <span style="background:rgba(76,175,80,0.22); color:#A5D6A7; border:1px solid rgba(76,175,80,0.45); font-size:0.65rem; font-weight:800; padding:2px 9px; border-radius:6px; text-transform:uppercase; letter-spacing:0.05em;">Uso Externo • Sem Valores</span>
                </div>
                <div style="font-size:0.77rem; color:#D1DDD4; margin-top:3px;">Visualização limpa com data, local, veículo, placa e pedidos para envio à transportadora (valores financeiros e observações internas ocultos).</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        df_tr_base = df_plan[df_plan["Nº Pedido"].astype(str).str.strip() != ""].copy()

        if df_tr_base.empty:
            st.info("Nenhum pedido programado disponível para exibir.")
        else:
            ft0, ft1, ft2, ft3 = st.columns((1.3, 1.4, 1.1, 1.2), gap="small")
            pedidos_tr_opcoes = sorted([str(p).strip() for p in df_tr_base["Nº Pedido"].dropna().unique().tolist() if str(p).strip() != ""])
            transp_opcoes = sorted([str(t).strip() for t in df_tr_base["Transportadora"].dropna().unique().tolist() if str(t).strip() != ""])
            datas_tr_opcoes = sorted(
                [str(d).strip() for d in df_tr_base["Data"].dropna().unique().tolist() if str(d).strip() != ""],
                key=lambda x: interpretar_data_br(x) or datetime.max.date()
            )
            locais_tr_opcoes = sorted([str(l).strip() for l in df_tr_base["Local de Carregamento"].dropna().unique().tolist() if str(l).strip() != ""])

            sel_tr_ped = ft0.multiselect("📦 Pedido:", options=pedidos_tr_opcoes, default=[], placeholder="Todos os pedidos...", key="filtro_espelho_ped")
            sel_tr_transp = ft1.multiselect("🚚 Transportadora:", options=transp_opcoes, default=[], placeholder="Todas as transportadoras...", key="filtro_espelho_transp")
            sel_tr_data = ft2.multiselect("📅 Data Carregamento:", options=datas_tr_opcoes, default=[], placeholder="Todas as datas...", key="filtro_espelho_data")
            sel_tr_local = ft3.multiselect("🏭 Local de Carregamento:", options=locais_tr_opcoes, default=[], placeholder="Todos os locais...", key="filtro_espelho_local")

            if sel_tr_ped:
                df_tr_base = df_tr_base[df_tr_base["Nº Pedido"].isin(sel_tr_ped)]
            if sel_tr_transp:
                df_tr_base = df_tr_base[df_tr_base["Transportadora"].isin(sel_tr_transp)]
            if sel_tr_data:
                df_tr_base = df_tr_base[df_tr_base["Data"].isin(sel_tr_data)]
            if sel_tr_local:
                df_tr_base = df_tr_base[df_tr_base["Local de Carregamento"].isin(sel_tr_local)]

            cols_espelho_tr = [
                "Data", "Hora", "Local de Carregamento", "Ordem de Carregamento",
                "Nº Pedido", "Cliente", "Transportadora", "Placa do veículo",
                "Tipo de Veículo", "UF", "Cidade", "Data da entrega", "Status"
            ]
            for c_chk_tr in cols_espelho_tr:
                if c_chk_tr not in df_tr_base.columns:
                    df_tr_base[c_chk_tr] = ""
            df_tr_limpo = df_tr_base[cols_espelho_tr].fillna("").copy()
            def _formatar_local_espelho(loc_raw):
                t = limpar_texto(loc_raw)
                if not t:
                    return "A DEFINIR"
                if "MATRIZ" in t or "SERAFINA" in t:
                    return "MATRIZ - SERAFINA CORRÊA/RS"
                if "FRIOSUL" in t or "FARROUPILHA" in t:
                    return "FRIOSUL - FARROUPILHA/RS"
                if "SAPUCAIA" in t:
                    return "FRIOZEM - SAPUCAIA DO SUL/RS"
                if "COLOMBO" in t:
                    return "FRIOZEM - COLOMBO/PR"
                if "BRASFRIGO" in t or "ITAJAI" in t:
                    return "BRASFRIGO - ITAJAÍ/SC"
                if "SUPERFRIO" in t or "SANTA RITA" in t:
                    return "SUPERFRIO - NOVA SANTA RITA/RS"
                if "SERBOM" in t:
                    return "SERBOM - SÃO PAULO/SP"
                return str(loc_raw).strip()

            df_tr_limpo["Local de Carregamento"] = df_tr_limpo["Local de Carregamento"].apply(_formatar_local_espelho)
            
            c_res_tr, c_dl_tr = st.columns((2.8, 1.2), vertical_alignment="center")
            c_res_tr.markdown(f"📦 **{len(df_tr_limpo)} programação(ões)** pronta(s) para apresentação (valores comerciais ocultos).")

            buf_tr_xlsx = io.BytesIO()
            with pd.ExcelWriter(buf_tr_xlsx, engine="openpyxl") as writer:
                df_tr_limpo.drop(columns=["Status"], errors="ignore").to_excel(writer, index=False, sheet_name="Programacao_Transportadora")
            c_dl_tr.download_button(
                label="📥 Baixar Excel Transportadora (.xlsx)",
                data=buf_tr_xlsx.getvalue(),
                file_name=f"Programacao_Transportadora_{datetime.now(FUSO_BR).strftime('%d%m%Y')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                use_container_width=True,
                key="btn_dl_espelho_transp"
            )

            with st.expander("📲 Gerar Texto Pronto para WhatsApp (Copiar e Colar)", expanded=False):
                incluir_frete_wpp = st.checkbox("💰 Incluir Valor do Frete no texto do WhatsApp", value=True, key="chk_frete_wpp_embarque")
                cols_wpp_usar = cols_espelho_tr + (["Valor de Frete"] if "Valor de Frete" in df_tr_base.columns else [])
                blocos_wpp = ["*PROGRAMAÇÃO DE EMBARQUE — GRANO* 🚛"]
                for _, rw in df_tr_base[cols_wpp_usar].fillna("").iterrows():
                    dt_s = str(rw.get("Data", "")).strip() or "A definir"
                    hr_s = str(rw.get("Hora", "")).strip()
                    dt_w = f"{dt_s} às {hr_s}" if hr_s else dt_s
                    ord_s = str(rw.get("Ordem de Carregamento", "")).strip()
                    ord_w = f" (Ordem {ord_s})" if ord_s else ""
                    cid_s = str(rw.get("Cidade", "")).strip()
                    uf_s = str(rw.get("UF", "")).strip()
                    dest_w = f"{cid_s}/{uf_s}".strip("/") or "-"
                    loc_w = _formatar_local_espelho(rw.get("Local de Carregamento", ""))
                    ped_w = str(rw.get("Nº Pedido", "")).strip() or "-"
                    cli_w = str(rw.get("Cliente", "")).strip() or "-"
                    tr_w = str(rw.get("Transportadora", "")).strip() or "A CONTRATAR"
                    pl_w = str(rw.get("Placa do veículo", "")).strip() or "Sem placa"
                    veic_w = str(rw.get("Tipo de Veículo", "")).strip() or "-"
                    ent_w = str(rw.get("Data da entrega", "")).strip() or "—"
                    frete_raw_w = str(rw.get("Valor de Frete", "")).strip()
                    frete_fmt_w = f"R$ {frete_raw_w}" if (frete_raw_w and not frete_raw_w.startswith("R$")) else (frete_raw_w or "A definir")
                    linha_frete_w = f"💰 *Valor do Frete:* {frete_fmt_w}\n" if incluir_frete_wpp else ""
                    blocos_wpp.append(
                        f"📅 *Data:* {dt_w}\n"
                        f"🏭 *Local:* {loc_w}\n"
                        f"📦 *Pedido:* {ped_w}{ord_w}\n"
                        f"🏢 *Cliente:* {cli_w} — {dest_w}\n"
                        f"🚚 *Transportadora:* {tr_w} | *Placa:* {pl_w} ({veic_w})\n"
                        f"🏁 *Previsão Entrega:* {ent_w}\n"
                        f"{linha_frete_w}"
                        f"────────────────────"
                    )
                st.caption("Clique no ícone de copiar no canto superior direito da caixa abaixo e cole direto no WhatsApp:")
                st.code("\n".join(blocos_wpp), language=None)
            c_tit_ce, c_chk_ce = st.columns((2.5, 1.5), vertical_alignment="center")
            c_tit_ce.markdown("<div style='font-size:0.74rem; font-weight:800; text-transform:uppercase; letter-spacing:0.06em; color:#1B5E20; margin:10px 0 6px 2px;'>🗂️ Cartões de Embarque (Apresentação Visual)</div>", unsafe_allow_html=True)
            mostrar_frete_cartao = c_chk_ce.checkbox("💰 Exibir Valor do Frete nos Cartões", value=True, key="chk_frete_cartao_embarque")

            cols_espelho_cards = cols_espelho_tr + (["Valor de Frete"] if "Valor de Frete" in df_tr_base.columns else [])
            registros_tr = df_tr_base[cols_espelho_cards].fillna("").to_dict(orient="records")
            for i_card in range(0, len(registros_tr), 2):
                cols_cards = st.columns(2, gap="medium")
                for offset_c in range(2):
                    if i_card + offset_c >= len(registros_tr):
                        break
                    r_c = registros_tr[i_card + offset_c]
                    dt_s_c = str(r_c.get("Data", "")).strip() or "A definir"
                    hr_s_c = str(r_c.get("Hora", "")).strip()
                    dt_hr_c = f"{dt_s_c} às {hr_s_c}" if hr_s_c else dt_s_c
                    loc_c = _formatar_local_espelho(r_c.get("Local de Carregamento", ""))
                    ped_c = str(r_c.get("Nº Pedido", "")).strip() or "-"
                    ord_s_c = str(r_c.get("Ordem de Carregamento", "")).strip()
                    ord_c = f" • Ordem {ord_s_c}" if ord_s_c else ""
                    cli_c = str(r_c.get("Cliente", "")).strip() or "-"
                    cid_s_c = str(r_c.get("Cidade", "")).strip()
                    uf_s_c = str(r_c.get("UF", "")).strip()
                    dest_c = f"{cid_s_c}/{uf_s_c}".strip("/") or "-"
                    tr_c = str(r_c.get("Transportadora", "")).strip() or "A CONTRATAR"
                    pl_c = str(r_c.get("Placa do veículo", "")).strip() or "Sem placa"
                    veic_c = str(r_c.get("Tipo de Veículo", "")).strip() or "Veículo não inf."
                    ent_c = str(r_c.get("Data da entrega", "")).strip() or "—"
                    frete_raw_c = str(r_c.get("Valor de Frete", "")).strip()
                    frete_fmt_c = f"R$ {frete_raw_c}" if (frete_raw_c and not frete_raw_c.startswith("R$")) else (frete_raw_c or "A definir")
                    bloco_frete_html = (
                        f"<div><span style='color:#065F46; font-weight:700;'>💰 Valor do Frete:</span> "
                        f"<span style='background:#DCFCE7; color:#064E3B; border:1px solid #86EFAC; font-weight:800; padding:1px 7px; border-radius:6px;'>{frete_fmt_c}</span></div>"
                        if mostrar_frete_cartao else ""
                    )
                    estilo_cli_grid = "" if mostrar_frete_cartao else "grid-column:1 / -1;"

                    cols_cards[offset_c].markdown(
                        f"<div style='background:#FAF8F5; border:1px solid rgba(27,94,32,0.32); border-left:5px solid #1B5E20; border-radius:12px; padding:12px 15px; margin-bottom:10px; box-shadow:0 2px 7px rgba(20,26,22,0.05);'>"
                        f"<div style='display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(27,94,32,0.14); padding-bottom:6px; margin-bottom:8px;'>"
                        f"<span style='background:#1F2922; color:#FFFFFF; font-size:0.75rem; font-weight:800; padding:3px 9px; border-radius:7px;'>📦 Pedido {ped_c}{ord_c}</span>"
                        f"<span style='background:#E8F5E9; color:#1B5E20; border:1px solid #A5D6A7; font-size:0.73rem; font-weight:800; padding:2px 9px; border-radius:7px;'>📅 {dt_hr_c}</span>"
                        f"</div>"
                        f"<div style='display:grid; grid-template-columns:1fr 1fr; gap:6px 12px; font-size:0.79rem; color:#141A16;'>"
                        f"<div><span style='color:#5A635C; font-weight:700;'>🏭 Local Carreg.:</span> <b>{loc_c}</b></div>"
                        f"<div><span style='color:#5A635C; font-weight:700;'>🏁 Previsão Entrega:</span> <b>{ent_c}</b></div>"
                        f"<div><span style='color:#5A635C; font-weight:700;'>🚚 Transportadora:</span> <b>{tr_c}</b></div>"
                        f"<div><span style='color:#5A635C; font-weight:700;'>🚛 Placa / Veículo:</span> <b>{pl_c}</b> ({veic_c})</div>"
                        f"<div style='{estilo_cli_grid}'><span style='color:#5A635C; font-weight:700;'>🏢 Cliente / Destino:</span> <b>{cli_c}</b> — {dest_c}</div>"
                        f"{bloco_frete_html}"
                        f"</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
    with sub_chk:
        st.markdown("""
            <div style="background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:6px solid #4CAF50; border-radius:12px; padding:12px 18px; margin-bottom:12px; box-shadow:0 3px 10px rgba(0,0,0,0.08);">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:1.08rem; font-weight:800; color:#FFFFFF;">🪪 Check-in de Liberação</span>
                    <span style="background:rgba(76,175,80,0.22); color:#A5D6A7; border:1px solid rgba(76,175,80,0.45); font-size:0.65rem; font-weight:800; padding:2px 9px; border-radius:6px; text-transform:uppercase;">Impressão (3 Vias) &amp; Análise</span>
                </div>
                <div style="font-size:0.77rem; color:#D1DDD4; margin-top:3px;">Preencha os dados, registre no histórico e clique em Imprimir Liberação para gerar as vias.</div>
            </div>
        """, unsafe_allow_html=True)

        COLUNAS_CHECKIN = [
            "Data", "Transportadora", "Placa", "Motorista",
            "Nota Fiscal / Pedido", "Horario de chegada",
            "Horario da agenda", "Tipo", "Está dentro da grade?",
            "Observação"
        ]

        def _avaliar_dentro_grade(chegada_txt, agenda_txt, data_apresentacao_txt=""):
            try:
                import re as _re_chk
                from datetime import datetime as _dt_g, timedelta as _td_g
                m_ch = _re_chk.search(r"(\d{1,2}):(\d{2})", str(chegada_txt))
                m_ag = _re_chk.search(r"(\d{1,2}):(\d{2})", str(agenda_txt))
                d_ch = _re_chk.search(r"\(\s*(\d{1,2})[./](\d{1,2})\s*\)", str(chegada_txt))
                d_ag = _re_chk.search(r"\(\s*(\d{1,2})[./](\d{1,2})\s*\)", str(agenda_txt))
                if not m_ch or not m_ag:
                    return "Sim"

                ano_ref = 2026
                if data_apresentacao_txt:
                    m_ano = _re_chk.search(r"\d{1,2}/\d{1,2}/(\d{4})", str(data_apresentacao_txt))
                    if m_ano:
                        ano_ref = int(m_ano.group(1))

                mes_ch, dia_ch = None, None
                if d_ch:
                    dia_ch, mes_ch = int(d_ch.group(1)), int(d_ch.group(2))
                elif data_apresentacao_txt:
                    m_dp = _re_chk.search(r"(\d{1,2})/(\d{1,2})", str(data_apresentacao_txt))
                    if m_dp:
                        dia_ch, mes_ch = int(m_dp.group(1)), int(m_dp.group(2))

                if dia_ch and mes_ch:
                    dt_chegada = _dt_g(ano_ref, mes_ch, dia_ch, int(m_ch.group(1)), int(m_ch.group(2)))
                    if d_ag:
                        dia_ag, mes_ag = int(d_ag.group(1)), int(d_ag.group(2))
                        ano_ag = ano_ref + 1 if (mes_ch == 12 and mes_ag == 1) else (ano_ref - 1 if (mes_ch == 1 and mes_ag == 12) else ano_ref)
                        dt_agenda = _dt_g(ano_ag, mes_ag, dia_ag, int(m_ag.group(1)), int(m_ag.group(2)))
                    else:
                        dt_agenda = _dt_g(ano_ref, mes_ch, dia_ch, int(m_ag.group(1)), int(m_ag.group(2)))
                else:
                    dt_chegada = _dt_g(2026, 1, 15, int(m_ch.group(1)), int(m_ch.group(2)))
                    dt_agenda = _dt_g(2026, 1, 15, int(m_ag.group(1)), int(m_ag.group(2)))

                limite_grade = dt_agenda - _td_g(hours=1)
                return "Sim" if dt_chegada <= limite_grade else "Não"
            except Exception:
                return "Sim"

        def _obter_logo_grano_print():
            if LOGO_B64 and LOGO_MIME:
                return f'<img src="data:{LOGO_MIME};base64,{LOGO_B64}" style="height:62px; width:auto; display:block; border-radius:8px;" alt="Grano"/>'
            return '<div style="background:#56A832; width:96px; height:60px; border-radius:8px; display:flex; align-items:center; justify-content:center; color:#FFFFFF; font-family:Arial,sans-serif; font-weight:900; font-size:20px;">grano</div>'

        def _montar_pagina_a4_3vias(dados_ficha):
            import html as _html_chk
            tipo_f = dados_ficha.get("Tipo", "Carregamento")
            titulo_f = f"Check-in de {tipo_f}"
            lbl_doc_f = "Pedido:" if tipo_f == "Carregamento" else "Nota Fiscal:"
            data_f = _html_chk.escape(str(dados_ficha.get("Data", "")))
            transp_f = _html_chk.escape(str(dados_ficha.get("Transportadora", "")))
            doc_f = _html_chk.escape(str(dados_ficha.get("Nota Fiscal / Pedido", "")))
            placa_f = _html_chk.escape(str(dados_ficha.get("Placa", "")))
            chegada_f = _html_chk.escape(str(dados_ficha.get("Horario de chegada", "")))
            mot_f = _html_chk.escape(str(dados_ficha.get("Motorista", "")))
            agenda_f = _html_chk.escape(str(dados_ficha.get("Horario da agenda", "")))
            logo_html = _obter_logo_grano_print()

            vias = ["1ª VIA — MOTORISTA", "2ª VIA — OPERADOR", "3ª VIA — ARQUIVO ESCRITÓRIO"]
            blocos_vias = []
            for idx_v, nome_v in enumerate(vias):
                corte_html = (
                    '<div style="display:flex; align-items:center; gap:8px; margin:11px 0;">'
                    '<span style="font-size:11px; color:#666;">✂</span>'
                    '<div style="flex:1; border-bottom:1.5px dashed #777;"></div>'
                    '</div>'
                ) if idx_v < 2 else ""
                blocos_vias.append(f"""
                <div style="display:flex; justify-content:flex-end; margin-bottom:3px;">
                    <span style="background:#F1F5F9; border:1px solid #94A3B8; border-radius:4px; padding:1px 8px; font-size:9.5px; font-weight:800; color:#334155; letter-spacing:0.05em;">{nome_v}</span>
                </div>
                <div style="border:2px solid #1E293B; border-radius:8px; padding:11px 14px; background:#FFF;">
                    <div style="background:#F8FAFC; border:1.5px solid #1E293B; border-radius:6px; padding:7px 14px; display:flex; align-items:center; justify-content:space-between; margin-bottom:11px;">
                        <div>{logo_html}</div>
                        <div style="text-align:center; flex:1;">
                            <div style="font-size:21px; font-weight:800; color:#0F172A; letter-spacing:-0.01em;">{titulo_f}</div>
                            <div style="font-size:9.5px; font-weight:700; color:#475569; text-transform:uppercase; letter-spacing:0.08em;">Controle de Pátio &amp; Expedição</div>
                        </div>
                        <div style="min-width:118px; text-align:center; background:#FFF; border:1.2px solid #CBD5E1; border-radius:5px; padding:4px 8px;">
                            <div style="font-size:8.5px; font-weight:700; color:#64748B; text-transform:uppercase;">Data</div>
                            <div style="font-size:13.5px; font-weight:800; color:#0F172A;">{data_f}</div>
                        </div>
                    </div>
                    <table style="width:100%; border-collapse:collapse; font-size:13.5px;">
                        <tr>
                            <td style="width:18%; font-weight:700; color:#334155; background:#F8FAFC; padding:6px 8px; border-left:1.5px solid #1E293B; border-bottom:1.5px solid #1E293B;">Transportadora:</td>
                            <td style="width:32%; padding:6px 8px; border-bottom:1.5px solid #1E293B; font-weight:700; color:#0F172A;">{transp_f}</td>
                            <td style="width:22%; font-weight:700; color:#334155; background:#F8FAFC; padding:6px 8px; border-left:1.5px solid #1E293B; border-bottom:1.5px solid #1E293B; white-space:nowrap;">{lbl_doc_f}</td>
                            <td style="width:28%; padding:6px 8px; border-right:1.5px solid #1E293B; border-bottom:1.5px solid #1E293B; text-align:center; font-weight:800; color:#0F172A;">{doc_f}</td>
                        </tr>
                        <tr><td colspan="4" style="height:8px;"></td></tr>
                        <tr>
                            <td style="font-weight:700; color:#334155; background:#F8FAFC; padding:6px 8px; border-left:1.5px solid #1E293B; border-bottom:1.5px solid #1E293B;">Placa:</td>
                            <td style="padding:6px 8px; border-bottom:1.5px solid #1E293B; font-weight:700; color:#0F172A;">{placa_f}</td>
                            <td style="font-weight:700; color:#334155; background:#F8FAFC; padding:6px 8px; border-left:1.5px solid #1E293B; border-bottom:1.5px solid #1E293B; white-space:nowrap;">Horário de chegada:</td>
                            <td style="padding:6px 8px; border-right:1.5px solid #1E293B; border-bottom:1.5px solid #1E293B; text-align:center; font-weight:700; color:#0F172A;">{chegada_f}</td>
                        </tr>
                        <tr><td colspan="4" style="height:8px;"></td></tr>
                        <tr>
                            <td style="font-weight:700; color:#334155; background:#F8FAFC; padding:6px 8px; border-left:1.5px solid #1E293B; border-bottom:1.5px solid #1E293B;">Motorista:</td>
                            <td style="padding:6px 8px; border-bottom:1.5px solid #1E293B; font-weight:700; color:#0F172A;">{mot_f}</td>
                            <td style="font-weight:700; color:#334155; background:#F8FAFC; padding:6px 8px; border-left:1.5px solid #1E293B; border-bottom:1.5px solid #1E293B; white-space:nowrap;">Horário da agenda:</td>
                            <td style="padding:6px 8px; border-right:1.5px solid #1E293B; border-bottom:1.5px solid #1E293B; text-align:center; font-weight:700; color:#0F172A;">{agenda_f}</td>
                        </tr>
                        <tr><td colspan="4" style="height:10px;"></td></tr>
                        <tr>
                            <td colspan="4" style="padding:6px 10px 10px 10px; border:1.5px solid #1E293B; border-radius:4px;">
                                <div style="font-weight:700; color:#334155; font-size:12px; margin-bottom:16px;">Assinatura:</div>
                                <div style="border-bottom:1px solid #64748B; width:55%; margin:0 auto;"></div>
                            </td>
                        </tr>
                    </table>
                </div>
                {corte_html}
                """)
            return "".join(blocos_vias)
            
        from datetime import datetime as _dt_chk, timezone as _tz_chk, timedelta as _td_chk
        agora_br_chk = _dt_chk.now(_tz_chk(_td_chk(hours=-3)))
        hoje_date_chk = agora_br_chk.date()
        hora_agora_chk = agora_br_chk.strftime("%H:%M")

        with st.container(border=True):
            c_top1, c_top2 = st.columns((1.5, 1.5), vertical_alignment="center")
            tipo_operacao_chk = c_top1.radio(
                "Selecione o Tipo de Check-in:",
                options=["Carregamento", "Descarga"],
                horizontal=True,
                key="rad_tipo_checkin_lib"
            )
            usar_data_agenda_ficha = False
            if tipo_operacao_chk == "Carregamento":
                usar_data_agenda_ficha = c_top2.checkbox(
                    "📆 Puxar data do agendamento do pedido como Data da Ficha",
                    value=False,
                    key="chk_usar_dt_agenda_ficha"
                )

            idx_ped_chk_sel = None
            if tipo_operacao_chk == "Carregamento":
                df_plan_chk = df_plan.copy()
                if not df_plan_chk.empty:
                    df_plan_chk["_lbl_chk"] = (
                        "Pedido: " + df_plan_chk["Nº Pedido"].astype(str).str.strip()
                        + " | Agenda: " + df_plan_chk["Data"].astype(str).str.strip()
                        + " " + df_plan_chk["Hora"].astype(str).str.strip()
                        + " | Transp: " + df_plan_chk["Transportadora"].astype(str).str.strip()
                        + " | Placa: " + df_plan_chk["Placa do veículo"].astype(str).str.strip()
                        + " | Cliente: " + df_plan_chk["Cliente"].astype(str).str.strip()
                    )
                    opcoes_ped_chk = ["-- Selecione um pedido da programação --"] + df_plan_chk["_lbl_chk"].tolist()
                    sel_ped_chk = st.selectbox("🔎 Buscar Pedido no Planejamento Logística:", options=opcoes_ped_chk, key="sel_ped_checkin_lib")
                    if sel_ped_chk != "-- Selecione um pedido da programação --":
                        match_rows = df_plan_chk[df_plan_chk["_lbl_chk"] == sel_ped_chk]
                        if not match_rows.empty:
                            idx_ped_chk_sel = match_rows.index[0]
                            row_sel_chk = match_rows.iloc[0]
                            dt_ag_plan_sel = str(row_sel_chk.get("Data", "")).strip()
                            chave_vinc_atual = f"{sel_ped_chk}|{usar_data_agenda_ficha}"
                            if st.session_state.get("_ultimo_ped_chk_vinc") != chave_vinc_atual:
                                if usar_data_agenda_ficha and dt_ag_plan_sel:
                                    try:
                                        st.session_state["chk_inp_data_dt"] = pd.to_datetime(dt_ag_plan_sel, dayfirst=True).date()
                                    except Exception:
                                        pass
                                dt_ficha_ref = st.session_state.get("chk_inp_data_dt", hoje_date_chk)
                                dt_ficha_str_ref = dt_ficha_ref.strftime("%d/%m/%Y") if hasattr(dt_ficha_ref, "strftime") else hoje_date_chk.strftime("%d/%m/%Y")
                                hr_ag_plan = str(row_sel_chk.get("Hora", "")).strip()
                                if dt_ag_plan_sel and dt_ag_plan_sel != dt_ficha_str_ref:
                                    dd_mm_ag = "/".join(dt_ag_plan_sel.split("/")[:2])
                                    dd_mm_ap = "/".join(hoje_date_chk.strftime("%d/%m/%Y").split("/")[:2])
                                    st.session_state["chk_inp_agenda"] = f"{hr_ag_plan} ({dd_mm_ag})".strip()
                                    st.session_state["chk_inp_chegada"] = f"{hora_agora_chk} ({dd_mm_ap})"
                                else:
                                    st.session_state["chk_inp_agenda"] = hr_ag_plan
                                    st.session_state["chk_inp_chegada"] = hora_agora_chk
                                st.session_state["chk_inp_transp"] = str(row_sel_chk.get("Transportadora", "")).strip()
                                st.session_state["chk_inp_placa"] = str(row_sel_chk.get("Placa do veículo", "")).strip()
                                st.session_state["chk_inp_doc"] = str(row_sel_chk.get("Nº Pedido", "")).strip()
                                st.session_state["_ultimo_ped_chk_vinc"] = chave_vinc_atual

            c_f1, c_f2, c_f3 = st.columns((1.0, 1.5, 1.5))
            in_data_dt_chk = c_f1.date_input("📅 Data da Ficha:", value=st.session_state.get("chk_inp_data_dt", hoje_date_chk), format="DD/MM/YYYY", key="chk_inp_data_dt")
            in_data_chk = in_data_dt_chk.strftime("%d/%m/%Y")
            in_transp_chk = c_f2.text_input("🚚 Transportadora:", value=st.session_state.get("chk_inp_transp", ""), placeholder="Ex: DAMACEL / ZATTI", key="chk_inp_transp")
            lbl_campo_doc = "📦 Nº Pedido:" if tipo_operacao_chk == "Carregamento" else "🧾 Nota Fiscal:"
            in_doc_chk = c_f3.text_input(lbl_campo_doc, value=st.session_state.get("chk_inp_doc", ""), placeholder="Ex: 106363 ou 158998", key="chk_inp_doc")

            c_f4, c_f5, c_f6, c_f7 = st.columns((1.2, 1.6, 1.1, 1.1))
            in_placa_chk = c_f4.text_input("🚛 Placa:", value=st.session_state.get("chk_inp_placa", ""), placeholder="Ex: IYE5029", key="chk_inp_placa")
            in_mot_chk = c_f5.text_input("🧑‍✈️ Nome do Motorista (Manual):", placeholder="Digite o nome completo do motorista", key="chk_inp_mot")
            in_chegada_chk = c_f6.text_input("🕒 Horário de Chegada:", value=st.session_state.get("chk_inp_chegada", hora_agora_chk), placeholder="Ex: 11:30 (11/12)", key="chk_inp_chegada")
            in_agenda_chk = c_f7.text_input("📆 Horário da Agenda:", value=st.session_state.get("chk_inp_agenda", ""), placeholder="Ex: 08:00 (12/12)", key="chk_inp_agenda")

            in_obs_chk = st.text_input(
                "📝 Observação (Motivo do atraso / Ocorrências):",
                placeholder="Ex: Atraso por trânsito na BR / Antecipação autorizada / Aguardando NF...",
                key="chk_inp_obs"
            )
        st.markdown("""
        <style>
        st.markdown("""
        <style>
        div[data-testid="stButton"]:not([class*="guia_"]) > button[kind="secondary"],
        div[data-testid="stDownloadButton"] > button,
        div[data-testid="stDownloadButton"] > button[kind="secondary"],
        section.main div[data-testid="stDownloadButton"] button {
            background-color: #FFFFFF !important;
            background: #FFFFFF !important;
            color: #1E293B !important;
            border: 1.5px solid #CBD5E1 !important;
            border-radius: 10px !important;
            height: 44px !important;
            min-height: 44px !important;
            font-size: 14px !important;
            font-weight: 700 !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.06) !important;
            transition: all 0.16s ease !important;
        }
        div[data-testid="stButton"]:not([class*="guia_"]) > button[kind="secondary"]:hover,
        div[data-testid="stDownloadButton"] > button:hover,
        div[data-testid="stDownloadButton"] > button[kind="secondary"]:hover,
        section.main div[data-testid="stDownloadButton"] button:hover {
            border-color: #143320 !important;
            color: #143320 !important;
            background-color: #F1F8F4 !important;
            background: #F1F8F4 !important;
        }
        div[data-testid="stButton"]:not([class*="guia_"]) > button[kind="primary"] {
            background-color: #143320 !important;
            background: #143320 !important;
            color: #FFFFFF !important;
            border: 1.5px solid #143320 !important;
            border-radius: 10px !important;
            height: 44px !important;
            min-height: 44px !important;
            font-size: 14px !important;
            font-weight: 700 !important;
            box-shadow: 0 2px 6px rgba(20, 51, 32, 0.22) !important;
            transition: all 0.16s ease !important;
        }
        div[data-testid="stButton"]:not([class*="guia_"]) > button[kind="primary"]:hover {
            background-color: #1D462D !important;
            background: #1D462D !important;
        }
        iframe[title="streamlit_components_v1.html_v1"],
        div[data-testid="stCustomComponentV1"] iframe {
            width: 100% !important;
            display: block !important;
        }
        </style>
        """, unsafe_allow_html=True)

        c_act1, c_act2 = st.columns((1.5, 1.5), vertical_alignment="center")
        atualizar_patio_plan = False
        with c_act1:
            if tipo_operacao_chk == "Carregamento" and idx_ped_chk_sel is not None:
                atualizar_patio_plan = st.checkbox("🚚 Atualizar status do pedido para 'Veículo no Pátio'", value=True, key="chk_upd_status_patio")
            def _limpar_campos_checkin_cb():
                st.session_state["chk_inp_data_dt"] = hoje_date_chk
                st.session_state["chk_inp_transp"] = ""
                st.session_state["chk_inp_doc"] = ""
                st.session_state["chk_inp_placa"] = ""
                st.session_state["chk_inp_mot"] = ""
                st.session_state["chk_inp_chegada"] = hora_agora_chk
                st.session_state["chk_inp_agenda"] = ""
                st.session_state["chk_inp_obs"] = ""
                st.session_state["_ultimo_ped_chk_vinc"] = ""
                if "sel_ped_checkin_lib" in st.session_state:
                    st.session_state["sel_ped_checkin_lib"] = "-- Selecione um pedido da programação --"

            st.button(
                "🧹 Limpar Campos",
                use_container_width=True,
                key="btn_limpar_campos_checkin",
                on_click=_limpar_campos_checkin_cb
            )
            if c_act2.button("💾 Registrar Check-in", type="primary", use_container_width=True, key="btn_salvar_gerar_checkin"):
                if not in_transp_chk.strip() or not in_doc_chk.strip() or not in_mot_chk.strip():
                    st.error("⚠️ Preencha **Transportadora**, **Pedido/Nota Fiscal** e **Motorista** antes de registrar.")
                else:
                    dentro_grade_val = _avaliar_dentro_grade(in_chegada_chk, in_agenda_chk, in_data_chk)
                    novo_reg_chk = {
                        "Data": in_data_chk.strip(),
                        "Transportadora": in_transp_chk.strip().upper(),
                        "Placa": in_placa_chk.strip().upper(),
                        "Motorista": in_mot_chk.strip(),
                        "Nota Fiscal / Pedido": in_doc_chk.strip(),
                        "Horario de chegada": in_chegada_chk.strip(),
                        "Horario da agenda": in_agenda_chk.strip(),
                        "Tipo": tipo_operacao_chk,
                        "Está dentro da grade?": dentro_grade_val,
                        "Observação": in_obs_chk.strip()
                    }
                    try:
                        import time as _time_chk
                        df_chk_atual = None
                        for _tent_chk in range(3):
                            try:
                                df_chk_atual = carregar_dados("checkin")
                                if df_chk_atual is not None:
                                    break
                            except Exception:
                                _time_chk.sleep(2)
                        if df_chk_atual is None:
                            df_chk_atual = pd.DataFrame(columns=COLUNAS_CHECKIN)
                        df_chk_atual = df_chk_atual.dropna(how="all").fillna("")
                        for col_c in COLUNAS_CHECKIN:
                            if col_c not in df_chk_atual.columns:
                                df_chk_atual[col_c] = ""
                        df_chk_novo = pd.concat([df_chk_atual[COLUNAS_CHECKIN], pd.DataFrame([novo_reg_chk])], ignore_index=True)
                        salvar_dados(df_chk_novo[COLUNAS_CHECKIN], "checkin")
                        if tipo_operacao_chk == "Carregamento" and "Status" in df_plan.columns:
                            df_plan["Status"] = df_plan["Status"].astype(object)
                            alterou_p_chk = False
                            if idx_ped_chk_sel is not None and atualizar_patio_plan:
                                df_plan.at[idx_ped_chk_sel, "Status"] = "🚚 Veículo no Pátio"
                                alterou_p_chk = True
                            else:
                                doc_chk_limpo = limpar_texto(in_doc_chk)
                                for idx_pl_c, r_pl_c in df_plan.iterrows():
                                    ped_pl_c = limpar_texto(r_pl_c.get("Nº Pedido", ""))
                                    st_pl_c = limpar_texto(r_pl_c.get("Status", ""))
                                    if doc_chk_limpo and _carga_bate_com_pedido(doc_chk_limpo, ped_pl_c):
                                        if st_pl_c in (limpar_texto("⏳ Aguardando Veículo"), limpar_texto("⚠️ Atrasado / Ocorrência")):
                                            df_plan.at[idx_pl_c, "Status"] = "🚚 Veículo no Pátio"
                                            alterou_p_chk = True
                            if alterou_p_chk:
                                salvar_dados(df_plan[COLUNAS_PLANEJAMENTO], "planejamento")
                        st.session_state["ultima_ficha_checkin_export"] = novo_reg_chk
                        st.toast(f"✅ Check-in de {tipo_operacao_chk} registrado ({dentro_grade_val} na grade)!", icon="🪪")
                    except Exception as e_chk_sv:
                        st.session_state["ultima_ficha_checkin_export"] = novo_reg_chk
                        st.warning(f"Pronto para imprimir, mas verifique se a aba 'checkin' existe na planilha: {e_chk_sv}")

        ficha_print_atual = st.session_state.get("ultima_ficha_checkin_export") or {
            "Data": in_data_chk.strip(),
            "Transportadora": in_transp_chk.strip().upper(),
            "Placa": in_placa_chk.strip().upper(),
            "Motorista": in_mot_chk.strip(),
            "Nota Fiscal / Pedido": in_doc_chk.strip(),
            "Horario de chegada": in_chegada_chk.strip(),
            "Horario da agenda": in_agenda_chk.strip(),
            "Tipo": tipo_operacao_chk
        }

        import streamlit.components.v1 as _stc_chk
        import json as _json_chk        
        html_folha_3vias = _montar_pagina_a4_3vias(ficha_print_atual)

        c_exp1, c_exp2 = st.columns((1.5, 1.5), vertical_alignment="center")
        with c_exp1:
            html_btn_print = f"""
            <style>* {{ box-sizing: border-box; }} html, body {{ margin: 0; padding: 0; width: 100%; height: 44px; overflow: hidden; background: transparent; }}
            .btn-grano-print {{ width:100%; height:44px; background:#E8F5E9; color:#143320; border:1.5px solid #143320; border-radius:10px; padding:0 16px; font-size:14px; font-weight:700; cursor:pointer; font-family:'Source Sans Pro', sans-serif; box-shadow:0 1px 2px rgba(15,23,42,0.06); transition:all 0.16s ease; }}
            .btn-grano-print:hover {{ background:#D7EED9; }}
            </style>
            <button class="btn-grano-print" onclick="imprimir3ViasGrano()">
                🖨️ Imprimir Liberação
            </button>
            <script>
            function imprimir3ViasGrano() {{
                var w = window.open('', '_blank', 'width=850,height=950');
                w.document.write('<html><head><title>Check-in 3 Vias - Grano</title><style>* {{ box-sizing: border-box; }} @page {{ size: A4 portrait; margin: 6mm; }} html, body {{ height: 100%; margin: 0; padding: 0; }} body {{ font-family: Arial, Helvetica, sans-serif; padding: 5mm 7mm; color: #111; display: flex; flex-direction: column; justify-content: space-between; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}</style></head><body>');
                w.document.write({_json_chk.dumps(html_folha_3vias)});
                w.document.write('</body></html>');
                w.document.close();
                w.focus();
                setTimeout(function() {{ w.print(); w.close(); }}, 350);
            }}
            </script>
            """
            _stc_chk.html(html_btn_print, height=46)

        with c_exp2:
            def _gerar_excel_base_checkin():
                import io as _io_h
                from openpyxl import Workbook as _WbH
                from openpyxl.styles import Font as _FontH, PatternFill as _FillH, Alignment as _AlignH, Border as _BorderH, Side as _SideH
                df_h_exp = carregar_dados("checkin")
                if df_h_exp is None:
                    df_h_exp = pd.DataFrame(columns=COLUNAS_CHECKIN)
                df_h_exp = df_h_exp.dropna(how="all").fillna("")
                for col_c in COLUNAS_CHECKIN:
                    if col_c not in df_h_exp.columns:
                        df_h_exp[col_c] = ""
                df_h_exp = df_h_exp[COLUNAS_CHECKIN]
                wb_h = _WbH()
                ws_h = wb_h.active
                ws_h.title = "Base Check-in"
                ws_h.append(COLUNAS_CHECKIN)
                ws_h.row_dimensions[1].height = 24
                ws_h.auto_filter.ref = f"A1:J{max(len(df_h_exp) + 1, 2)}"
                borda_fina = _BorderH(
                    left=_SideH(style="thin", color="CBD5E1"),
                    right=_SideH(style="thin", color="CBD5E1"),
                    top=_SideH(style="thin", color="CBD5E1"),
                    bottom=_SideH(style="thin", color="CBD5E1")
                )
                for col_idx in range(1, 11):
                    c_hd = ws_h.cell(row=1, column=col_idx)
                    c_hd.fill = _FillH(start_color="1B5E20", end_color="1B5E20", fill_type="solid")
                    c_hd.font = _FontH(name="Arial", size=10, bold=True, color="FFFFFF")
                    c_hd.alignment = _AlignH(horizontal="center", vertical="center")
                    c_hd.border = borda_fina
                for r_idx, row_h in enumerate(df_h_exp.itertuples(index=False), start=2):
                    ws_h.append(list(row_h))
                    ws_h.row_dimensions[r_idx].height = 20
                    grade_v = str(row_h[8]).strip().upper()
                    cor_linha = "DCFCE7" if grade_v == "SIM" else ("FEE2E2" if grade_v in ("NÃO", "NAO") else "FFFFFF")
                    cor_fonte_grade = "166534" if grade_v == "SIM" else ("991B1B" if grade_v in ("NÃO", "NAO") else "111827")
                    for col_idx in range(1, 11):
                        c_cel = ws_h.cell(row=r_idx, column=col_idx)
                        c_cel.fill = _FillH(start_color=cor_linha, end_color=cor_linha, fill_type="solid")
                        c_cel.font = _FontH(name="Arial", size=10, bold=(col_idx == 9), color=(cor_fonte_grade if col_idx == 9 else "111827"))
                        c_cel.alignment = _AlignH(horizontal="center" if col_idx in (1, 3, 5, 6, 7, 8, 9) else "left", vertical="center")
                        c_cel.border = borda_fina
                for col_cells in ws_h.columns:
                    max_len = max((len(str(cell.value or "")) for cell in col_cells), default=12)
                    ws_h.column_dimensions[col_cells[0].column_letter].width = max_len + 5
                buf_h = _io_h.BytesIO()
                wb_h.save(buf_h)
                return buf_h.getvalue()

            st.download_button(
                label="📊 Exportar Base de Análise (.xlsx)",
                data=_gerar_excel_base_checkin,
                file_name=f"base_analise_checkin_{hoje_date_chk.strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="btn_dl_direto_checkin_xlsx"
            )

elif aba == "📥 Importação de Pedidos":
    st.markdown(
        """
        <div style="background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:6px solid #4CAF50; border-radius:12px; padding:14px 20px; margin-bottom:14px; box-shadow:0 4px 12px rgba(20,26,22,0.12);">
            <div style="display:flex; align-items:center; gap:10px;">
                <span style="background:#2E7D32; color:#FFFFFF; font-size:0.68rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.06em; text-transform:uppercase;">Operação WMS • Liberação de Carga</span>
                <span style="color:#A5D6A7; font-size:0.78rem; font-weight:600;">Romaneios • Pedidos • SKU & Quantidade</span>
            </div>
            <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; margin-top:4px;">📥 Importar Pedidos para Conferência</div>
            <div style="font-size:0.8rem; color:#D1DDD4; margin-top:2px;">Suba um ou vários arquivos de pedido (SKU, Produto e Quantidade) para liberar imediatamente ao conferente no pátio.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    abas_imp_titulos = [
        "📤 1. Liberar Nova Carga",
        "✏️ 2. Renomear Carga"
    ]
    pode_excluir_imp = tem_permissao("🗑️ Excluir Cargas e Pedidos")
    if pode_excluir_imp:
        abas_imp_titulos.append("🗑️ 3. Excluir Carga")

    tabs_imp_obj = st.tabs(abas_imp_titulos)

    with tabs_imp_obj[0]:
        def extrair_itens_i50_txt(arq_txt, mapa_nomes_sku):
            arq_txt.seek(0)
            raw_bytes = arq_txt.read()
            try:
                conteudo = raw_bytes.decode("utf-8")
            except UnicodeDecodeError:
                conteudo = raw_bytes.decode("latin-1", errors="ignore")
            num_ped_edi, itens_brutos = "", list()
            for linha in conteudo.splitlines():
                if linha.startswith("50.0") and len(linha) >= 139 and not num_ped_edi:
                    num_ped_edi = limpar_texto(linha[130:139])
                elif linha.startswith("50.2") and len(linha) >= 45:
                    sku_l = limpar_texto(linha[8:28])
                    qtd_raw = linha[33:45].strip()
                    qtd_dec = (int(qtd_raw) / 10000.0) if qtd_raw.isdigit() else 0.0
                    if sku_l:
                        nome_base = mapa_nomes_sku.get(sku_l, f"PRODUTO SKU {sku_l}")
                        nome_limpo = re.split(r"\s*\[CORTADO:", nome_base, flags=re.IGNORECASE)[0].strip()
                        itens_brutos.append({"codigo": sku_l, "produto": nome_limpo, "qtd_dec": qtd_dec})
            if not itens_brutos:
                return num_ped_edi, pd.DataFrame(columns=["codigo", "produto", "pedido_real"])
            df_i50 = pd.DataFrame(itens_brutos).groupby(["codigo", "produto"], as_index=False, sort=False)["qtd_dec"].sum()
            df_i50["pedido_real"] = df_i50["qtd_dec"].apply(lambda v: int(round(v)))
            return num_ped_edi, df_i50[["codigo", "produto", "pedido_real"]]
        
        col_up_imp_card, _ = st.columns((1.6, 1.4))
        with col_up_imp_card.container(border=True):
            arquivos_pedidos = st.file_uploader(
                "Suba o(s) Excel/CSV/TXT (i50) do(s) pedido(s):",
                type=["xlsx", "xls", "csv", "txt"],
                accept_multiple_files=True,
                key=f"uploader_pedido_{st.session_state.upload_key}"
            )

        if st.session_state.msg_sucesso_carga:
            st.success(st.session_state.msg_sucesso_carga)
            st.session_state.msg_sucesso_carga = ""

        if arquivos_pedidos:
            df_existente_check = carregar_dados("cargas")
            cargas_cadastradas = df_existente_check["id_carga"].unique().tolist() if (not df_existente_check.empty and "id_carga" in df_existente_check.columns) else list()
            mapa_nomes_sku = {}
            for aba_h in ("cargas", "cargas_historico"):
                df_h = carregar_dados(aba_h)
                if df_h is not None and not df_h.empty and "codigo" in df_h.columns and "produto" in df_h.columns:
                    for _, r_h in df_h.iterrows():
                        c_h, p_h = limpar_texto(r_h.get("codigo", "")), str(r_h.get("produto", "")).strip()
                        if c_h and p_h and not p_h.startswith("PRODUTO SKU "):
                            mapa_nomes_sku[c_h] = p_h            

            st.subheader("Identificação da(s) Carga(s)")
            ids_informados = list()
            tem_erro_id = False

            if len(arquivos_pedidos) == 1:
                arq_unico = arquivos_pedidos[0]
                c_id_u, _ = st.columns((1.4, 2.6))
                id_input = c_id_u.text_input(
                    "Identificação da Carga / Pedido (Ex: CARGA-105):",
                    placeholder="Digite um código único para esta carga",
                    key=f"id_unico_{st.session_state.upload_key}"
                )
                id_limpo = limpar_texto(id_input)
                if id_limpo:
                    if id_limpo in cargas_cadastradas:
                        st.error(f"🚫 BLOQUEADO! A carga **'{id_limpo}'** já existe no sistema! Digite outro código ou exclua a antiga na aba Excluir Carga.")
                        tem_erro_id = True
                    ids_informados.append((arq_unico, id_limpo))
                else:
                    tem_erro_id = True
            else:
                st.caption("Informe o código/ID de carga correspondente a cada arquivo selecionado:")
                vistos_na_remessa = set()
                for idx_arq, arq in enumerate(arquivos_pedidos):
                    c_nome, c_id, _ = st.columns([2, 3, 2], vertical_alignment="center")
                    with c_nome:
                        st.markdown(f"📄 **{arq.name}**")
                    with c_id:
                        sugestao_id = "" if arq.name.lower().endswith(".txt") else os.path.splitext(arq.name)[0].strip()
                        val_id = st.text_input(
                            f"ID da Carga ({arq.name}):",
                            value=sugestao_id,
                            label_visibility="collapsed",
                            placeholder="Digite o ID desta carga...",
                            key=f"id_massa_{st.session_state.upload_key}_{idx_arq}"
                        )
                        val_limpo = limpar_texto(val_id)
                        if not val_limpo:
                            tem_erro_id = True
                        elif val_limpo in cargas_cadastradas:
                            st.error(f"🚫 A carga '{val_limpo}' já existe no banco!")
                            tem_erro_id = True
                        elif val_limpo in vistos_na_remessa:
                            st.error(f"🚫 Código '{val_limpo}' repetido nesta lista!")
                            tem_erro_id = True
                        else:
                            vistos_na_remessa.add(val_limpo)
                            ids_informados.append((arq, val_limpo))

            if all(a.name.lower().endswith(".txt") for a in arquivos_pedidos):
                for arq_p in arquivos_pedidos:
                    num_edi, df_p_txt = extrair_itens_i50_txt(arq_p, mapa_nomes_sku)
                    if not df_p_txt.empty:
                        df_ag = df_p_txt.groupby(["codigo", "produto"], as_index=False)["pedido_real"].sum()
                        skus_i50_u = int(len(df_ag))
                        vol_i50_t = int(df_ag["pedido_real"].sum())
                        ped_i50_v = num_edi or "—"

                        col_card_i50, _ = st.columns((2.5, 1.5))
                        with col_card_i50.container(border=False):
                            st.markdown(
                                """
                                <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:8px;">
                                    <div style="display:flex; align-items:center; gap:8px;">
                                        <span style="background:#1B5E20; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">📄 PEDIDO EDI (i50)</span>
                                        <span style="color:#141A16; font-size:0.84rem; font-weight:700;">Prévia pronta para importação</span>
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )
                            k_50_1, k_50_2, k_50_3 = st.columns(3, gap="small")
                            k_50_1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📁 Arquivo</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{arq_p.name}</div></div>", unsafe_allow_html=True)
                            k_50_2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📦 Pedido EDI</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{ped_i50_v}</div></div>", unsafe_allow_html=True)
                            k_50_3.markdown(f"<div style='background:#E8F5E9; border:1px solid #66BB6A; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#1B5E20; text-transform:uppercase;'>🏷️ Volume Pedido</div><div style='font-size:0.86rem; font-weight:800; color:#1B5E20; margin-top:2px;'>{skus_i50_u} SKU(s) • {vol_i50_t:,} un.</div></div>".replace(",", "."), unsafe_allow_html=True)
                        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

                        st.dataframe(
                            df_ag.rename(columns={"codigo": "SKU", "produto": "Produto (Histórico)", "pedido_real": "Qtd Pedida"}),
                            use_container_width=True,
                            hide_index=True,
                            column_config={
                                "SKU": st.column_config.TextColumn("🔑 SKU", width="small"),
                                "Produto (Histórico)": st.column_config.TextColumn("📦 Produto (Histórico)", width="large"),
                                "Qtd Pedida": st.column_config.NumberColumn("📊 Qtd Pedida", width="small"),
                            }
                        )
                    else:
                        st.warning(f"⚠️ Nenhuma linha `50.2` encontrada no arquivo **{arq_p.name}**.")
                        tem_erro_id = True
            elif any(a.name.lower().endswith(".txt") for a in arquivos_pedidos):
                st.error("⚠️ Não misture arquivos `.txt` (EDI i50) com planilhas Excel/CSV no mesmo envio.")
                tem_erro_id = True
            else:
            
                primeiro_arq = next(iter(arquivos_pedidos))
                primeiro_arq.seek(0)
                if primeiro_arq.name.lower().endswith(".csv"):
                    linha_hdr = primeiro_arq.readline().decode("utf-8-sig", errors="ignore")
                    primeiro_arq.seek(0)
                    sep_csv = ";" if linha_hdr.count(";") >= linha_hdr.count(",") else ","
                    try:
                        df_amostra = pd.read_csv(primeiro_arq, sep=sep_csv, dtype=str, encoding="utf-8-sig")
                    except Exception:
                        primeiro_arq.seek(0)
                        df_amostra = pd.read_csv(primeiro_arq, sep=sep_csv, dtype=str, encoding="latin-1")
                else:
                    df_amostra = pd.read_excel(primeiro_arq, dtype=str)
    
                df_amostra.columns = [str(c).replace("\xa0", " ").strip() for c in df_amostra.columns]
                cols_ped = list(df_amostra.columns)
    
                st.subheader("Mapeamento de Colunas")
                c1, c2, c3 = st.columns(3)
                with c1:
                    p_cod = st.selectbox("Coluna do SKU / CÓDIGO:", cols_ped, index=0, key=f"map_cod_{st.session_state.upload_key}")
                with c2:
                    idx_prod = 1 if len(cols_ped) > 1 else 0
                    p_prod = st.selectbox("Coluna do NOME DO PRODUTO:", cols_ped, index=idx_prod, key=f"map_prod_{st.session_state.upload_key}")
                with c3:
                    idx_qtd = 2 if len(cols_ped) > 2 else 0
                    p_qtd = st.selectbox("Coluna da QUANTIDADE PEDIDA:", cols_ped, index=idx_qtd, key=f"map_qtd_{st.session_state.upload_key}")

            texto_botao = "🚀 Importar Pedido" if len(arquivos_pedidos) == 1 else f"🚀 Enviar {len(arquivos_pedidos)} Pedidos para Conferência"

            _, col_btn_imp = st.columns((4, 1))
            if col_btn_imp.button(texto_botao, type="primary", use_container_width=True, disabled=tem_erro_id):    
                try:
                    df_existente = carregar_dados("cargas")
                    existentes_agora = df_existente["id_carga"].unique().tolist() if (not df_existente.empty and "id_carga" in df_existente.columns) else list()

                    novas_bases = list()
                    nomes_enviados = list()

                    for arq_item, id_carga_item in ids_informados:
                        if id_carga_item in existentes_agora:
                            st.error(f"🚫 BLOQUEADO! A carga '{id_carga_item}' já está cadastrada.")
                            st.stop()
                        if arq_item.name.lower().endswith(".txt"):
                            _, base_ped = extrair_itens_i50_txt(arq_item, mapa_nomes_sku)
                            base_ped.insert(0, "id_carga", id_carga_item)
                        else:
                        
                            arq_item.seek(0)
                            if arq_item.name.lower().endswith(".csv"):
                                linha_hdr_item = arq_item.readline().decode("utf-8-sig", errors="ignore")
                                arq_item.seek(0)
                                sep_csv_item = ";" if linha_hdr_item.count(";") >= linha_hdr_item.count(",") else ","
                                try:
                                    df_ped = pd.read_csv(arq_item, sep=sep_csv_item, dtype=str, encoding="utf-8-sig")
                                except Exception:
                                    arq_item.seek(0)
                                    df_ped = pd.read_csv(arq_item, sep=sep_csv_item, dtype=str, encoding="latin-1")
                            else:
                                df_ped = pd.read_excel(arq_item, dtype=str)
    
                            df_ped.columns = [str(c).replace("\xa0", " ").strip() for c in df_ped.columns]
                            qtd_limpa = (
                                df_ped[p_qtd].astype(str)
                                .str.replace("\xa0", "", regex=False)
                                .str.replace(".", "", regex=False)
                                .str.replace(",", ".", regex=False)
                                .str.strip()
                            )
    
                            base_ped = pd.DataFrame({
                                "id_carga": id_carga_item,
                                "codigo": df_ped[p_cod].astype(str).str.replace("\xa0", " ", regex=False).apply(limpar_texto),
                                "produto": df_ped[p_prod].astype(str).str.replace("\xa0", " ", regex=False).str.strip(),
                                "pedido_real": pd.to_numeric(qtd_limpa, errors="coerce").fillna(0).astype(int)
                            })
                        base_ped = base_ped[base_ped["codigo"] != ""]
                        base_ped = base_ped.groupby(["id_carga", "codigo", "produto"], as_index=False).sum()
                        base_ped["bipado"] = 0

                        novas_bases.append(base_ped)
                        nomes_enviados.append(id_carga_item)

                    df_novos_todos = pd.concat(novas_bases, ignore_index=True)

                    if not df_existente.empty and "id_carga" in df_existente.columns:
                        df_final = pd.concat([df_existente, df_novos_todos], ignore_index=True)
                    else:
                        df_final = df_novos_todos

                    salvar_dados(df_final, "cargas")

                    if len(nomes_enviados) == 1:
                        st.session_state.msg_sucesso_carga = f"✅ Carga '{nomes_enviados[0]}' enviada com sucesso! O conferente já pode iniciar a conferência."
                    else:
                        lista_str = ", ".join(nomes_enviados)
                        st.session_state.msg_sucesso_carga = f"✅ Cargas ({lista_str}) enviadas com sucesso! O conferente já pode iniciar a conferência."

                    st.session_state.upload_key += 1
                    st.rerun()
                except Exception as e:
                    st.error(f"Erro ao processar arquivo(s): {e}")

    with tabs_imp_obj[1]:
        col_ren_card, _ = st.columns((2.4, 1.6))
        with col_ren_card.container(border=True):
            st.markdown("<div style='font-size:0.95rem; font-weight:800; color:#141A16; margin-bottom:2px;'>✏️ Ajuste de Identificação da Carga</div>", unsafe_allow_html=True)
            st.caption("Corrija o número da carga ou pedido já liberado sem perder os itens importados nem os bipes já realizados.")
            df_cargas_ren = carregar_dados("cargas")
            if not df_cargas_ren.empty and "id_carga" in df_cargas_ren.columns:
                lista_cargas_ren = df_cargas_ren["id_carga"].dropna().unique().tolist()
                if lista_cargas_ren:
                    c_ren1, c_ren2, c_ren3 = st.columns((1.2, 1.5, 1.1), vertical_alignment="bottom")
                    carga_antiga = c_ren1.selectbox("Carga atual:", lista_cargas_ren, key="sel_renomear_carga")
                    novo_nome_input = c_ren2.text_input(
                        "Novo código / nome da carga:",
                        placeholder="Digite o novo ID...",
                        key="input_novo_nome_carga"
                    )
                    novo_nome_limpo = limpar_texto(novo_nome_input)

                    if c_ren3.button("💾 Salvar Novo Nome", type="primary", disabled=not bool(novo_nome_limpo)):
                        if novo_nome_limpo == carga_antiga:
                            st.warning("⚠️ O novo nome é igual ao nome atual.")
                        elif novo_nome_limpo in lista_cargas_ren:
                            st.error(f"🚫 BLOQUEADO! Já existe uma carga cadastrada com o nome '{novo_nome_limpo}'.")
                        else:
                            df_cargas_ren["id_carga"] = df_cargas_ren["id_carga"].astype(object)
                            df_cargas_ren.loc[df_cargas_ren["id_carga"] == carga_antiga, "id_carga"] = novo_nome_limpo
                            salvar_dados(df_cargas_ren, "cargas")

                            df_bipes_ren = carregar_dados("bipes")
                            if not df_bipes_ren.empty and "id_carga" in df_bipes_ren.columns:
                                df_bipes_ren["id_carga"] = df_bipes_ren["id_carga"].astype(object)
                                df_bipes_ren.loc[df_bipes_ren["id_carga"] == carga_antiga, "id_carga"] = novo_nome_limpo
                                salvar_dados(df_bipes_ren, "bipes")

                            st.session_state.toast_global = f"Carga '{carga_antiga}' renomeada para '{novo_nome_limpo}' com sucesso!"
                            st.session_state.pop("sel_renomear_carga", None)
                            st.session_state.pop("input_novo_nome_carga", None)
                            st.rerun()
                else:
                    st.info("Nenhuma carga cadastrada no momento.")
            else:
                st.info("Nenhuma carga cadastrada no momento.")

    if pode_excluir_imp:
        with tabs_imp_obj[2]:
            col_exc_card, _ = st.columns((1.8, 2.2))
            with col_exc_card.container(border=True):
                st.markdown("<div style='font-size:0.95rem; font-weight:800; color:#141A16; margin-bottom:2px;'>🗑️ Limpeza & Remoção de Carga</div>", unsafe_allow_html=True)
                st.caption("Remova cargas duplicadas, canceladas ou de teste da fila de conferência e do histórico de bipes.")
                df_cargas_ger = carregar_dados("cargas")
                if not df_cargas_ger.empty and "id_carga" in df_cargas_ger.columns:
                    lista_cargas_ex = df_cargas_ger["id_carga"].dropna().unique().tolist()
                    if lista_cargas_ex:
                        carga_para_excluir = st.selectbox("Selecione a carga que deseja apagar:", lista_cargas_ex, key="sel_excluir_carga")
                        confirmar_exclusao = st.checkbox(f"Confirmo que desejo excluir permanentemente a carga '{carga_para_excluir}' e todos os seus bipes.")

                        if st.button("🗑️ Excluir Carga Definitivamente", type="primary", disabled=not confirmar_exclusao):
                            df_cargas_restante = df_cargas_ger[df_cargas_ger["id_carga"] != carga_para_excluir]
                            if df_cargas_restante.empty:
                                df_cargas_restante = pd.DataFrame(columns=["id_carga", "codigo", "produto", "pedido_real", "bipado"])
                            salvar_dados(df_cargas_restante, "cargas")

                            df_bipes_ger = carregar_dados("bipes")
                            if not df_bipes_ger.empty and "id_carga" in df_bipes_ger.columns:
                                df_bipes_restante = df_bipes_ger[df_bipes_ger["id_carga"] != carga_para_excluir]
                                if df_bipes_restante.empty:
                                    df_bipes_restante = pd.DataFrame(columns=["data_hora", "id_carga", "etiqueta", "codigo_bipado", "codigo_vinculado", "tipo", "lote", "quantidade", "conferente"])
                                salvar_dados(df_bipes_restante, "bipes")

                            st.session_state.toast_global = f"Carga '{carga_para_excluir}' excluída com sucesso!"
                            st.session_state.pop("sel_excluir_carga", None)
                            st.rerun()
                    else:
                        st.info("Nenhuma carga cadastrada no momento.")
                else:
                    st.info("Nenhuma carga cadastrada no momento.")

elif aba == "📋 Gestão de Pedidos":
    st.markdown(
        """
        <div style="background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:6px solid #4CAF50; border-radius:12px; padding:14px 20px; margin-bottom:14px; box-shadow:0 4px 12px rgba(20,26,22,0.12);">
            <div style="display:flex; align-items:center; gap:10px;">
                <span style="background:#2E7D32; color:#FFFFFF; font-size:0.68rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.06em; text-transform:uppercase;">Controle de Expedição • Status de Conferência</span>
                <span style="color:#A5D6A7; font-size:0.78rem; font-weight:600;">Pendentes • 100% Conferidos • Lacre & Auditoria</span>
            </div>
            <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; margin-top:4px;">📋 Gestão de Pedidos: Conferidos x Pendentes</div>
            <div style="font-size:0.8rem; color:#D1DDD4; margin-top:2px;">Visão consolidada das cargas aguardando conferência e dos pedidos já bipados e auditados.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button("🔄 Atualizar Status"):
        limpar_cache_operacional()
        st.rerun()

    df_todas = carregar_dados("cargas")
    if df_todas.empty or "id_carga" not in df_todas.columns:
        st.info("Nenhuma carga cadastrada no sistema.")
        st.stop()

    df_todas["pedido_real"] = pd.to_numeric(df_todas["pedido_real"], errors="coerce").fillna(0).astype(int)
    df_todas["bipado"] = pd.to_numeric(df_todas["bipado"], errors="coerce").fillna(0).astype(int)

    df_bipes_datas = carregar_dados("bipes")
    ultimas_datas_carga = {}
    conferentes_por_carga = {}
    if not df_bipes_datas.empty and "id_carga" in df_bipes_datas.columns:
        for cid_b, grp_b in df_bipes_datas.groupby("id_carga", sort=False):
            if "data_hora" in grp_b.columns:
                datas_validas = [str(d).strip() for d in grp_b["data_hora"] if str(d).strip() and str(d).strip().upper() != "NAN"]
                if datas_validas:
                    ultimas_datas_carga[cid_b] = datas_validas[0].split()[0]
            if "conferente" in grp_b.columns:
                confs_validos = sorted(set(
                    limpar_texto(c) for c in grp_b["conferente"] if limpar_texto(c)
                ))
                if confs_validos:
                    conferentes_por_carga[cid_b] = ", ".join(confs_validos)

    lista_pendentes = list()
    lista_concluidas = list()

    df_plan_gp = carregar_dados("planejamento")
    mapa_validados_gp = {}
    mapa_nf_gp = {}
    if not df_plan_gp.empty:
        for _, r_p in df_plan_gp.iterrows():
            val_str = str(r_p.get("validado", "")).strip()
            nf_str = str(r_p.get("Nota Fiscal", "")).strip()
            for col_chave in ("Nº Pedido", "id_carga"):
                ped_p_str = str(r_p.get(col_chave, "")).strip()
                if not ped_p_str or ped_p_str.lower() in ("nan", "none"):
                    continue
                if val_str and val_str.lower() not in ("nan", "none", "null", "nao", "não"):
                    mapa_validados_gp[limpar_texto(ped_p_str)] = val_str
                if nf_str and nf_str.lower() not in ("nan", "none", "null", "-"):
                    mapa_nf_gp[ped_p_str] = nf_str
    for cid, grupo in df_todas.groupby("id_carga", sort=False):
        tot_ped = int(grupo["pedido_real"].sum())
        tot_bip = int(grupo["bipado"].sum())
        skus_ped = len(grupo[(grupo["pedido_real"] > 0) | (grupo["produto"].astype(str).str.contains(r"\[CORTADO:", regex=True))])
        falta = max(0, int((grupo["pedido_real"] - grupo["bipado"]).clip(lower=0).sum()))
        sobra = max(0, int((grupo["bipado"] - grupo["pedido_real"]).clip(lower=0).sum()))

        concluida_100 = verificar_carga_100_concluida(grupo)
        teve_corte = carga_possui_corte(grupo)
        selo_corte = " | ✂️ PEDIDO COM CORTE" if teve_corte else ""

        if concluida_100:
            data_conclusao = ultimas_datas_carga.get(cid, "Concluído via Corte" if teve_corte else "-")
            lista_concluidas.append({
                "Carga / Pedido": cid,
                "Nota Fiscal": next((nf_v for ped_k, nf_v in mapa_nf_gp.items() if limpar_texto(cid) == limpar_texto(ped_k) or bool(re.search(r"(?<!\d)" + re.escape(str(cid).strip()) + r"(?!\d)", ped_k))), "-"),
                "Qtd de SKUs": skus_ped,
                "Volumes Pedidos": tot_ped,
                "Volumes Bipados": tot_bip,
                "Conferido em": data_conclusao,
                "Conferido por": conferentes_por_carga.get(cid, "-"),
                "Lacre": obter_lacre_carga(grupo) or "-",
                "Situação": f"🟢 100% Conferida{selo_corte}",
                "Validação Final": next((f"✅ {val_v}" for ped_k, val_v in mapa_validados_gp.items() if limpar_texto(cid) == ped_k or bool(re.search(r"(?<![A-Z0-9])" + re.escape(limpar_texto(cid)) + r"(?![A-Z0-9])", ped_k))), "⏳ Aguardando Auditoria")
            })
        else:
            if tot_bip == 0:
                situacao = f"🔴 Não Iniciada{selo_corte}"
            elif sobra > 0:
                situacao = f"⚠️ Em Conferência (Falta: {falta} | Excedente: {sobra}){selo_corte}"
            else:
                situacao = f"🟡 Em Conferência (Faltam {falta} un.){selo_corte}"

            lista_pendentes.append({
                "Carga / Pedido": cid,
                "Nota Fiscal": next((nf_v for ped_k, nf_v in mapa_nf_gp.items() if limpar_texto(cid) == limpar_texto(ped_k) or bool(re.search(r"(?<!\d)" + re.escape(str(cid).strip()) + r"(?!\d)", ped_k))), "-"),
                "Qtd de SKUs": skus_ped,
                "Volumes Pedidos": tot_ped,
                "Volumes Bipados": tot_bip,
                "Falta Bipar": falta,
                "Situação": situacao
            })

    def _card_kpi_gestao(icone, titulo, valor, bg, borda, cor_tit, cor_val):
        return (
            f"<div style='background:{bg}; border:1px solid {borda}44; border-left:5px solid {borda}; "
            f"border-radius:12px; padding:12px 16px; margin-bottom:10px; box-shadow:0 3px 8px rgba(0,0,0,0.04);'>"
            f"<div style='font-size:0.75rem; font-weight:700; color:{cor_tit}; letter-spacing:0.02em;'>{icone} {titulo}</div>"
            f"<div style='font-size:1.75rem; font-weight:800; color:{cor_val}; margin-top:4px; line-height:1.1;'>{valor}</div>"
            f"</div>"
        )

    qtd_pend_gp = len(lista_pendentes)
    qtd_conc_gp = len(lista_concluidas)
    m1, m2, m3 = st.columns(3, gap="medium")
    m1.markdown(_card_kpi_gestao("📦", "Total de Cargas", qtd_pend_gp + qtd_conc_gp, "#FAF8F5", "#1B5E20", "#374151", "#141A16"), unsafe_allow_html=True)
    m2.markdown(_card_kpi_gestao("⏳", "Faltam Conferir", qtd_pend_gp, "#FFFBEB" if qtd_pend_gp > 0 else "#F8FAFC", "#D97706", "#92400E", "#78350F"), unsafe_allow_html=True)
    m3.markdown(_card_kpi_gestao("✅", "Conferidos (100%)", qtd_conc_gp, "#ECFDF5", "#059669", "#065F46", "#064E3B"), unsafe_allow_html=True)

    st.divider()
    abas_gp_titulos = [
        "📋 1. Painel Geral",
        "🔍 2. Consultar Itens & Cortes"
    ]
    mostrar_aba_baixa_gp = (st.session_state.perfil_usuario in ("ADMIN", "GERENTE", "SUPERVISOR", "ANALISTA")) and bool(lista_pendentes)
    if mostrar_aba_baixa_gp:
        abas_gp_titulos.append("✅ 3. Conferência Automática")

    tabs_gp_obj = st.tabs(abas_gp_titulos)

    with tabs_gp_obj[0]:
        st.markdown(
            """
            <div style="background:#FFFBEB; border:1px solid rgba(217,119,6,0.35); border-left:5px solid #D97706; border-radius:10px; padding:9px 14px; margin:4px 0 8px 0; display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:0.95rem; font-weight:800; color:#78350F;">⏳ Pedidos Aguardando Conferir</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        if lista_pendentes:
            renderizar_tabela_wms(
                pd.DataFrame(lista_pendentes),
                "gestao_pendentes",
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Carga / Pedido": st.column_config.TextColumn("📦 Carga / Pedido", width="medium"),
                    "Nota Fiscal": st.column_config.TextColumn("🧾 Nota Fiscal", width="small"),
                    "Qtd de SKUs": st.column_config.NumberColumn("🏷️ SKUs", width="small"),
                    "Volumes Pedidos": st.column_config.NumberColumn("📋 Pedidos", width="small"),
                    "Volumes Bipados": st.column_config.NumberColumn("✅ Bipados", width="small"),
                    "Falta Bipar": st.column_config.NumberColumn("⚠️ Falta Bipar", width="small"),
                    "Situação": st.column_config.TextColumn("🚦 Situação", width="medium"),
                }
            )
        else:
            st.success("🎉 Nenhuma carga pendente! Todas as cargas cadastradas já foram conferidas.")

        st.markdown(
            """
            <div style="background:#ECFDF5; border:1px solid rgba(5,150,105,0.35); border-left:5px solid #059669; border-radius:10px; padding:9px 14px; margin:14px 0 8px 0; display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:0.95rem; font-weight:800; color:#064E3B;">✅ Pedidos Conferidos (100% Concluídos)</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        if lista_concluidas:
            renderizar_tabela_wms(
                pd.DataFrame(lista_concluidas),
                "gestao_concluidas",
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Carga / Pedido": st.column_config.TextColumn("📦 Carga / Pedido", width="medium"),
                    "Nota Fiscal": st.column_config.TextColumn("🧾 Nota Fiscal", width="small"),
                    "Qtd de SKUs": st.column_config.NumberColumn("🏷️ SKUs", width="small"),
                    "Volumes Pedidos": st.column_config.NumberColumn("📋 Pedidos", width="small"),
                    "Volumes Bipados": st.column_config.NumberColumn("✅ Bipados", width="small"),
                    "Conferido em": st.column_config.TextColumn("📅 Conferido em", width="small"),
                    "Conferido por": st.column_config.TextColumn("👤 Conferido por", width="medium"),
                    "Lacre": st.column_config.TextColumn("🔒 Lacre", width="small"),
                    "Situação": st.column_config.TextColumn("🚦 Situação", width="medium"),
                    "Validação Final": st.column_config.TextColumn("🛡️ Validação Final", width="medium"),
                }
            )
        else:
            st.info("Nenhuma carga atingiu 100% de conclusão ainda.")

    with tabs_gp_obj[1]:
        with st.container(border=True):
            st.markdown("<div style='font-size:0.95rem; font-weight:800; color:#141A16; margin-bottom:6px;'>🔍 Consultar Itens e Quantidades de uma Carga</div>", unsafe_allow_html=True)
            lista_cargas_consulta = df_todas["id_carga"].unique().tolist()
            carga_detalhe = st.selectbox("Selecione a carga para visualizar o pedido:", lista_cargas_consulta, key="sel_detalhe_status")
            
            df_det = df_todas[df_todas["id_carga"] == carga_detalhe].copy()
            df_det = df_det[(df_det["pedido_real"] > 0) | (df_det["produto"].astype(str).str.contains(r"\[CORTADO:", regex=True))]

            linhas_pedido = list()
            itens_cortados_edicao = {}

            for _, r in df_det.iterrows():
                prod_raw = str(r["produto"])
                if "[CORTADO:" in prod_raw.upper():
                    desc_limpa = re.split(r"\s*\[CORTADO:", prod_raw, flags=re.IGNORECASE)[0].strip()
                    trecho_corte = re.split(r"\[CORTADO:", prod_raw, flags=re.IGNORECASE)[-1].rstrip("]").strip()
                    if re.search(r"\|\s*MOTIVO\s*:", trecho_corte, flags=re.IGNORECASE):
                        partes = re.split(r"\|\s*MOTIVO\s*:", trecho_corte, maxsplit=1, flags=re.IGNORECASE)
                        qtd_corte_str = partes[0].strip()
                        motivo_info = partes[1].strip()
                    else:
                        qtd_corte_str = trecho_corte
                        motivo_info = ""

                    try:
                        nums = [int(n.strip()) for n in qtd_corte_str.split("->")]
                        qtd_cortada_num = max(0, nums[0] - nums[1]) if len(nums) == 2 else qtd_corte_str
                    except Exception:
                        qtd_cortada_num = qtd_corte_str

                    corte_info = f"✂️ {qtd_cortada_num}"
                    itens_cortados_edicao[f"{r['codigo']} - {desc_limpa} ({qtd_corte_str})"] = {
                        "codigo": r["codigo"],
                        "desc_limpa": desc_limpa,
                        "qtd_corte_str": qtd_corte_str,
                        "motivo_atual": motivo_info
                    }
                else:
                    desc_limpa = prod_raw
                    corte_info = ""
                    motivo_info = ""

                linhas_pedido.append({
                    "SKU": r["codigo"],
                    "Descrição": desc_limpa,
                    "Quantidade": int(r["pedido_real"]),
                    "Corte": corte_info,
                    "Motivo do Corte": motivo_info
                })

            if linhas_pedido:
                st.dataframe(pd.DataFrame(linhas_pedido), use_container_width=True, hide_index=True)
                df_bipes_consulta = carregar_dados("bipes")
                df_bipes_carga_sel = pd.DataFrame()
                if not df_bipes_consulta.empty and "id_carga" in df_bipes_consulta.columns:
                    df_bipes_carga_sel = df_bipes_consulta[df_bipes_consulta["id_carga"].apply(limpar_texto) == limpar_texto(carga_detalhe)].copy()

                if df_bipes_carga_sel.empty:
                    df_bipes_hist_consulta = carregar_dados("bipes_historico")
                    if not df_bipes_hist_consulta.empty and "id_carga" in df_bipes_hist_consulta.columns:
                        df_bipes_carga_sel = df_bipes_hist_consulta[df_bipes_hist_consulta["id_carga"].apply(limpar_texto) == limpar_texto(carga_detalhe)].copy()

                if not df_bipes_carga_sel.empty:
                    if "quantidade" in df_bipes_carga_sel.columns:
                        df_bipes_carga_sel["quantidade"] = pd.to_numeric(df_bipes_carga_sel["quantidade"], errors="coerce").fillna(0).astype(int)

                    st.markdown("---")
                    c_rel_etq1, c_rel_etq2 = st.columns((2.5, 1.5), vertical_alignment="center")
                    c_rel_etq1.markdown(f"🏷️ **Relatório de Etiquetas e Lotes Bipados:** `{len(df_bipes_carga_sel)}` registro(s) encontrado(s) para a carga **{carga_detalhe}**.")

                    buf_rel_etq = io.BytesIO()
                    with pd.ExcelWriter(buf_rel_etq, engine="openpyxl") as writer:
                        pd.DataFrame(linhas_pedido).to_excel(writer, index=False, sheet_name="Resumo_Itens_Pedido")
                        df_bipes_carga_sel.to_excel(writer, index=False, sheet_name="Etiquetas_e_Lotes_Bipados")

                    c_rel_etq2.download_button(
                        label="📥 Baixar Relatório de Etiquetas e Lotes (.xlsx)",
                        data=buf_rel_etq.getvalue(),
                        file_name=f"etiquetas_lotes_{carga_detalhe}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True,
                        key=f"btn_dl_etq_gestao_{carga_detalhe}"
                    )

                    with st.expander("👁️ Visualizar Etiquetas e Lotes Bipados na Tela"):
                        st.dataframe(df_bipes_carga_sel, use_container_width=True, hide_index=True)                

                if itens_cortados_edicao and tem_permissao("✂️ Gerar e Editar Cortes"):
                    st.markdown("---")
                    st.markdown("**✏️ Editar Motivo do Corte**")
                    item_edit_label = st.selectbox(
                        "Selecione o item cortado para alterar o motivo:",
                        list(itens_cortados_edicao.keys()),
                        key="sel_edit_motivo_corte"
                    )
                    dados_edit = itens_cortados_edicao[item_edit_label]
                    novo_motivo_corte = st.text_input(
                        "Novo motivo / observação do corte:",
                        value=dados_edit["motivo_atual"],
                        placeholder="Digite o novo motivo do corte...",
                        key=f"input_edit_motivo_{carga_detalhe}_{dados_edit['codigo']}"
                    )
                    if st.button("💾 Salvar Novo Motivo do Corte", type="primary", key="btn_salvar_motivo_corte"):
                        df_banco_edit_corte = carregar_dados("cargas")
                        filtro_ed = (df_banco_edit_corte["id_carga"] == carga_detalhe) & (df_banco_edit_corte["codigo"].apply(limpar_texto) == limpar_texto(dados_edit["codigo"]))
                        if filtro_ed.any():
                            idx_ed = df_banco_edit_corte.index[filtro_ed][0]
                            motivo_novo_limpo = novo_motivo_corte.strip()
                            if motivo_novo_limpo:
                                nova_tag = f" [CORTADO: {dados_edit['qtd_corte_str']} | Motivo: {motivo_novo_limpo}]"
                            else:
                                nova_tag = f" [CORTADO: {dados_edit['qtd_corte_str']}]"
                            df_banco_edit_corte.at[idx_ed, "produto"] = dados_edit["desc_limpa"] + nova_tag
                            salvar_dados(df_banco_edit_corte, "cargas")
                            st.session_state.toast_global = "Motivo do corte atualizado com sucesso!"
                            st.rerun()
            else:
                st.info("Nenhum item encontrado neste pedido.")

    if mostrar_aba_baixa_gp:
        with tabs_gp_obj[2]:
            with st.container(border=True):
                st.markdown("<div style='font-size:0.95rem; font-weight:800; color:#141A16; margin-bottom:2px;'>✅ Administrativo: Concluir Carga 100% Automaticamente</div>", unsafe_allow_html=True)
                st.caption("Confira abaixo os SKUs e quantidades da carga antes de concluir sua conferência.")
                opcoes_baixa = [item["Carga / Pedido"] for item in lista_pendentes]
                c_bx1, c_bx2 = st.columns((2, 1))
                carga_baixa = c_bx1.selectbox("Selecione a carga pendente para concluir:", opcoes_baixa, key="sel_baixa_manual_gp")
                lacre_baixa = c_bx2.text_input("Lacre (Opcional):", placeholder="Ex: 123456", key="in_lacre_baixa_gp")

                df_itens_bx = df_todas[df_todas["id_carga"] == carga_baixa].copy()
                df_itens_bx = df_itens_bx[(df_itens_bx["pedido_real"] > 0) | (df_itens_bx["bipado"] > 0)]
                if not df_itens_bx.empty:
                    df_prev_bx = pd.DataFrame({
                        "SKU": df_itens_bx["codigo"],
                        "Produto": df_itens_bx["produto"],
                        "Qtd Pedida": df_itens_bx["pedido_real"],
                        "Qtd Bipado": df_itens_bx["bipado"],
                        "Falta": (df_itens_bx["pedido_real"] - df_itens_bx["bipado"]).clip(lower=0)
                    })
                    st.dataframe(df_prev_bx, use_container_width=True, hide_index=True)

                conf_baixa = st.checkbox(f"Confirmo que desejo marcar a carga '{carga_baixa}' como 100% conferida agora.", key="chk_baixa_manual_gp")

                if st.button("✅ Marcar Carga como 100% Conferida", type="primary", disabled=not conf_baixa, key="btn_baixa_manual_gp"):
                    df_banco_bx = carregar_dados("cargas")
                    mask_bx = df_banco_bx["id_carga"] == carga_baixa
                    if mask_bx.any():
                        df_banco_bx.loc[mask_bx, "bipado"] = pd.to_numeric(df_banco_bx.loc[mask_bx, "pedido_real"], errors="coerce").fillna(0).astype(int)
                        if lacre_baixa.strip():
                            if "lacre" not in df_banco_bx.columns:
                                df_banco_bx["lacre"] = ""
                            df_banco_bx["lacre"] = df_banco_bx["lacre"].astype(object)
                            df_banco_bx.loc[mask_bx, "lacre"] = limpar_texto(lacre_baixa)
                        salvar_dados(df_banco_bx, "cargas")

                        df_bipes_bx = carregar_dados("bipes")
                        agora_bx = datetime.now(FUSO_BR).strftime("%d/%m/%Y %H:%M:%S")
                        reg_bx = pd.DataFrame([{
                            "data_hora": agora_bx,
                            "id_carga": carga_baixa,
                            "etiqueta": "BAIXA-MANUAL",
                            "codigo_bipado": "TODOS",
                            "codigo_vinculado": "TODOS",
                            "tipo": "CONCLUSAO MANUAL",
                            "lote": "-",
                            "quantidade": int(pd.to_numeric(df_banco_bx.loc[mask_bx, "pedido_real"], errors="coerce").fillna(0).sum()),
                            "conferente": st.session_state.nome_usuario
                        }])
                        df_bipes_bx = pd.concat([reg_bx, df_bipes_bx], ignore_index=True) if not df_bipes_bx.empty else reg_bx
                        salvar_dados(df_bipes_bx, "bipes")

                        st.session_state.toast_global = f"Carga '{carga_baixa}' concluída 100% e movida para Conferidas!"
                        st.rerun()
            
elif aba == "📦 Conferência dos Pedidos":
    st.title("📦 Conferência dos Pedidos")

    df_todas_cargas = carregar_dados("cargas")
    
    if df_todas_cargas.empty or "id_carga" not in df_todas_cargas.columns:
        st.warning("Nenhuma carga disponível no momento. Aguarde a liberação do administrativo.")
        st.stop()

    cargas_pendentes_conf = []
    for cid_check, grupo_check in df_todas_cargas.groupby("id_carga", sort=False):
        concluida_check = verificar_carga_100_concluida(grupo_check)
        lacre_check = obter_lacre_carga(grupo_check)
        if not concluida_check or not lacre_check:
            cargas_pendentes_conf.append(cid_check)

    if not cargas_pendentes_conf:
        st.success("🎉 **Parabéns! Todas as cargas importadas já foram 100% conferidas e lacradas!**")
        st.info("Quando o administrativo importar um novo pedido, ele aparecerá automaticamente aqui.")
        st.stop()

    carga_selecionada = st.selectbox("Selecione a Carga Pendente para Conferir:", cargas_pendentes_conf)
    df_plan_conf = carregar_dados("planejamento")
    if not df_plan_conf.empty and "Nº Pedido" in df_plan_conf.columns and "Notificação" in df_plan_conf.columns:
        df_plan_conf["Nº Pedido"] = df_plan_conf["Nº Pedido"].apply(limpar_texto)
        df_plan_conf["Notificação"] = df_plan_conf["Notificação"].astype(str).str.strip()
        login_conf_nt = st.session_state.get("login_usuario", "")
        nome_conf_nt = st.session_state.get("nome_usuario", "")
        carga_alvo_limpa = limpar_texto(carga_selecionada)

        def extrair_notifs_conf(row_p):
            ped_plan_txt = limpar_texto(row_p.get("Nº Pedido", ""))
            id_carga_plan_txt = limpar_texto(row_p.get("id_carga", ""))
            txt_nt = str(row_p.get("Notificação", "")).strip()
            if not txt_nt or txt_nt.lower() in ("nan", "none", "null"):
                return list()

            # Aceita notificação geral (sem pedido) ou que contenha o número do pedido/carga
            eh_geral = (not ped_plan_txt and not id_carga_plan_txt) or ped_plan_txt == "GERAL"
            bate_carga = False
            if carga_alvo_limpa:
                if carga_alvo_limpa in ped_plan_txt or (ped_plan_txt and ped_plan_txt in carga_alvo_limpa):
                    bate_carga = True
                elif carga_alvo_limpa in id_carga_plan_txt or (id_carga_plan_txt and id_carga_plan_txt in carga_alvo_limpa):
                    bate_carga = True

            if not eh_geral and not bate_carga:
                return list()

            login_u_c = limpar_texto(login_conf_nt)
            nome_u_c = limpar_texto(nome_conf_nt)
            minhas_c = list()
            for parte in txt_nt.split(" || "):
                p_limpa = parte.strip()
                if not p_limpa:
                    continue
                lidos_c = set()
                if "[LIDO:" in p_limpa:
                    trecho_l = p_limpa.split("[LIDO:").pop(1).split("]").pop(0)
                    lidos_c = {limpar_texto(u) for u in trecho_l.split(",") if limpar_texto(u)}
                if login_u_c in lidos_c or nome_u_c in lidos_c:
                    continue
                if "[PARA:" not in p_limpa:
                    minhas_c.append(p_limpa)
                else:
                    destino = limpar_texto(p_limpa.split("[PARA:").pop(1).split("]").pop(0))
                    if destino in ("TODOS", "CONFERENTE", "CONFERENTES", login_u_c, nome_u_c):
                        minhas_c.append(p_limpa)
            return minhas_c

        lista_alertas_conf = list()
        for idx_nc, row_nc in df_plan_conf.iterrows():
            for msg_bruta_nc in extrair_notifs_conf(row_nc):
                lista_alertas_conf.append((idx_nc, row_nc, msg_bruta_nc))

        if lista_alertas_conf:
            with st.container(border=True):
                st.error(f"🔔 **ATENÇÃO NESTA CARGA ({carga_selecionada}) — {len(lista_alertas_conf)} notificação(ões):**")
                for i_nc, (idx_nc, row_nc, msg_bruta_nc) in enumerate(lista_alertas_conf):
                    cc_txt, cc_btn = st.columns((4, 1), vertical_alignment="center")
                    msg_nc = re.sub(r"^\[PARA:\s*[^\]]+\]\s*", "", msg_bruta_nc).strip()
                    msg_nc = re.sub(r"\s*\[LIDO:\s*[^\]]+\]", "", msg_nc).strip().replace("(DE: ", "(")
                    cc_txt.markdown(
                        f"📌 <span style='color: #0D3B16; font-weight: bold;'>{msg_nc}</span>",
                        unsafe_allow_html=True
                    )
                    if cc_btn.button("✔️ Marcar como Lido", key=f"btn_ler_notif_conf_{idx_nc}_{i_nc}", use_container_width=True):
                        df_plan_conf["Notificação"] = df_plan_conf["Notificação"].fillna("").astype(object)
                        partes_c = [x.strip() for x in str(df_plan_conf.at[idx_nc, "Notificação"]).split(" || ") if x.strip()]
                        if msg_bruta_nc in partes_c:
                            idx_mc = partes_c.index(msg_bruta_nc)
                            if "[PARA: TODOS]" in msg_bruta_nc.upper() or "[PARA: CONFERENTE" in msg_bruta_nc.upper():
                                leitor_c = limpar_texto(login_conf_nt)
                                if "[LIDO:" in msg_bruta_nc:
                                    base_c, resto_c = msg_bruta_nc.split("[LIDO:", 1)
                                    lidos_at_c = resto_c.split("]", 1).pop(0).strip()
                                    novos_lidos_c = f"{lidos_at_c}, {leitor_c}" if lidos_at_c else leitor_c
                                    partes_c[idx_mc] = f"{base_c.strip()} [LIDO: {novos_lidos_c}]"
                                else:
                                    partes_c[idx_mc] = f"{msg_bruta_nc} [LIDO: {leitor_c}]"
                            else:
                                partes_c.remove(msg_bruta_nc)
                        df_plan_conf.at[idx_nc, "Notificação"] = " || ".join(partes_c)
                        salvar_dados(df_plan_conf[COLUNAS_PLANEJAMENTO], "planejamento")
                        st.toast("✔️ Notificação confirmada como lida!", icon="✔️")
                        st.rerun()
    
    df_carga_selecionada_atual = df_todas_cargas[df_todas_cargas["id_carga"] == carga_selecionada]
    if verificar_carga_100_concluida(df_carga_selecionada_atual):
        st.success("✅ Conferência realizada com sucesso!")
        lacre_atual_conf = obter_lacre_carga(df_carga_selecionada_atual)
        if lacre_atual_conf:
            st.info(f"🔒 **Lacre Registrado:** {lacre_atual_conf}")
        with st.container(border=True):
            c_lac1, c_lac2 = st.columns([3, 1], vertical_alignment="bottom")
            novo_lacre_conf = c_lac1.text_input(
                "🔒 Número do Lacre:",
                value="",
                placeholder="Digite ou bipe o número do lacre...",
                key=f"input_lacre_conf_{carga_selecionada}"
            )
            if c_lac2.button("💾 Salvar Lacre", type="primary", use_container_width=True, key=f"btn_lacre_conf_{carga_selecionada}"):
                if novo_lacre_conf.strip():
                    salvar_lacre_carga(carga_selecionada, novo_lacre_conf)
                    st.toast(f"🔒 Lacre '{limpar_texto(novo_lacre_conf)}' salvo com sucesso!", icon="🔒")
                    st.rerun()
                else:
                    st.error("⚠️ Digite o número do lacre antes de salvar.")


    if "etiqueta_validada" not in st.session_state:
        st.session_state.etiqueta_validada = ""
    if "erro_etiqueta" not in st.session_state:
        st.session_state.erro_etiqueta = ""
    if "pendencia_substituicao" not in st.session_state:
        st.session_state.pendencia_substituicao = None

    def concluir_gravacao(etiq_atual, sku_bipado, sku_destino, lote_limpo, qtd_final, obs_tipo):
        _ler_planilha_com_cache.clear()
        df_bipes_check = conn.read(worksheet="bipes", ttl=0).dropna(how="all")
        df_bipes_check = padronizar_df_maiusculo(df_bipes_check) if not df_bipes_check.empty else pd.DataFrame(columns=["data_hora", "id_carga", "etiqueta", "codigo_bipado", "codigo_vinculado", "tipo", "lote", "quantidade", "conferente"])

        if not df_bipes_check.empty and "etiqueta" in df_bipes_check.columns:
            dup = (df_bipes_check["id_carga"] == carga_selecionada) & (df_bipes_check["etiqueta"].apply(limpar_texto) == limpar_texto(etiq_atual))
            if dup.any():
                st.error(f"🚫 BLOQUEADO! A etiqueta '{etiq_atual}' já foi registrada!")
                st.stop()

        df_banco = conn.read(worksheet="cargas", ttl=0).dropna(how="all")
        df_banco = padronizar_df_maiusculo(df_banco)
        filtro = (df_banco["id_carga"] == carga_selecionada) & (df_banco["codigo"].apply(limpar_texto) == limpar_texto(sku_destino))

        bipes_carga_atual = df_bipes_check[df_bipes_check["id_carga"] == carga_selecionada].copy() if not df_bipes_check.empty else pd.DataFrame()
        col_vinc_b = "codigo_vinculado" if "codigo_vinculado" in bipes_carga_atual.columns else "codigo"
        soma_real_sku = 0
        if not bipes_carga_atual.empty and col_vinc_b in bipes_carga_atual.columns:
            mask_sku_b = bipes_carga_atual[col_vinc_b].apply(limpar_texto) == limpar_texto(sku_destino)
            soma_real_sku = int(pd.to_numeric(bipes_carga_atual.loc[mask_sku_b, "quantidade"], errors="coerce").fillna(0).sum())

        if filtro.any():
            idx = df_banco.index[filtro][0]
            qtd_pedida_item = int(pd.to_numeric(df_banco.at[idx, "pedido_real"], errors="coerce") or 0)
            novo_total_real = soma_real_sku + qtd_final

            if novo_total_real > qtd_pedida_item:
                st.error("🚫 BLOQUEADO! A quantidade informada ultrapassa o saldo permitido para este SKU neste pedido. Verifique com o administrativo.")
                st.stop()

            df_banco.at[idx, "bipado"] = novo_total_real
            if obs_tipo == "SUBSTITUIDO":
                desc_atual = str(df_banco.at[idx, "produto"])
                tag_sub = f" [Subst. p/ {sku_bipado}]"
                if tag_sub not in desc_atual:
                    df_banco.at[idx, "produto"] = desc_atual + tag_sub
        else:
            nova_linha = pd.DataFrame([{
                "id_carga": carga_selecionada,
                "codigo": limpar_texto(sku_bipado),
                "produto": "⚠️ ITEM EXTRA (Fora do Pedido)",
                "pedido_real": 0,
                "bipado": soma_real_sku + qtd_final
            }])
            df_banco = pd.concat([df_banco, nova_linha], ignore_index=True)

        agora_br = datetime.now(FUSO_BR).strftime("%d/%m/%Y %H:%M:%S")
        novo_bipe = pd.DataFrame([{
            "data_hora": agora_br,
            "id_carga": carga_selecionada,
            "etiqueta": limpar_texto(etiq_atual),
            "codigo_bipado": limpar_texto(sku_bipado),
            "codigo_vinculado": limpar_texto(sku_destino),
            "tipo": obs_tipo,
            "lote": limpar_texto(lote_limpo),
            "quantidade": qtd_final,
            "conferente": st.session_state.nome_usuario
        }])
        df_bipes_atualizado = pd.concat([novo_bipe, df_bipes_check], ignore_index=True)
        salvar_dados(df_bipes_atualizado, "bipes")
        salvar_dados(df_banco, "cargas")

        st.session_state.etiqueta_validada = ""
        st.session_state.pendencia_substituicao = None
        st.toast(f"✅ Etiqueta {etiq_atual} salva com sucesso! (+{qtd_final} un.)", icon="📦")
        st.rerun()

    def validar_etiqueta():
        etiq = st.session_state.input_etiqueta.strip()
        if not etiq:
            return

        df_bipes = carregar_dados("bipes")
        ja_existe = False

        if not df_bipes.empty and "etiqueta" in df_bipes.columns and "id_carga" in df_bipes.columns:
            filtro_dup = (df_bipes["id_carga"] == carga_selecionada) & (df_bipes["etiqueta"].apply(limpar_texto) == limpar_texto(etiq))
            if filtro_dup.any():
                ja_existe = True

        if ja_existe:
            st.session_state.erro_etiqueta = f"🚫 BLOQUEADO! A etiqueta '{etiq}' JÁ FOI BIPADA nesta carga. Não é possível prosseguir com ela."
            st.session_state.etiqueta_validada = ""
            st.session_state.input_etiqueta = ""
        else:
            st.session_state.erro_etiqueta = ""
            st.session_state.etiqueta_validada = etiq
            st.session_state.pendencia_substituicao = None
            st.session_state.input_etiqueta = ""

    if not st.session_state.etiqueta_validada:
        if st.session_state.erro_etiqueta:
            st.error(st.session_state.erro_etiqueta)

        st.text_input(
            "1º ETIQUETA (Bipe ou Digite):",
            key="input_etiqueta",
            on_change=validar_etiqueta,
            placeholder="Bipe ou digite o código da etiqueta..."
        )
        st.button("✔️ Verificar Etiqueta", on_click=validar_etiqueta, type="primary", use_container_width=True)

    else:
        st.success(f"✅ Etiqueta Liberada: **{st.session_state.etiqueta_validada}**")
        
        if st.button("🔄 Trocar / Cancelar esta Etiqueta"):
            st.session_state.etiqueta_validada = ""
            st.session_state.pendencia_substituicao = None
            st.rerun()

        st.divider()

        if st.session_state.pendencia_substituicao is not None:
            dados_sub = st.session_state.pendencia_substituicao
            st.warning(f"⚠️ **SKU Não Encontrado no Pedido:** O código **{dados_sub['sku']}** ({dados_sub['qtd']} un.) não consta na lista original.")
            st.write("O que você deseja fazer com este registro?")

            df_carga_atual = df_todas_cargas[df_todas_cargas["id_carga"] == carga_selecionada].copy()
            itens_originais = df_carga_atual[pd.to_numeric(df_carga_atual["pedido_real"]) > 0]

            if not itens_originais.empty:
                opcoes_dict = {
                    f"{limpar_texto(row['codigo'])} - {row['produto']}": limpar_texto(row['codigo'])
                    for _, row in itens_originais.iterrows()
                }
                escolha_label = st.selectbox("Se for substituição, selecione o item original:", list(opcoes_dict.keys()))
                sku_escolhido = opcoes_dict[escolha_label]

                c1, c2 = st.columns(2)
                with c1:
                    if st.button("🔁 Confirmar Substituição", type="primary", use_container_width=True):
                        concluir_gravacao(
                            dados_sub["etiq"],
                            dados_sub["sku"],
                            sku_escolhido,
                            dados_sub["lote"],
                            dados_sub["qtd"],
                            "SUBSTITUIDO"
                        )
                with c2:
                    if st.button("➕ Registrar como Item Extra", use_container_width=True):
                        concluir_gravacao(
                            dados_sub["etiq"],
                            dados_sub["sku"],
                            dados_sub["sku"],
                            dados_sub["lote"],
                            dados_sub["qtd"],
                            "ITEM EXTRA"
                        )
            else:
                if st.button("➕ Registrar como Item Extra", type="primary", use_container_width=True):
                    concluir_gravacao(
                        dados_sub["etiq"],
                        dados_sub["sku"],
                        dados_sub["sku"],
                        dados_sub["lote"],
                        dados_sub["qtd"],
                        "ITEM EXTRA"
                    )

            if st.button("🔙 Voltar e Digitar SKU Correto", use_container_width=True):
                st.session_state.pendencia_substituicao = None
                st.rerun()

        else:
            with st.form("form_itens_etiqueta", clear_on_submit=True):
                sku_in = st.text_input(
                    "2º SKU / Código do Produto (Bipe ou Digite):", 
                    placeholder="Bipe ou digite o SKU..."
                )
                lote_in = st.text_input(
                    "3º LOTE (Bipe ou Digite):", 
                    placeholder="Bipe ou digite o Lote..."
                )
                qtd_in = st.text_input(
                    "4º QUANTIDADE (Bipe ou Digite):", 
                    value="",
                    placeholder="Bipe ou digite a quantidade..."
                )

                confirmar = st.form_submit_button("✅ SALVAR E FINALIZAR ETIQUETA", type="primary", use_container_width=True)

                if confirmar:
                    sku_limpo = sku_in.strip()
                    lote_limpo = lote_in.strip() if lote_in.strip() else "SEM LOTE"
                    qtd_texto = qtd_in.strip()
                    etiq_atual = st.session_state.etiqueta_validada

                    if not sku_limpo:
                        st.error("⚠️ O campo SKU é obrigatório!")
                    elif not qtd_texto.isdigit() or int(qtd_texto) <= 0:
                        st.error("⚠️ A Quantidade é obrigatória e precisa ser um número inteiro maior que zero!")
                    else:
                        qtd_final = int(qtd_texto)
                        df_banco = carregar_dados("cargas")
                        filtro_existe = (df_banco["id_carga"] == carga_selecionada) & (df_banco["codigo"].apply(limpar_texto) == limpar_texto(sku_limpo))

                        if filtro_existe.any():
                            concluir_gravacao(etiq_atual, sku_limpo, sku_limpo, lote_limpo, qtd_final, "NORMAL")
                        else:
                            st.session_state.pendencia_substituicao = {
                                "etiq": etiq_atual,
                                "sku": sku_limpo,
                                "lote": lote_limpo,
                                "qtd": qtd_final
                            }
                            st.rerun()

    st.divider()
    
    if st.button("↩️ Desfazer Última Etiqueta Registrada", use_container_width=True):
        df_bipes = carregar_dados("bipes")
        if not df_bipes.empty and "id_carga" in df_bipes.columns:
            bipes_carga = df_bipes[df_bipes["id_carga"] == carga_selecionada]
            if not bipes_carga.empty:
                ultimo_registro = bipes_carga.iloc[0]
                idx_bipe = bipes_carga.index[0]
                
                ult_etiq = str(ultimo_registro["etiqueta"])
                col_alvo = "codigo_vinculado" if "codigo_vinculado" in ultimo_registro else "codigo"
                ult_sku_alvo = limpar_texto(ultimo_registro[col_alvo])
                ult_qtd = int(ultimo_registro["quantidade"])

                df_banco = carregar_dados("cargas")
                filtro = (df_banco["id_carga"] == carga_selecionada) & (df_banco["codigo"].apply(limpar_texto) == ult_sku_alvo)

                if filtro.any():
                    idx_prod = df_banco.index[filtro][0]
                    nova_qtd = max(0, int(df_banco.at[idx_prod, "bipado"]) - ult_qtd)
                    df_banco.at[idx_prod, "bipado"] = nova_qtd
                    salvar_dados(df_banco, "cargas")

                df_bipes = df_bipes.drop(idx_bipe)
                if df_bipes.empty:
                    df_bipes = pd.DataFrame(columns=["data_hora", "id_carga", "etiqueta", "codigo_bipado", "codigo_vinculado", "tipo", "lote", "quantidade", "conferente"])
                salvar_dados(df_bipes, "bipes")
                st.warning(f"↩️ Etiqueta '{ult_etiq}' ({ult_qtd}x) foi estornada e liberada novamente!")
                st.rerun()

    st.subheader("Últimas Etiquetas Conferidas")
    df_bipes_vis = carregar_dados("bipes")
    if not df_bipes_vis.empty and "id_carga" in df_bipes_vis.columns:
        df_carga_bipes = df_bipes_vis[df_bipes_vis["id_carga"] == carga_selecionada].copy()
        if "quantidade" in df_carga_bipes.columns:
            df_carga_bipes["quantidade"] = pd.to_numeric(df_carga_bipes["quantidade"], errors="coerce").fillna(0).astype(int)

        if st.session_state.get("perfil_usuario") == "ADMIN" and not df_carga_bipes.empty:
            c_adm_1, _ = st.columns((1.5, 3.5), vertical_alignment="center")
            buf_etq_xlsx = io.BytesIO()
            with pd.ExcelWriter(buf_etq_xlsx, engine="openpyxl") as writer:
                df_carga_bipes.to_excel(writer, index=False, sheet_name="Etiquetas_Bipadas")
            c_adm_1.download_button(
                label="📥 Baixar Excel (.xlsx)",
                data=buf_etq_xlsx.getvalue(),
                file_name=f"etiquetas_bipadas_{carga_selecionada}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        if tem_permissao("👁️ Ver Conferência Completa (Supervisão)"):
            renderizar_tabela_wms(df_carga_bipes, "conf_bipes_sup", use_container_width=True, hide_index=True, height=385)
        else:
            renderizar_tabela_wms(df_carga_bipes.head(10), "conf_bipes_op", use_container_width=True, hide_index=True)

elif aba == "📈 Painel de Acompanhamento":
    st.markdown(
        """
        <div style="background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:6px solid #4CAF50; border-radius:12px; padding:14px 20px; margin-bottom:14px; box-shadow:0 4px 12px rgba(20,26,22,0.12);">
            <div style="display:flex; align-items:center; gap:10px;">
                <span style="background:#2E7D32; color:#FFFFFF; font-size:0.68rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.06em; text-transform:uppercase;">Monitoramento de Pátio • Tempo Real</span>
                <span style="color:#A5D6A7; font-size:0.78rem; font-weight:600;">Conferência • Progresso • Lacre & Cortes</span>
            </div>
            <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; margin-top:4px;">📈 Painel de Acompanhamento</div>
            <div style="font-size:0.8rem; color:#D1DDD4; margin-top:2px;">Acompanhe em tempo real a evolução da bipagem por carga, registre o número do lacre e confira itens pendentes.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    df_todas_cargas = carregar_dados("cargas")
    if df_todas_cargas.empty:
        st.info("Nenhuma carga cadastrada.")
        st.stop()

    c_sel_pa, c_btn_pa, _ = st.columns((2.0, 1.0, 3.0), vertical_alignment="bottom")
    carga_selecionada = c_sel_pa.selectbox("Selecione a Carga:", df_todas_cargas["id_carga"].unique().tolist(), key="sel_carga_painel")
    if c_btn_pa.button("🔄 Atualizar Dados", type="primary"):
        limpar_cache_operacional()
        st.rerun()

    df = df_todas_cargas[df_todas_cargas["id_carga"] == carga_selecionada].copy()
    df["pedido_real"] = pd.to_numeric(df["pedido_real"]).astype(int)
    df["bipado"] = pd.to_numeric(df["bipado"]).astype(int)
    df["Falta Bipar"] = df["pedido_real"] - df["bipado"]

    if carga_possui_corte(df):
        st.warning(f"✂️ **ATENÇÃO:** Este pedido possui **CORTE** registrado: **{extrair_detalhes_corte(df)}**")

    total_pedido = int(df["pedido_real"].sum())
    total_bipado = int(df["bipado"].sum())
    total_falta = max(0, df[df["Falta Bipar"] > 0]["Falta Bipar"].sum())

    def _card_kpi_painel(icone, titulo, valor, bg, borda, cor_tit, cor_val):
        return (
            f"<div style='background:{bg}; border:1px solid {borda}44; border-left:5px solid {borda}; "
            f"border-radius:12px; padding:12px 16px; margin-bottom:10px; box-shadow:0 3px 8px rgba(0,0,0,0.04);'>"
            f"<div style='font-size:0.75rem; font-weight:700; color:{cor_tit}; letter-spacing:0.02em;'>{icone} {titulo}</div>"
            f"<div style='font-size:1.75rem; font-weight:800; color:{cor_val}; margin-top:4px; line-height:1.1;'>{valor:,}</div>"
            f"</div>"
        ).replace(",", ".")

    val_falta_int = int(total_falta)
    cor_falta_bg = "#ECFDF5" if val_falta_int == 0 else "#FEF2F2"
    cor_falta_bd = "#059669" if val_falta_int == 0 else "#DC2626"
    cor_falta_tt = "#065F46" if val_falta_int == 0 else "#991B1B"
    cor_falta_vl = "#064E3B" if val_falta_int == 0 else "#7F1D1D"

    c1, c2, c3 = st.columns(3, gap="medium")
    c1.markdown(_card_kpi_painel("📦", "Total do Pedido", int(total_pedido), "#FAF8F5", "#1B5E20", "#374151", "#141A16"), unsafe_allow_html=True)
    c2.markdown(_card_kpi_painel("✅", "Total Já Bipado", int(total_bipado), "#F0F9FF", "#0284C7", "#075985", "#0C4A6E"), unsafe_allow_html=True)
    c3.markdown(_card_kpi_painel("⏳" if val_falta_int > 0 else "🎉", "Falta Bipar", val_falta_int, cor_falta_bg, cor_falta_bd, cor_falta_tt, cor_falta_vl), unsafe_allow_html=True)

    progresso = min(1.0, total_bipado / total_pedido) if total_pedido > 0 else (1.0 if verificar_carga_100_concluida(df) else 0)
    st.progress(progresso, text=f"Progresso: {int(progresso * 100)}%")

    lacre_atual_painel = obter_lacre_carga(df)
    if verificar_carga_100_concluida(df):
        st.success("✅ Carga 100% concluída!")
        with st.container(border=True):
            cp_lac1, cp_lac2, _ = st.columns((2.0, 0.8, 2.2), vertical_alignment="bottom")
            novo_lacre_painel = cp_lac1.text_input(
                "🔒 Número do Lacre da Carga:",
                value="",
                placeholder="Digite o número do lacre...",
                key=f"input_lacre_painel_{carga_selecionada}"
            )
            if cp_lac2.button("💾 Salvar Lacre", type="primary", key=f"btn_lacre_painel_{carga_selecionada}"):
                if novo_lacre_painel.strip():
                    salvar_lacre_carga(carga_selecionada, novo_lacre_painel)
                    st.success(f"🔒 Lacre '{limpar_texto(novo_lacre_painel)}' registrado com sucesso!")
                    st.rerun()
                else:
                    st.error("⚠️ Digite o número do lacre antes de salvar.")
    elif lacre_atual_painel:
        st.info(f"🔒 **Lacre Registrado:** {lacre_atual_painel}")

    st.subheader("⚠️ Itens Pendentes")
    pendentes = df[df["Falta Bipar"] > 0][["codigo", "produto", "pedido_real", "bipado", "Falta Bipar"]]
    if pendentes.empty:
        st.success("🎉 Todos os itens do pedido foram bipados!")
    else:
        st.dataframe(pendentes, use_container_width=True, hide_index=True)
        
        if tem_permissao("✂️ Gerar e Editar Cortes"):
            with st.expander("✂️ Administrativo: Gerar Corte em Item Pendente"):
                st.caption("Use esta opção quando um item do pedido foi cortado (totalmente ou parcialmente) e não será embarcado.")
                opcoes_corte = {
                    f"{row['codigo']} - {row['produto']} (Pedido atual: {row['pedido_real']} | Bipado: {row['bipado']})": row['codigo']
                    for _, row in pendentes.iterrows()
                }
                item_corte_label = st.selectbox("Selecione o item para registrar corte:", list(opcoes_corte.keys()))
                sku_corte = opcoes_corte[item_corte_label]
                
                linha_alvo_corte = df[df["codigo"] == sku_corte].iloc[0]
                qtd_atual_ped = int(linha_alvo_corte["pedido_real"])
                qtd_atual_bip = int(linha_alvo_corte["bipado"])
    
                nova_qtd_autorizada = st.number_input(
                    f"Nova quantidade final após o corte (mínimo {qtd_atual_bip}, máximo {qtd_atual_ped - 1}):",
                    min_value=qtd_atual_bip,
                    max_value=max(qtd_atual_bip, qtd_atual_ped - 1),
                    value=qtd_atual_bip,
                    step=1
                )
    
                motivo_corte = st.text_input(
                    "Motivo / Observação do Corte (Opcional):",
                    placeholder="Ex: Falta em estoque, avaria no lote, corte comercial..."
                )
    
                confirma_corte = st.checkbox(
                    f"Confirmo o corte do SKU '{sku_corte}' de {qtd_atual_ped} para {nova_qtd_autorizada} unidades (o pedido ficará marcado com corte)."
                )
    
                if st.button("✂️ Confirmar Corte no Pedido", type="primary", disabled=not confirma_corte):
                    df_banco_corte = carregar_dados("cargas")
                    filtro_corte = (df_banco_corte["id_carga"] == carga_selecionada) & (df_banco_corte["codigo"].apply(limpar_texto) == limpar_texto(sku_corte))
                    if filtro_corte.any():
                        idx_ct = df_banco_corte.index[filtro_corte][0]
                        df_banco_corte.at[idx_ct, "pedido_real"] = int(nova_qtd_autorizada)
                        desc_antiga = str(df_banco_corte.at[idx_ct, "produto"])
                        motivo_limpo = motivo_corte.strip()
                        if motivo_limpo:
                            tag_corte = f" [CORTADO: {qtd_atual_ped} -> {int(nova_qtd_autorizada)} | Motivo: {motivo_limpo}]"
                        else:
                            tag_corte = f" [CORTADO: {qtd_atual_ped} -> {int(nova_qtd_autorizada)}]"
                        if "[CORTADO:" not in desc_antiga:
                            df_banco_corte.at[idx_ct, "produto"] = desc_antiga + tag_corte
                        else:
                            base_nome = desc_antiga.split(" [CORTADO:")[0]
                            df_banco_corte.at[idx_ct, "produto"] = base_nome + tag_corte
    
                        salvar_dados(df_banco_corte, "cargas")
                        st.success(f"✂️ Corte registrado com sucesso! O pedido '{carga_selecionada}' agora está sinalizado com corte.")
                        st.rerun()

    sobras = df[df["Falta Bipar"] < 0].copy()
    if not sobras.empty:
        sobras["Qtd Excedente"] = sobras["bipado"] - sobras["pedido_real"]
        st.subheader("🚨 Itens Bipados a Mais / Fora do Pedido")
        st.dataframe(sobras[["codigo", "produto", "pedido_real", "bipado", "Qtd Excedente"]], use_container_width=True, hide_index=True)

elif aba == "✅ Auditoria e Ajustes":
    st.markdown(
        """
        <div style="background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:6px solid #4CAF50; border-radius:12px; padding:14px 20px; margin-bottom:14px; box-shadow:0 4px 12px rgba(20,26,22,0.12);">
            <div style="display:flex; align-items:center; gap:10px;">
                <span style="background:#2E7D32; color:#FFFFFF; font-size:0.68rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.06em; text-transform:uppercase;">Auditoria & Qualidade • Fechamento de Carga</span>
                <span style="color:#A5D6A7; font-size:0.78rem; font-weight:600;">Pedido • Bipagem • Lotes • Retorno Cliente</span>
            </div>
            <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; margin-top:4px;">✅ Validação Final: Pedido x Bipado x Cliente x Lotes</div>
            <div style="font-size:0.8rem; color:#D1DDD4; margin-top:2px;">Conferência cruzada entre pedido planejado, etiquetas bipadas, lotes e retorno do cliente.</div>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown(
        """
        <style>
        section[data-testid="stFileUploaderDropzone"] {
            background-color: rgba(255, 255, 255, 0.45) !important;
            border: 1.5px dashed rgba(27, 94, 32, 0.45) !important;
            border-radius: 14px !important;
            padding: 14px !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    st.markdown(
        """
        <style>
        section[data-testid="stMain"] button[data-testid="stBaseButton-primary"] {
            background-color: #1F2922 !important;
            border: 1px solid #4CAF50 !important;
            border-radius: 20px !important;
            min-height: 38px !important;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12) !important;
            transition: all 0.15s ease !important;
        }
        section[data-testid="stMain"] button[data-testid="stBaseButton-primary"] p {
            color: #FFFFFF !important;
            font-weight: 600 !important;
            font-size: 0.85rem !important;
        }
        section[data-testid="stMain"] button[data-testid="stBaseButton-primary"]:hover {
            background-color: #1B5E20 !important;
            transform: translateY(-1px) !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    

    df_todas_cargas = carregar_dados("cargas")
    if df_todas_cargas.empty:
        st.info("Nenhuma carga cadastrada.")
        st.stop()

    df_plan_aud = carregar_dados("planejamento")
    cargas_ja_validadas = set()
    if not df_plan_aud.empty and "validado" in df_plan_aud.columns:
        for _, r_pa in df_plan_aud.iterrows():
            v_str = str(r_pa.get("validado", "")).strip()
            if v_str and v_str.lower() not in ["nan", "none", "null", "nao", "não"]:
                for col_aud_k in ("id_carga", "Nº Pedido"):
                    val_k = limpar_texto(r_pa.get(col_aud_k, ""))
                    if val_k:
                        cargas_ja_validadas.add(val_k)
                        for tok in re.findall(r"[A-Z0-9-]+", val_k):
                            cargas_ja_validadas.add(tok)
                
    todas_cargas_lista = df_todas_cargas["id_carga"].unique().tolist()
    eh_gestao_aud = st.session_state.get("perfil_usuario", "") in ("ADMIN", "GERENTE", "SUPERVISOR", "ANALISTA")
    mostrar_validadas = False
    if eh_gestao_aud:
        mostrar_validadas = st.checkbox("👁️ Mostrar também cargas já validadas", value=False)
    cargas_disponiveis_aud = todas_cargas_lista if mostrar_validadas else [c for c in todas_cargas_lista if limpar_texto(c) not in cargas_ja_validadas]
    eh_gestao_arq_aud = st.session_state.perfil_usuario in ("ADMIN", "GERENTE", "SUPERVISOR")
    pode_corrigir_aud = tem_permissao("↩️ Estornar Etiquetas e Corrigir Lotes") and bool(cargas_disponiveis_aud)
    mostrar_baixa_lote = bool(cargas_disponiveis_aud and st.session_state.perfil_usuario == "ADMIN")

    abas_aud_titulos = ["🔍 1. Validação Final"]
    if pode_corrigir_aud:
        abas_aud_titulos.append("🛠️ 2. Corrigir Lote / Estornar")
    if mostrar_baixa_lote:
        abas_aud_titulos.append("✅ 3. Auditoria em Massa")
    if eh_gestao_arq_aud:
        abas_aud_titulos.append("🗄️ 4. Arquivar Histórico")

    tabs_aud_obj = st.tabs(abas_aud_titulos)
    idx_tab_aud = 0

    with tabs_aud_obj[idx_tab_aud]:
        if not cargas_disponiveis_aud:
            st.success("🎉 Todas as cargas cadastradas já foram validadas!")
        else:
            def extrair_retorno_i51_txt(arq_txt):
                arq_txt.seek(0)
                raw_bytes = arq_txt.read()
                try:
                    conteudo = raw_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    conteudo = raw_bytes.decode("latin-1", errors="ignore")

                info_hdr = {"pedido_edi": "", "placa": "", "data_conf": ""}
                registros = []
                sku_atual = ""

                for linha in conteudo.splitlines():
                    if linha.startswith("51.0") and len(linha) >= 139:
                        info_hdr["pedido_edi"] = limpar_texto(linha[130:139])
                        m_dt = re.search(r"\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}", linha)
                        if m_dt:
                            info_hdr["data_conf"] = m_dt.group(0)
                        m_pl = re.search(r"[A-Z]{3}[0-9][A-Z0-9][0-9]{2}", linha[140:])
                        if m_pl:
                            info_hdr["placa"] = m_pl.group(0)                    
                    elif linha.startswith("51.2") and len(linha) >= 45:
                        sku_atual = limpar_texto(linha[8:28])
                        it_nums = (n for n in linha[33:105].split() if n.isdigit())
                        b1_num = next(it_nums, "")
                        b2_num = next(it_nums, "")
                        qtd_at = int(round(int(b2_num[12:28]) / 10000)) if len(b2_num) >= 28 else (int(round(int(b1_num[:12]) / 10000)) if len(b1_num) >= 12 else 0)
                        if sku_atual:
                            registros.append({"codigo": sku_atual, "informado_cliente": qtd_at, "lote_cli": ""})
                    elif linha.startswith("51.3") and sku_atual:
                        m_lote = re.search(r"\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2}\s*\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2}\s*([A-Za-z0-9\-/]+)", linha)
                        lote_v = limpar_texto(m_lote.group(1)) if m_lote else (limpar_texto(linha[105:135]) if len(linha) > 105 else "")
                        if lote_v:
                            registros.append({"codigo": sku_atual, "informado_cliente": 0, "lote_cli": lote_v})

                return info_hdr, pd.DataFrame(registros)            
            col_card_aud, _ = st.columns((2.5, 1.5))
            with col_card_aud.container(border=True):
                col_aud_esq, col_aud_dir = st.columns((0.95, 1.45), gap="medium", vertical_alignment="top")
                with col_aud_esq:
                    carga_selecionada = st.selectbox("Selecione a carga para auditar:", cargas_disponiveis_aud, key="sel_carga_aud_val")

                with col_aud_dir:
                    arq_cliente = st.file_uploader("Retorno do operador / cliente (Excel, CSV ou TXT i51):", type=["xlsx", "xls", "csv", "txt"], key="up_cli_aud")
            chave_aud_atual = f"{carga_selecionada}|{arq_cliente.name if arq_cliente else ''}|{arq_cliente.size if arq_cliente else 0}"
            if st.session_state.get("_chave_aud_anterior") != chave_aud_atual:
                st.session_state.pop("relatorio_final", None)
                st.session_state["_chave_aud_anterior"] = chave_aud_atual
                    

            df_carga_aud = df_todas_cargas[df_todas_cargas["id_carga"] == carga_selecionada]
            if carga_possui_corte(df_carga_aud):
                st.warning(f"✂️ **OBSERVAÇÃO:** Este pedido foi gerado/finalizado **COM CORTE**: **{extrair_detalhes_corte(df_carga_aud)}**")

            carga_ja_encerrada = limpar_texto(carga_selecionada) in cargas_ja_validadas
            if carga_ja_encerrada:
                st.info("🔒 **Carga já validada e encerrada:** correções de lote, quantidade e estornos estão bloqueados para preservar o histórico.")
                if st.session_state.get("perfil_usuario", "") in ("ADMIN", "GERENTE", "SUPERVISOR"):
                    if st.button("🔓 Reabrir Carga para Correção (Exclusivo Gestão)", key="btn_reabrir_auditoria"):
                        df_p_reab = carregar_dados("planejamento")
                        if not df_p_reab.empty and "id_carga" in df_p_reab.columns and "validado" in df_p_reab.columns:
                            df_p_reab["validado"] = df_p_reab["validado"].astype(object)
                            df_p_reab.loc[df_p_reab["id_carga"].apply(limpar_texto) == limpar_texto(carga_selecionada), "validado"] = ""
                            salvar_dados(df_p_reab, "planejamento")
                            limpar_cache_operacional()
                            st.warning(f"🔓 Carga **{carga_selecionada}** reaberta pela gestão para ajustes!")
                            st.rerun()

            if arq_cliente:
                eh_txt_i51 = arq_cliente.name.lower().endswith(".txt")
                if eh_txt_i51:
                    hdr_i51, df_cli_i51 = extrair_retorno_i51_txt(arq_cliente)
                    c_lote = "LOTE_EDI_I51"
                    skus_i51_unicos = int(df_cli_i51["codigo"].nunique()) if not df_cli_i51.empty else 0
                    vol_i51_tot = int(df_cli_i51["informado_cliente"].sum()) if not df_cli_i51.empty else 0
                    ped_edi_v = hdr_i51["pedido_edi"] or "—"
                    placa_edi_v = hdr_i51["placa"] or "—"
                    dt_edi_v = hdr_i51["data_conf"] or "—"

                    col_card_i51, _ = st.columns((2.5, 1.5))
                    with col_card_i51.container(border=False):
                        st.markdown(
                            """
                            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:8px;">
                                <div style="display:flex; align-items:center; gap:8px;">
                                    <span style="background:#1B5E20; color:#FFFFFF; font-size:0.70rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.04em;">📄 RETORNO EDI (i51)</span>
                                    <span style="color:#141A16; font-size:0.84rem; font-weight:700;">Leitura concluída com sucesso</span>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                        k_i1, k_i2, k_i3, k_i4 = st.columns(4, gap="small")
                        k_i1.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>📦 Pedido EDI</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{ped_edi_v}</div></div>", unsafe_allow_html=True)
                        k_i2.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🚛 Placa</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{placa_edi_v}</div></div>", unsafe_allow_html=True)
                        k_i3.markdown(f"<div style='background:#FFFFFF; border:1px solid #DCE5DE; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#5A665D; text-transform:uppercase;'>🕒 Conferido em</div><div style='font-size:0.86rem; font-weight:800; color:#141A16; margin-top:2px;'>{dt_edi_v}</div></div>", unsafe_allow_html=True)
                        k_i4.markdown(f"<div style='background:#E8F5E9; border:1px solid #66BB6A; border-radius:8px; padding:7px 9px;'><div style='font-size:0.65rem; font-weight:700; color:#1B5E20; text-transform:uppercase;'>🏷️ Volume Retorno</div><div style='font-size:0.86rem; font-weight:800; color:#1B5E20; margin-top:2px;'>{skus_i51_unicos} SKU(s) • {vol_i51_tot:,} un.</div></div>".replace(",", "."), unsafe_allow_html=True)
                    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)                
                else:                
                    df_cli = pd.read_csv(arq_cliente, sep=None, engine="python", dtype=str) if arq_cliente.name.lower().endswith(".csv") else pd.read_excel(arq_cliente, dtype=str)
                    cols_cli = list(df_cli.columns)
    
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        c_cod = st.selectbox("Coluna do SKU / CÓDIGO (Cliente):", cols_cli)
                    with c2:
                        c_qtd = st.selectbox("Coluna da QUANTIDADE (Cliente):", cols_cli)
                    with c3:
                        c_lote = st.selectbox("Coluna do LOTE (Cliente):", ["(Não informar lote)"] + cols_cli)

                _, col_btn_gerar_aud = st.columns((4.4, 1.0))
                if col_btn_gerar_aud.button("🔍 Iniciar Validação", type="primary", use_container_width=True):
                    if eh_txt_i51:
                        df_cli_prep = df_cli_i51.copy()
                    else:
                        df_cli_prep = pd.DataFrame({
                            "codigo": df_cli[c_cod].apply(limpar_texto),
                            "informado_cliente": pd.to_numeric(df_cli[c_qtd], errors="coerce").fillna(0).astype(int),
                            "lote_cli": df_cli[c_lote].apply(limpar_texto) if c_lote != "(Não informar lote)" else "N/I"
                        })
                    df_cli_prep = df_cli_prep[df_cli_prep["codigo"] != ""]

                    base_cli_qtd = df_cli_prep.groupby("codigo", as_index=False)["informado_cliente"].sum()
                    base_cli_lotes = df_cli_prep.groupby("codigo")["lote_cli"].apply(
                        lambda x: ", ".join(sorted(set(v for v in x if v and v != "NAN")))
                    ).reset_index().rename(columns={"lote_cli": "Lotes Cliente"})
                    base_cli = pd.merge(base_cli_qtd, base_cli_lotes, on="codigo", how="left")

                    df_bipes_all = carregar_dados("bipes")
                    if not df_bipes_all.empty and "id_carga" in df_bipes_all.columns:
                        bipes_carga = df_bipes_all[df_bipes_all["id_carga"] == carga_selecionada].copy()
                        col_sku_bipe = "codigo_vinculado" if "codigo_vinculado" in bipes_carga.columns else "codigo"
                        bipes_carga[col_sku_bipe] = bipes_carga[col_sku_bipe].apply(limpar_texto)
                        bipes_carga["lote"] = bipes_carga["lote"].apply(limpar_texto)

                        lotes_conf = bipes_carga.groupby(col_sku_bipe)["lote"].apply(
                            lambda x: ", ".join(sorted(set(v for v in x if v and v != "NAN")))
                        ).reset_index().rename(columns={col_sku_bipe: "codigo", "lote": "Lotes Conferente"})
                    else:
                        lotes_conf = pd.DataFrame(columns=["codigo", "Lotes Conferente"])

                    df_conferencia = df_todas_cargas[df_todas_cargas["id_carga"] == carga_selecionada].copy()
                    df_conferencia["codigo"] = df_conferencia["codigo"].apply(limpar_texto)
                    df_conferencia["pedido_real"] = pd.to_numeric(df_conferencia["pedido_real"]).astype(int)
                    df_conferencia["bipado"] = pd.to_numeric(df_conferencia["bipado"]).astype(int)

                    df_validacao = pd.merge(df_conferencia[["codigo", "produto", "pedido_real", "bipado"]], base_cli, on="codigo", how="outer")
                    df_validacao = pd.merge(df_validacao, lotes_conf, on="codigo", how="left")

                    df_validacao["produto"] = df_validacao["produto"].fillna("⚠️ ITEM APENAS NO ARQUIVO DO CLIENTE")
                    df_validacao["pedido_real"] = df_validacao["pedido_real"].fillna(0).astype(int)
                    df_validacao["bipado"] = df_validacao["bipado"].fillna(0).astype(int)
                    df_validacao["informado_cliente"] = df_validacao["informado_cliente"].fillna(0).astype(int)
                    df_validacao["Lotes Conferente"] = df_validacao["Lotes Conferente"].fillna("-")
                    df_validacao["Lotes Cliente"] = df_validacao["Lotes Cliente"].fillna("-")

                    def validar_linha(row):
                        pedido = row["pedido_real"]
                        bipado = row["bipado"]
                        cliente = row["informado_cliente"]
                        l_conf = row["Lotes Conferente"]
                        l_cli = row["Lotes Cliente"]
                        prod_str = str(row["produto"])
                        item_cortado = "[CORTADO:" in prod_str

                        lote_divergente = False
                        if c_lote != "(Não informar lote)" and l_conf != "-" and l_cli != "-" and l_conf != l_cli:
                            lote_divergente = True

                        tag_corte_status = " [✂️ ITEM COM CORTE]" if item_cortado else ""
                        
                        if "⚠️ ITEM APENAS NO ARQUIVO DO CLIENTE" in prod_str:
                            return f"🚨 ITEM FORA DO PEDIDO (Consta apenas no retorno do operador/cliente){tag_corte_status}"
                        if pedido == bipado == cliente:
                            if lote_divergente:
                                return f"⚠️ QTD OK, MAS LOTE DIVERGENTE (Conferente x Cliente){tag_corte_status}"
                            return f"✅ CORRETO (100% Validado){tag_corte_status}"
                        elif pedido == bipado and cliente != pedido:
                            return f"⚠️ ERRO NO ARQUIVO DO CLIENTE (Pedido e físico batem, cliente informou diferente){tag_corte_status}"
                        elif pedido != cliente and bipado == cliente:
                            return f"⚠️ DIVERGÊNCIA NO PEDIDO (Bipado bate com cliente, mas difere do seu pedido){tag_corte_status}"
                        elif pedido == cliente and bipado != cliente:
                            return f"❌ DIVERGÊNCIA FÍSICA (Cliente informou igual ao pedido, mas bipagem divergiu){tag_corte_status}"
                        else:
                            return f"🚨 DIVERGÊNCIA GERAL (Os três números estão diferentes){tag_corte_status}"

                    df_validacao["Dif. Pedido x Bipado"] = df_validacao["bipado"] - df_validacao["pedido_real"]
                    df_validacao["Dif. Cliente x Bipado"] = df_validacao["bipado"] - df_validacao["informado_cliente"]
                    df_validacao["Status Validação"] = df_validacao.apply(validar_linha, axis=1)

                    st.session_state.relatorio_final = df_validacao

            if "relatorio_final" in st.session_state:
                df_res = st.session_state.relatorio_final
                st.divider()

                total_skus = len(df_res)
                ok_skus = len(df_res[df_res["Status Validação"].str.contains("✅")])
                erro_skus = total_skus - ok_skus

                def _card_kpi_aud(icone, titulo, valor, bg, borda, cor_tit, cor_val):
                    return (
                        f"<div style='background:{bg}; border:1px solid {borda}44; border-left:5px solid {borda}; "
                        f"border-radius:12px; padding:12px 16px; margin-bottom:10px; box-shadow:0 3px 8px rgba(0,0,0,0.04);'>"
                        f"<div style='font-size:0.75rem; font-weight:700; color:{cor_tit}; letter-spacing:0.02em;'>{icone} {titulo}</div>"
                        f"<div style='font-size:1.75rem; font-weight:800; color:{cor_val}; margin-top:4px; line-height:1.1;'>{valor}</div>"
                        f"</div>"
                    )

                m1, m2, m3 = st.columns(3, gap="medium")
                m1.markdown(_card_kpi_aud("📦", "Total de Produtos", total_skus, "#FAF8F5", "#1B5E20", "#374151", "#141A16"), unsafe_allow_html=True)
                m2.markdown(_card_kpi_aud("✅", "Produtos 100% Corretos", ok_skus, "#ECFDF5", "#059669", "#065F46", "#064E3B"), unsafe_allow_html=True)
                m3.markdown(_card_kpi_aud("🚨" if erro_skus > 0 else "🎉", "Produtos com Divergência", erro_skus, "#FEF2F2" if erro_skus > 0 else "#F8FAFC", "#DC2626" if erro_skus > 0 else "#64748B", "#991B1B" if erro_skus > 0 else "#475569", "#7F1D1D" if erro_skus > 0 else "#1E293B"), unsafe_allow_html=True)

                apenas_erros = st.checkbox("Mostrar apenas itens com divergência")
                df_exibir = df_res[~df_res["Status Validação"].str.contains("✅")] if apenas_erros else df_res

                def _cor_linha_aud(row_a):
                    st_a = str(row_a.get("Status Validação", ""))
                    if "✅" in st_a:
                        bg_a = "#DCFCE7"
                    elif "⚠️" in st_a:
                        bg_a = "#FEF9C3"
                    else:
                        bg_a = "#FEE2E2"
                    return [f"background-color: {bg_a}; color: #111827;" for _ in row_a]

                st.dataframe(df_exibir.style.apply(_cor_linha_aud, axis=1), use_container_width=True, hide_index=True)

                df_bipes_rel = carregar_dados("bipes")
                df_bipes_carga = df_bipes_rel[df_bipes_rel["id_carga"] == carga_selecionada] if not df_bipes_rel.empty else pd.DataFrame()

                buffer_relatorio = io.BytesIO()
                with pd.ExcelWriter(buffer_relatorio, engine="openpyxl") as writer:
                    df_res.to_excel(writer, index=False, sheet_name="Validacao_Final")
                    if not df_bipes_carga.empty:
                        df_bipes_carga.to_excel(writer, index=False, sheet_name="Etiquetas_e_Lotes")

                ja_esta_validada = limpar_texto(carga_selecionada) in cargas_ja_validadas
                if ja_esta_validada:
                    st.info(f"✅ Esta carga (**{carga_selecionada}**) já foi validada e liberada para expedição.")
                elif erro_skus > 0:
                    st.error(f"🚫 Validação bloqueada: existem **{erro_skus} produto(s) com divergência** no cruzamento acima. Corrija antes de liberar o pedido.")

                col_btn_dl_aud, _, col_btn_val_aud = st.columns((1.8, 1.4, 2.0), vertical_alignment="center")
                with col_btn_dl_aud:
                    st.download_button(
                        label="📥 Baixar Relatório Completo em Excel (.xlsx)",
                        data=buffer_relatorio.getvalue(),
                        file_name=f"validacao_{carga_selecionada}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

                btn_validar_clicado = False
                if not ja_esta_validada:
                    with col_btn_val_aud:
                        btn_validar_clicado = st.button("✅ Validar Pedido e Liberar para Expedição", type="primary", use_container_width=True, disabled=(erro_skus > 0))

                if btn_validar_clicado:
                    df_plan_salvar = carregar_dados("planejamento")
                    agora_val = datetime.now(FUSO_BR).strftime("%d/%m/%Y %H:%M")
                    carimbo_val = f"Validado por {st.session_state.nome_usuario} ({agora_val})"

                    if df_plan_salvar.empty or "id_carga" not in df_plan_salvar.columns:
                        df_plan_salvar = pd.DataFrame(columns=["id_carga", "cliente", "transportadora", "placa", "data_carregamento", "status", "observacoes", "validado"])

                    if "validado" not in df_plan_salvar.columns:
                        df_plan_salvar["validado"] = ""

                    df_plan_salvar["validado"] = df_plan_salvar["validado"].astype(object)
                    cid_aud_limpo = limpar_texto(carga_selecionada)
                    padrao_aud = r"(?<![A-Z0-9])" + re.escape(cid_aud_limpo) + r"(?![A-Z0-9])"
                    mask_p = (
                        (df_plan_salvar["id_carga"].apply(limpar_texto) == cid_aud_limpo) |
                        df_plan_salvar["Nº Pedido"].apply(limpar_texto).str.contains(padrao_aud, regex=True, na=False)
                    )

                    if mask_p.any():
                        df_plan_salvar.loc[mask_p, "validado"] = carimbo_val
                    else:
                        nova_linha_p = {col: "" for col in df_plan_salvar.columns}
                        nova_linha_p["id_carga"] = carga_selecionada
                        nova_linha_p["status"] = "🟢 Carregado / Liberado"
                        nova_linha_p["validado"] = carimbo_val
                        df_plan_salvar = pd.concat([df_plan_salvar, pd.DataFrame([nova_linha_p])], ignore_index=True)

                    salvar_dados(df_plan_salvar, "planejamento")
                    limpar_cache_operacional()
                    st.session_state.toast_global = f"Pedido '{carga_selecionada}' validado e liberado para expedição!"
                    st.rerun()

    if pode_corrigir_aud:
        idx_tab_aud += 1
        with tabs_aud_obj[idx_tab_aud]:
            with st.container(border=True):
                st.markdown("<div style='font-size:0.95rem; font-weight:800; color:#141A16; margin-bottom:6px;'>🛠️ Corrigir Lote / Quantidade ou Estornar Etiqueta</div>", unsafe_allow_html=True)
                col_aj_esq_top, col_aj_dir_top = st.columns((2.2, 1.5), gap="large", vertical_alignment="top")
                with col_aj_esq_top:
                    c_sel_c, c_sel_e = st.columns((0.9, 1.5), gap="small")
                    carga_ajuste_aud = c_sel_c.selectbox("Selecione a carga:", cargas_disponiveis_aud, key="sel_carga_aud_ajuste")

                if limpar_texto(carga_ajuste_aud) in cargas_ja_validadas:
                    st.info("🔒 Esta carga já está validada. Reabra-a na aba **Validação Final** caso precise fazer ajustes.")
                else:
                    df_bipes_adm = carregar_dados("bipes")
                    if not df_bipes_adm.empty and "id_carga" in df_bipes_adm.columns:
                        bipes_da_carga = df_bipes_adm[df_bipes_adm["id_carga"] == carga_ajuste_aud].copy()
                        if not bipes_da_carga.empty:
                            opcoes_etiq = {}
                            for idx_row, r in bipes_da_carga.iterrows():
                                etiq_str = limpar_texto(r["etiqueta"])
                                sku_str = limpar_texto(r["codigo_bipado"])
                                lote_str = limpar_texto(r["lote"])
                                qtd_str = str(int(float(r["quantidade"]))) if pd.notna(r["quantidade"]) else "0"
                                label = f"Etiqueta: {etiq_str} | SKU: {sku_str} | Lote: {lote_str} | Qtd: {qtd_str}"
                                opcoes_etiq[label] = idx_row

                            escolha_adm = c_sel_e.selectbox("Selecione a etiqueta bipada:", list(opcoes_etiq.keys()), key="sel_etiq_aud_ajuste")
                            idx_selecionado = opcoes_etiq[escolha_adm]
                            registro_alvo = df_bipes_adm.loc[idx_selecionado]

                            with col_aj_dir_top:
                                st.markdown("**2️⃣ Estornar Etiqueta (Solicitar Rebipagem)**")
                                st.caption("Remove o bipe, abate a quantidade e libera a etiqueta para o conferente bipar novamente.")
                                confirma_estorno_adm = st.checkbox(f"Confirmar estorno da etiqueta '{limpar_texto(registro_alvo['etiqueta'])}'", key="chk_estorno_adm")
                                if st.button("↩️ Estornar Etiqueta", type="primary", disabled=not confirma_estorno_adm):
                                    col_alvo_sku = "codigo_vinculado" if "codigo_vinculado" in registro_alvo else "codigo_bipado"
                                    sku_estornar = limpar_texto(registro_alvo[col_alvo_sku])
                                    qtd_estornar = int(float(registro_alvo["quantidade"]))

                                    df_cargas_adm = carregar_dados("cargas")
                                    filtro_c = (df_cargas_adm["id_carga"] == carga_ajuste_aud) & (df_cargas_adm["codigo"].apply(limpar_texto) == sku_estornar)
                                    if filtro_c.any():
                                        idx_c = df_cargas_adm.index[filtro_c][0]
                                        df_cargas_adm.at[idx_c, "bipado"] = max(0, int(df_cargas_adm.at[idx_c, "bipado"]) - qtd_estornar)
                                        salvar_dados(df_cargas_adm, "cargas")

                                    df_bipes_adm = df_bipes_adm.drop(idx_selecionado)
                                    if df_bipes_adm.empty:
                                        df_bipes_adm = pd.DataFrame(columns=["data_hora", "id_carga", "etiqueta", "codigo_bipado", "codigo_vinculado", "tipo", "lote", "quantidade", "conferente"])
                                    salvar_dados(df_bipes_adm, "bipes")

                                    if "relatorio_final" in st.session_state:
                                        del st.session_state.relatorio_final
                                    st.session_state.toast_global = f"Etiqueta '{limpar_texto(registro_alvo['etiqueta'])}' estornada! Liberada para rebipagem."
                                    st.rerun()

                            st.divider()
                            st.markdown("**1️⃣ Corrigir Lote e/ou Quantidade**")
                            qtd_atual_etiq = int(float(registro_alvo["quantidade"])) if pd.notna(registro_alvo["quantidade"]) else 1
                            col_aj_esq_bot, col_aj_dir_bot = st.columns((2.2, 1.5), gap="large", vertical_alignment="bottom")
                            with col_aj_esq_bot:
                                c_ed_lote, c_ed_qtd = st.columns((1.2, 1.2), gap="small")
                                novo_lote_input = c_ed_lote.text_input(
                                    "Lote correto:",
                                    value="",
                                    placeholder="Digite o lote...",
                                    key=f"adm_novo_lote_{idx_selecionado}"
                                )
                                nova_qtd_input = c_ed_qtd.number_input(
                                    "Quantidade correta:",
                                    min_value=1,
                                    value=None,
                                    step=1,
                                    placeholder="Digite a qtd...",
                                    key=f"adm_nova_qtd_{idx_selecionado}"
                                )
                            campos_ok_ed = bool(novo_lote_input.strip()) and (nova_qtd_input is not None)
                            with col_aj_dir_bot:
                                if st.button("💾 Atualizar Lote e Quantidade", type="primary", disabled=not campos_ok_ed):
                                    if not novo_lote_input.strip():
                                        st.error("⚠️ O lote não pode ficar em branco.")
                                    else:
                                        col_alvo_sku = "codigo_vinculado" if "codigo_vinculado" in registro_alvo else "codigo_bipado"
                                        sku_alvo_ed = limpar_texto(registro_alvo[col_alvo_sku])
                                        diff_qtd = int(nova_qtd_input) - qtd_atual_etiq

                                        df_cargas_adm = carregar_dados("cargas")
                                        filtro_c = (df_cargas_adm["id_carga"] == carga_ajuste_aud) & (df_cargas_adm["codigo"].apply(limpar_texto) == sku_alvo_ed)

                                        if filtro_c.any() and diff_qtd != 0:
                                            idx_c = df_cargas_adm.index[filtro_c][0]
                                            qtd_ped_sku = int(pd.to_numeric(df_cargas_adm.at[idx_c, "pedido_real"], errors="coerce") or 0)
                                            qtd_bip_sku = int(pd.to_numeric(df_cargas_adm.at[idx_c, "bipado"], errors="coerce") or 0)
                                            novo_total_bip = qtd_bip_sku + diff_qtd

                                            if qtd_ped_sku > 0 and novo_total_bip > qtd_ped_sku:
                                                st.error(f"🚫 BLOQUEADO! Essa alteração deixaria o SKU '{sku_alvo_ed}' com {novo_total_bip} un., ultrapassando o pedido ({qtd_ped_sku} un.).")
                                                st.stop()

                                            df_cargas_adm.at[idx_c, "bipado"] = max(0, novo_total_bip)
                                            salvar_dados(df_cargas_adm, "cargas")

                                        df_bipes_adm["lote"] = df_bipes_adm["lote"].astype(object)
                                        df_bipes_adm["quantidade"] = pd.to_numeric(df_bipes_adm["quantidade"], errors="coerce").fillna(0).astype(int)
                                        df_bipes_adm.at[idx_selecionado, "lote"] = limpar_texto(novo_lote_input)
                                        df_bipes_adm.at[idx_selecionado, "quantidade"] = int(nova_qtd_input)
                                        salvar_dados(df_bipes_adm, "bipes")

                                        if "relatorio_final" in st.session_state:
                                            del st.session_state.relatorio_final
                                        st.session_state.toast_global = f"Etiqueta '{limpar_texto(registro_alvo['etiqueta'])}' atualizada (Lote: {limpar_texto(novo_lote_input)} | Qtd: {int(nova_qtd_input)})!"
                                        st.rerun()
                        else:
                            st.info("Nenhuma etiqueta bipada nesta carga ainda.")
                    else:
                        st.info("Nenhuma etiqueta bipada nesta carga ainda.")

    if mostrar_baixa_lote:
        idx_tab_aud += 1
        with tabs_aud_obj[idx_tab_aud]:
            col_baixa_tab, _ = st.columns((1.5, 1.5))
            with col_baixa_tab:
                with st.container(border=True):
                    st.markdown("<div style='font-size:0.95rem; font-weight:800; color:#141A16; margin-bottom:2px;'>✅ Auditoria em Massa: Marcar Pedidos como Auditados</div>", unsafe_allow_html=True)
                    st.caption("Selecione os pedidos já expedidos que deseja marcar como auditados no histórico.")
                    selecionar_todos_lote = st.checkbox("Selecionar todos os pedidos listados", value=False)
                    cargas_lote_escolhidas = st.multiselect(
                        "Pedidos para marcar como Auditado (Histórico):",
                        options=cargas_disponiveis_aud,
                        default=cargas_disponiveis_aud if selecionar_todos_lote else list()
                    )
                    if st.button("✅ Marcar Selecionados como Auditado", type="primary", disabled=len(cargas_lote_escolhidas) == 0):
                        limpar_cache_operacional()
                        df_plan_lote = carregar_dados("planejamento")
                        if df_plan_lote is None:
                            st.error("⚠️ Falha temporária ao ler a aba 'planejamento'. Tente novamente em 3 segundos.")
                            st.stop()
                        for c_pl in COLUNAS_PLANEJAMENTO:
                            if c_pl not in df_plan_lote.columns:
                                df_plan_lote[c_pl] = ""
                        df_plan_lote = df_plan_lote.fillna("").astype(object)

                        novas_linhas_lote = list()
                        for cid_ant in cargas_lote_escolhidas:
                            cid_l = limpar_texto(cid_ant)
                            mask_match = (df_plan_lote["id_carga"].apply(limpar_texto) == cid_l) | (df_plan_lote["Nº Pedido"].apply(limpar_texto) == cid_l)
                            if mask_match.any():
                                df_plan_lote.loc[mask_match, "validado"] = "Auditado (Histórico)"
                            else:
                                nl = {col: "" for col in COLUNAS_PLANEJAMENTO}
                                nl["id_carga"] = cid_ant
                                nl["Status"] = "✅ Carregado / Liberado"
                                nl["validado"] = "Auditado (Histórico)"
                                novas_linhas_lote.append(nl)

                        if novas_linhas_lote:
                            df_plan_lote = pd.concat([df_plan_lote[COLUNAS_PLANEJAMENTO], pd.DataFrame(novas_linhas_lote)], ignore_index=True)

                        salvar_dados(df_plan_lote[COLUNAS_PLANEJAMENTO], "planejamento")
                        limpar_cache_operacional()
                        st.success(f"🎉 {len(cargas_lote_escolhidas)} pedido(s) marcados como Auditado (Histórico)!")
                        st.rerun()

    if eh_gestao_arq_aud:
        idx_tab_aud += 1
        with tabs_aud_obj[idx_tab_aud]:
            if True:
                col_arq_tab, _ = st.columns((1.65, 1.35))
                with col_arq_tab:
                    with st.container(border=True):
                        st.markdown("<div style='font-size:0.95rem; font-weight:800; color:#141A16; margin-bottom:2px;'>🗄️ Arquivar Cargas Já Auditadas (Por Período)</div>", unsafe_allow_html=True)
                        st.caption("Mova cargas encerradas para o histórico mantendo o sistema leve, sem afetar as cargas em andamento.")

                        c_arq_dt1, c_arq_dt2 = st.columns(2)
                        hoje_arq = datetime.now(FUSO_BR).date()
                        dt_ini_arq = c_arq_dt1.date_input("📅 Data Inicial:", value=hoje_arq.replace(day=1), format="DD/MM/YYYY", key="dt_ini_arq")
                        dt_fim_arq = c_arq_dt2.date_input("📅 Data Final:", value=hoje_arq, format="DD/MM/YYYY", key="dt_fim_arq")

                        if dt_ini_arq > dt_fim_arq:
                            st.warning("⚠️ A Data Inicial não pode ser maior que a Data Final.")
                        else:
                            df_cargas_base_arq = carregar_dados("cargas")
                            df_plan_base_arq = carregar_dados("planejamento")
                            df_bipes_base_arq = carregar_dados("bipes")

                            mapa_data_carga = {}
                            cargas_carregadas_plan = set()
                            if df_plan_base_arq is not None and not df_plan_base_arq.empty and "Data" in df_plan_base_arq.columns:
                                for _, rp_a in df_plan_base_arq.iterrows():
                                    dt_p_a = interpretar_data_br(rp_a.get("Data", ""))
                                    st_p_a = limpar_texto(rp_a.get("Status", ""))
                                    eh_carr = ("CARREGADO" in st_p_a) or ("LIBERADO" in st_p_a)
                                    for col_k_a in ("id_carga", "Nº Pedido"):
                                        val_k_a = limpar_texto(rp_a.get(col_k_a, ""))
                                        if val_k_a:
                                            if dt_p_a is not None:
                                                mapa_data_carga[val_k_a] = dt_p_a
                                            if eh_carr:
                                                cargas_carregadas_plan.add(val_k_a)
                                            for tok_a in re.findall(r"[A-Z0-9-]+", val_k_a):
                                                if len(tok_a) >= 3:
                                                    if dt_p_a is not None:
                                                        mapa_data_carga[tok_a] = dt_p_a
                                                    if eh_carr:
                                                        cargas_carregadas_plan.add(tok_a)

                            if df_bipes_base_arq is not None and not df_bipes_base_arq.empty and "id_carga" in df_bipes_base_arq.columns and "data_hora" in df_bipes_base_arq.columns:
                                for _, rb_a in df_bipes_base_arq.iterrows():
                                    cid_b_a = limpar_texto(rb_a.get("id_carga", ""))
                                    if cid_b_a and cid_b_a not in mapa_data_carga:
                                        dt_b_a = interpretar_data_br(rb_a.get("data_hora", ""))
                                        if dt_b_a is not None:
                                            mapa_data_carga[cid_b_a] = dt_b_a

                            candidatas_arq = set(cargas_carregadas_plan)
                            if df_cargas_base_arq is not None and not df_cargas_base_arq.empty and "id_carga" in df_cargas_base_arq.columns:
                                for c in df_cargas_base_arq["id_carga"].dropna().unique().tolist():
                                    c_limp = limpar_texto(c)
                                    if c_limp and (c_limp in cargas_ja_validadas or c_limp in cargas_carregadas_plan):
                                        candidatas_arq.add(c_limp)

                            cargas_no_periodo = sorted([
                                cid_chk for cid_chk in candidatas_arq
                                if (cid_chk in mapa_data_carga) and (dt_ini_arq <= mapa_data_carga[cid_chk] <= dt_fim_arq)
                            ])

                            if cargas_no_periodo:
                                st.info(f"📋 **{len(cargas_no_periodo)} carga(s) auditada(s)** encontrada(s) entre **{dt_ini_arq.strftime('%d/%m/%Y')}** e **{dt_fim_arq.strftime('%d/%m/%Y')}**.")
                                sel_arq_todas = st.checkbox("Selecionar todas as cargas deste período", value=False, key="chk_arq_todas")
                                escolhidas_arq = st.multiselect(
                                    "Confirme ou ajuste as cargas que serão arquivadas:",
                                    options=cargas_no_periodo,
                                    default=cargas_no_periodo if sel_arq_todas else list(),
                                    key="ms_cargas_arquivar"
                                )
                                if st.button("🗄️ Mover Selecionadas para o Histórico", type="primary", disabled=len(escolhidas_arq) == 0, key="btn_exec_arquivar"):
                                    with st.spinner("Arquivando cargas, etiquetas e planejamento com segurança..."):
                                        limpar_cache_operacional()
                                        df_c_at = carregar_dados("cargas")
                                        df_b_at = carregar_dados("bipes")
                                        df_p_at = carregar_dados("planejamento")

                                        ids_arq_set = {limpar_texto(x) for x in escolhidas_arq if limpar_texto(x)}
                                        if not ids_arq_set:
                                            st.error("⚠️ Nenhum identificador válido selecionado. Operação abortada.")
                                            st.stop()

                                        def _gravar_hist_seguro(aba_hist, df_novo_bloco):
                                            if df_novo_bloco is None or df_novo_bloco.empty:
                                                return True
                                            df_h_atual = carregar_dados(aba_hist)
                                            if df_h_atual is None:
                                                return False
                                            df_h_final = pd.concat([df_h_atual, df_novo_bloco], ignore_index=True) if not df_h_atual.empty else df_novo_bloco
                                            if df_h_final.empty or len(df_h_final) < len(df_novo_bloco):
                                                return False
                                            salvar_dados(df_h_final, aba_hist)
                                            return True

                                        if df_c_at is not None and not df_c_at.empty and "id_carga" in df_c_at.columns:
                                            mask_c_arq = df_c_at["id_carga"].apply(limpar_texto).isin(ids_arq_set)
                                            df_c_mover = df_c_at[mask_c_arq].copy()
                                            df_c_ficar = df_c_at[~mask_c_arq].copy()

                                            if not df_c_mover.empty:
                                                if not _gravar_hist_seguro("cargas_historico", df_c_mover):
                                                    st.error("🚫 Falha ao gravar em 'cargas_historico'. Nenhum dado foi apagado.")
                                                    st.stop()
                                                if df_c_ficar.empty:
                                                    linha_vazia_c = pd.DataFrame([{col: "" for col in df_c_at.columns}])
                                                    conn.update(worksheet="cargas", data=linha_vazia_c)
                                                else:
                                                    salvar_dados(df_c_ficar, "cargas")

                                        if df_b_at is not None and not df_b_at.empty and "id_carga" in df_b_at.columns:
                                            mask_b_arq = df_b_at["id_carga"].apply(limpar_texto).isin(ids_arq_set)
                                            df_b_mover = df_b_at[mask_b_arq].copy()
                                            df_b_ficar = df_b_at[~mask_b_arq].copy()

                                            if not df_b_mover.empty:
                                                if not _gravar_hist_seguro("bipes_historico", df_b_mover):
                                                    st.error("🚫 Falha ao gravar em 'bipes_historico'. Nenhum dado foi apagado.")
                                                    st.stop()
                                                if df_b_ficar.empty:
                                                    linha_vazia_b = pd.DataFrame([{col: "" for col in df_b_at.columns}])
                                                    conn.update(worksheet="bipes", data=linha_vazia_b)
                                                else:
                                                    salvar_dados(df_b_ficar, "bipes")

                                        if df_p_at is not None and not df_p_at.empty:
                                            def _linha_plan_no_arq(row_pa):
                                                st_l = limpar_texto(row_pa.get("Status", ""))
                                                val_l = limpar_texto(row_pa.get("validado", ""))
                                                if not (("CARREGADO" in st_l) or ("LIBERADO" in st_l) or (val_l not in ("", "NAO", "NÃO"))):
                                                    return False
                                                for c_pa in ("id_carga", "Nº Pedido"):
                                                    v_pa = limpar_texto(row_pa.get(c_pa, ""))
                                                    if not v_pa:
                                                        continue
                                                    if v_pa in ids_arq_set:
                                                        return True
                                                    for tk in re.findall(r"[A-Z0-9-]+", v_pa):
                                                        if len(tk) >= 3 and tk in ids_arq_set:
                                                            return True
                                                return False

                                            mask_p_arq = df_p_at.apply(_linha_plan_no_arq, axis=1)
                                            df_p_mover = df_p_at[mask_p_arq].copy()
                                            df_p_ficar = df_p_at[~mask_p_arq].copy()

                                            if not df_p_mover.empty:
                                                if not _gravar_hist_seguro("planejamento_historico", df_p_mover):
                                                    st.error("🚫 Falha ao gravar em 'planejamento_historico'. Nenhum dado foi apagado.")
                                                    st.stop()
                                                if df_p_ficar.empty:
                                                    linha_vazia_p = pd.DataFrame([{col: "" for col in df_p_at.columns}])
                                                    conn.update(worksheet="planejamento", data=linha_vazia_p)
                                                else:
                                                    salvar_dados(df_p_ficar, "planejamento")
                                                    
                                        st.success(f"🗄️ {len(escolhidas_arq)} carga(s) arquivada(s) com segurança em 'cargas_historico', 'bipes_historico' e 'planejamento_historico'!")
                                        st.rerun()
                            else:
                                st.caption("Nenhuma carga auditada encontrada neste intervalo de datas.")
            else:
                st.info("Nenhuma carga auditada disponível para arquivamento no momento.")

elif aba == "👥 Central de Usuários":
    st.markdown(
        """
        <div style="background:linear-gradient(135deg, #141A16 0%, #1E3323 100%); border:1px solid #2E7D32; border-left:6px solid #4CAF50; border-radius:12px; padding:14px 20px; margin-bottom:14px; box-shadow:0 4px 12px rgba(20,26,22,0.12);">
            <div style="display:flex; align-items:center; gap:10px;">
                <span style="background:#2E7D32; color:#FFFFFF; font-size:0.68rem; font-weight:800; padding:3px 9px; border-radius:6px; letter-spacing:0.06em; text-transform:uppercase;">Segurança & Acessos • Equipe WMS</span>
                <span style="color:#A5D6A7; font-size:0.78rem; font-weight:600;">Perfis • Módulos Liberados • Permissões Críticas</span>
            </div>
            <div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; margin-top:4px;">👥 Central de Usuários e Permissões</div>
            <div style="font-size:0.8rem; color:#D1DDD4; margin-top:2px;">Administração de acessos, perfis operacionais, módulos liberados e travas de segurança da equipe.</div>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown(
        """
        <style>
        /* Botões de ação de formulário compactos e modernos */
        section[data-testid="stMain"] [data-testid="stForm"] button[kind="primaryFormSubmit"],
        section[data-testid="stMain"] [data-testid="stForm"] button[data-testid="stBaseButton-primaryFormSubmit"] {
            background-color: #1F2922 !important;
            border: 1px solid #4CAF50 !important;
            border-radius: 20px !important;
            padding: 6px 24px !important;
            min-height: 36px !important;
            width: auto !important;
            float: right !important;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12) !important;
            transition: all 0.15s ease !important;
        }
        section[data-testid="stMain"] [data-testid="stForm"] button[kind="primaryFormSubmit"] p,
        section[data-testid="stMain"] [data-testid="stForm"] button[data-testid="stBaseButton-primaryFormSubmit"] p {
            color: #FFFFFF !important;
            font-weight: 600 !important;
            font-size: 0.85rem !important;
        }
        section[data-testid="stMain"] [data-testid="stForm"] button[kind="primaryFormSubmit"]:hover,
        section[data-testid="stMain"] [data-testid="stForm"] button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
            background-color: #1B5E20 !important;
            transform: translateY(-1px) !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    df_usuarios = carregar_usuarios_sistema()

    def _card_kpi_users(icone, titulo, valor, bg, borda, cor_tit, cor_val):
        return (
            f"<div style='background:{bg}; border:1px solid {borda}44; border-left:5px solid {borda}; "
            f"border-radius:12px; padding:12px 16px; margin-bottom:10px; box-shadow:0 3px 8px rgba(0,0,0,0.04);'>"
            f"<div style='font-size:0.75rem; font-weight:700; color:{cor_tit}; letter-spacing:0.02em;'>{icone} {titulo}</div>"
            f"<div style='font-size:1.75rem; font-weight:800; color:{cor_val}; margin-top:4px; line-height:1.1;'>{valor}</div>"
            f"</div>"
        )

    qtd_u_tot = len(df_usuarios)
    qtd_u_atv = int((df_usuarios["ativo"].apply(limpar_texto) == "SIM").sum())
    qtd_u_blq = int((df_usuarios["ativo"].apply(limpar_texto) != "SIM").sum())
    qtd_u_adm = int((df_usuarios["perfil"].apply(limpar_texto) == "ADMIN").sum())

    u_m1, u_m2, u_m3, u_m4 = st.columns(4, gap="medium")
    u_m1.markdown(_card_kpi_users("👥", "Total da Equipe", qtd_u_tot, "#FAF8F5", "#1B5E20", "#374151", "#141A16"), unsafe_allow_html=True)
    u_m2.markdown(_card_kpi_users("🟢", "Usuários Ativos", qtd_u_atv, "#ECFDF5", "#059669", "#065F46", "#064E3B"), unsafe_allow_html=True)
    u_m3.markdown(_card_kpi_users("🔴", "Bloqueados / Inativos", qtd_u_blq, "#FEF2F2" if qtd_u_blq > 0 else "#F8FAFC", "#DC2626" if qtd_u_blq > 0 else "#64748B", "#991B1B" if qtd_u_blq > 0 else "#475569", "#7F1D1D" if qtd_u_blq > 0 else "#1E293B"), unsafe_allow_html=True)
    u_m4.markdown(_card_kpi_users("🛡️", "Administradores", qtd_u_adm, "#EEF2FF", "#4F46E5", "#3730A3", "#312E81"), unsafe_allow_html=True)

    st.divider()

    PRESETS_PERFIL = {
        "CONFERENTE": (["📦 Conferência dos Pedidos"], list()),
        "AUXILIAR ADMINISTRATIVO": (["🚚 Planejamento Logística", "📥 Importação de Pedidos", "📋 Gestão de Pedidos"], ["🔔 Lançar Notificações"]),
        "ANALISTA": (["📊 Análise de Pedidos", "🚚 Planejamento Logística", "📥 Importação de Pedidos", "📈 Painel de Acompanhamento", "📋 Gestão de Pedidos", "✅ Auditoria e Ajustes"], ["✂️ Gerar e Editar Cortes", "🔔 Lançar Notificações"]),
        "COORDENADOR": (TODOS_MODULOS_SISTEMA[:-1], list()),
        "SUPERVISOR": (TODOS_MODULOS_SISTEMA[:-1], TODAS_PERMISSOES_CRITICAS),
        "GERENTE": (TODOS_MODULOS_SISTEMA[:-1], TODAS_PERMISSOES_CRITICAS),
        "ADMIN": (TODOS_MODULOS_SISTEMA, TODAS_PERMISSOES_CRITICAS),
    }

    tab_usr_dir, tab_usr_edit, tab_usr_novo = st.tabs([
        "📋 1. Diretório da Equipe",
        "✏️ 2. Editar Colaborador",
        "➕ 3. Novo Colaborador"
    ])

    with tab_usr_dir:
        c_tit_u, c_busca_u = st.columns((2.5, 1.5), vertical_alignment="center")
        c_tit_u.subheader("📋 Diretório da Equipe")
        busca_u = c_busca_u.text_input("Buscar usuário:", placeholder="🔍 Filtrar por nome, login ou perfil...", label_visibility="collapsed", key="busca_diretorio_users")

        df_vis_users = df_usuarios.copy()
        if busca_u.strip():
            t_u = busca_u.strip().lower()
            mask_u = (
                df_vis_users["nome"].astype(str).str.lower().str.contains(t_u, na=False) |
                df_vis_users["login"].astype(str).str.lower().str.contains(t_u, na=False) |
                df_vis_users["perfil"].astype(str).str.lower().str.contains(t_u, na=False)
            )
            df_vis_users = df_vis_users[mask_u]

        def fmt_lista_tags(val_str, vazio_txt="—"):
            s = str(val_str).strip()
            if not s or s.lower() in ("nan", "none", "null"):
                return vazio_txt
            itens = [x.strip() for x in s.split("|") if x.strip() and x.strip().lower() != "none"]
            return "  •  ".join(itens) if itens else vazio_txt

        df_tabela_u = pd.DataFrame({
            "Login": df_vis_users["login"].apply(limpar_texto),
            "Colaborador": df_vis_users["nome"].apply(limpar_texto),
            "Cargo / Perfil": df_vis_users["perfil"].apply(limpar_texto),
            "Módulos Liberados": df_vis_users["modulos_liberados"].apply(lambda v: fmt_lista_tags(v, "Nenhum módulo")),
            "Permissões Críticas": df_vis_users["permissoes"].apply(lambda v: fmt_lista_tags(v, "Padrão (Sem ações críticas)")),
            "Status": df_vis_users["ativo"].apply(lambda v: "🟢 Ativo" if limpar_texto(v) == "SIM" else "🔴 Inativo")
        })

        st.dataframe(
            df_tabela_u,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Login": st.column_config.TextColumn("🔑 Login", width="small"),
                "Colaborador": st.column_config.TextColumn("👤 Colaborador", width="medium"),
                "Cargo / Perfil": st.column_config.TextColumn("🏷️ Perfil", width="small"),
                "Módulos Liberados": st.column_config.TextColumn("📂 Módulos Liberados", width="large"),
                "Permissões Críticas": st.column_config.TextColumn("🛡️ Permissões Críticas", width="large"),
                "Status": st.column_config.TextColumn("🚦 Status", width="small"),
            }
        )

    with tab_usr_edit:
        with st.container(border=True):
            df_edit_u = df_usuarios if st.session_state.perfil_usuario == "ADMIN" else df_usuarios[df_usuarios["perfil"].apply(limpar_texto) != "ADMIN"]
            opcoes_u = {
                f"{limpar_texto(r['nome'])} ({limpar_texto(r['login'])}) — {limpar_texto(r['perfil'])} [{'🟢 Ativo' if limpar_texto(r['ativo']) == 'SIM' else '🔴 Inativo'}]": idx
                for idx, r in df_edit_u.iterrows()
            }
            c_sel_ed_u, _ = st.columns((2.0, 2.0))
            sel_u_label = c_sel_ed_u.selectbox("Selecione o colaborador:", list(opcoes_u.keys()), key="sel_edit_usuario")
            idx_u_edit = opcoes_u[sel_u_label]
            reg_u = df_usuarios.loc[idx_u_edit]

            login_ed_limpo = limpar_texto(reg_u["login"])
            nome_ed_limpo = limpar_texto(reg_u["nome"])
            foto_ed_b64 = carregar_foto_usuario(login_ed_limpo)
            ini_ed = "".join(p[:1] for p in nome_ed_limpo.split()[:2]).upper() if nome_ed_limpo else "U"
            cor_badge_st = "#2E7D32" if limpar_texto(reg_u["ativo"]) == "SIM" else "#C62828"
            txt_badge_st = "ATIVO" if limpar_texto(reg_u["ativo"]) == "SIM" else "INATIVO"

            if foto_ed_b64:
                av_card_html = f'<img src="data:image/png;base64,{foto_ed_b64}" style="width:52px; height:52px; border-radius:50%; object-fit:cover; border:2px solid #4CAF50;">'
            else:
                av_card_html = f'<div style="width:52px; height:52px; border-radius:50%; background:#1F2922; color:#E6E1D6; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:1.05rem; border:2px solid #4CAF50;">{ini_ed}</div>'

            c_card_u, c_foto_u = st.columns((2.2, 1.8), vertical_alignment="center")
            with c_card_u:
                st.markdown(
                    f"""
                    <div style="background:#FAF8F5; border:1px solid rgba(27,94,32,0.35); border-radius:12px; padding:10px 14px; display:flex; align-items:center; gap:12px;">
                        {av_card_html}
                        <div>
                            <div style="font-weight:700; font-size:0.95rem; color:#141A16;">{nome_ed_limpo} <span style="font-size:0.75rem; color:#4A524C;">(@{login_ed_limpo})</span></div>
                            <div style="margin-top:4px; display:flex; gap:6px; align-items:center;">
                                <span style="background:#1F2922; color:#FFFFFF; padding:2px 8px; border-radius:12px; font-size:0.72rem; font-weight:600;">{limpar_texto(reg_u['perfil'])}</span>
                                <span style="background:{cor_badge_st}; color:#FFFFFF; padding:2px 8px; border-radius:12px; font-size:0.72rem; font-weight:600;">{txt_badge_st}</span>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with c_foto_u:
                ed_foto = st.file_uploader("📷 Atualizar Foto (PNG/JPG):", type=["png", "jpg", "jpeg"], key=f"ed_foto_{idx_u_edit}")

            mods_atuais = [m.strip() for m in str(reg_u["modulos_liberados"]).split("|") if m.strip() in TODOS_MODULOS_SISTEMA]
            perms_atuais = [p.strip() for p in str(reg_u["permissoes"]).split("|") if p.strip() in TODAS_PERMISSOES_CRITICAS]
            perfis_lista = ["CONFERENTE", "AUXILIAR ADMINISTRATIVO", "ANALISTA", "COORDENADOR", "SUPERVISOR", "GERENTE", "ADMIN"]
            idx_perf = perfis_lista.index(limpar_texto(reg_u["perfil"])) if limpar_texto(reg_u["perfil"]) in perfis_lista else 0

            with st.form("form_editar_usuario", border=False):
                eu_c1, eu_c2, eu_c3, eu_c4 = st.columns(4)
                eu_nome = eu_c1.text_input("Nome Completo:", value=str(reg_u["nome"]))
                eu_perfil = eu_c2.selectbox("Perfil Base:", perfis_lista, index=idx_perf)
                eu_ativo = eu_c3.selectbox("Status de Acesso:", ["SIM", "NÃO"], index=0 if limpar_texto(reg_u["ativo"]) == "SIM" else 1)
                eu_nova_senha = eu_c4.text_input("Nova Senha (vazio p/ manter):", type="password")

                eu_mods = st.multiselect("📂 Módulos / Telas Liberadas:", TODOS_MODULOS_SISTEMA, default=mods_atuais)
                eu_perms = st.multiselect("🛡️ Permissões de Ações Críticas:", TODAS_PERMISSOES_CRITICAS, default=perms_atuais)

                _, col_btn_salvar = st.columns((4, 1))
                if col_btn_salvar.form_submit_button("💾 Salvar Alterações", type="primary", use_container_width=True):
                    mods_ed = TODOS_MODULOS_SISTEMA if eu_perfil == "ADMIN" else eu_mods
                    perms_ed = TODAS_PERMISSOES_CRITICAS if eu_perfil == "ADMIN" else eu_perms

                    if login_ed_limpo == st.session_state.login_usuario:
                        st.session_state.nome_usuario = eu_nome.strip().upper()
                        st.session_state.perfil_usuario = eu_perfil

                    df_usuarios["nome"] = df_usuarios["nome"].astype(object)
                    df_usuarios["perfil"] = df_usuarios["perfil"].astype(object)
                    df_usuarios["ativo"] = df_usuarios["ativo"].astype(object)
                    df_usuarios["modulos_liberados"] = df_usuarios["modulos_liberados"].astype(object)
                    df_usuarios["permissoes"] = df_usuarios["permissoes"].astype(object)

                    df_usuarios.at[idx_u_edit, "nome"] = limpar_texto(eu_nome)
                    df_usuarios.at[idx_u_edit, "perfil"] = eu_perfil
                    df_usuarios.at[idx_u_edit, "ativo"] = eu_ativo
                    df_usuarios.at[idx_u_edit, "modulos_liberados"] = " | ".join(mods_ed)
                    df_usuarios.at[idx_u_edit, "permissoes"] = " | ".join(perms_ed)
                    if ed_foto is not None:
                        ok_gh, msg_gh = salvar_foto_github(reg_u["login"], ed_foto)
                        if not ok_gh:
                            st.warning(f"⚠️ Dados salvos, mas houve falha ao enviar a foto: {msg_gh}")

                    if eu_nova_senha.strip():
                        if len(eu_nova_senha.strip()) < 4:
                            st.error("⚠️ A nova senha deve ter pelo menos 4 caracteres.")
                            st.stop()
                        df_usuarios["senha"] = df_usuarios["senha"].astype(object)
                        df_usuarios.at[idx_u_edit, "senha"] = gerar_hash_senha(eu_nova_senha)

                    salvar_dados(df_usuarios[COLUNAS_USUARIOS], "usuarios")
                    limpar_cache_operacional()
                    st.success(f"✅ Acessos e dados de **{limpar_texto(eu_nome)}** atualizados com sucesso!")
                    st.rerun()

    with tab_usr_novo:
        with st.container(border=True):
            c_nu_top1, c_nu_top2 = st.columns((1.5, 2.5), vertical_alignment="center")
            nu_perfil = c_nu_top1.selectbox(
                "1️⃣ Escolha o Perfil Base (preenche acessos automaticamente):",
                ["CONFERENTE", "AUXILIAR ADMINISTRATIVO", "ANALISTA", "COORDENADOR", "SUPERVISOR", "GERENTE"] + (["ADMIN"] if st.session_state.perfil_usuario == "ADMIN" else list()),
                key="nu_perfil_preset"
            )
            nu_foto = c_nu_top2.file_uploader("📷 Foto de Perfil (Opcional — PNG ou JPG):", type=["png", "jpg", "jpeg"], key="nu_foto_upload")

            mods_sugeridos, perms_sugeridas = PRESETS_PERFIL.get(nu_perfil, (["📦 Conferência dos Pedidos"], list()))

            with st.form("form_novo_usuario", clear_on_submit=True, border=False):
                nu_c1, nu_c2, nu_c3 = st.columns(3)
                nu_nome = nu_c1.text_input("Nome Completo*:", placeholder="Ex: JOÃO SILVA")
                nu_login = nu_c2.text_input("Login de Acesso*:", placeholder="Ex: JOAO.SILVA")
                nu_senha = nu_c3.text_input("Senha Inicial*:", type="password", placeholder="Mínimo 4 caracteres")

                nu_mods = st.multiselect(
                    "📂 Módulos / Telas Liberadas (personalizável):",
                    TODOS_MODULOS_SISTEMA,
                    default=mods_sugeridos
                )
                nu_perms = st.multiselect(
                    "🛡️ Permissões de Ações Críticas (personalizável):",
                    TODAS_PERMISSOES_CRITICAS,
                    default=perms_sugeridas
                )

                _, col_btn_criar = st.columns((4, 1))
                if col_btn_criar.form_submit_button("💾 Criar Usuário", type="primary", use_container_width=True):
                    login_novo = limpar_texto(nu_login).replace(" ", "")
                    nome_novo = limpar_texto(nu_nome)
                    if not login_novo or not nome_novo or len(nu_senha.strip()) < 4:
                        st.error("⚠️ Preencha Nome, Login e uma Senha com pelo menos 4 caracteres.")
                    elif login_novo in df_usuarios["login"].apply(limpar_texto).values:
                        st.error(f"🚫 O login **'{login_novo}'** já está cadastrado!")
                    else:
                        mods_salvar = TODOS_MODULOS_SISTEMA if nu_perfil == "ADMIN" else nu_mods
                        perms_salvar = TODAS_PERMISSOES_CRITICAS if nu_perfil == "ADMIN" else nu_perms
                        novo_u = pd.DataFrame([{
                            "login": login_novo,
                            "nome": nome_novo,
                            "senha": gerar_hash_senha(nu_senha),
                            "perfil": nu_perfil,
                            "modulos_liberados": " | ".join(mods_salvar),
                            "permissoes": " | ".join(perms_salvar),
                            "ativo": "SIM",
                            "foto_b64": processar_foto_avatar(nu_foto),
                            "ultimo_acesso": ""
                        }])
                        df_u_final = pd.concat([df_usuarios, novo_u], ignore_index=True)
                        salvar_dados(df_u_final[COLUNAS_USUARIOS], "usuarios")
                        if nu_foto is not None:
                            ok_gh, msg_gh = salvar_foto_github(login_novo, nu_foto)
                            if not ok_gh:
                                st.warning(f"⚠️ Usuário criado, mas houve falha ao enviar a foto: {msg_gh}")

                        st.success(f"✅ Colaborador **{nome_novo}** (`{login_novo}`) cadastrado com sucesso!")
                        st.rerun()

components.html("""<script>
const d = window.parent.document;
const estilizarAbas = () => {
    d.querySelectorAll('[role="tablist"]').forEach(list => {
        if (list.closest('[data-testid="stSidebar"]')) return;
        list.style.cssText = 'background:linear-gradient(180deg,#E4ECE3 0%,#D5E2D4 100%)!important;border:1.5px solid rgba(27,94,32,0.42)!important;border-radius:12px!important;padding:5px 6px!important;gap:6px!important;width:fit-content!important;max-width:100%!important;box-shadow:0 2px 8px rgba(20,26,22,0.08)!important;margin-bottom:10px!important;';
        list.querySelectorAll('[role="tab"]').forEach(tab => {
            const ativo = tab.getAttribute('aria-selected') === 'true';
            tab.style.cssText = ativo
                ? 'background:linear-gradient(135deg,#143618 0%,#1B5E20 100%)!important;color:#FFFFFF!important;border-radius:8px!important;padding:6px 14px!important;font-weight:700!important;font-size:0.84rem!important;border:none!important;box-shadow:0 2px 6px rgba(20,54,24,0.25)!important;'
                : 'background:transparent!important;color:#1F2922!important;border-radius:8px!important;padding:6px 14px!important;font-weight:700!important;font-size:0.84rem!important;border:none!important;';
            tab.querySelectorAll('*').forEach(el => { el.style.color = ativo ? '#FFFFFF' : '#1F2922'; });
        });
        list.parentElement?.querySelectorAll('[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]').forEach(el => el.style.display = 'none');
    });
};
estilizarAbas();
setTimeout(estilizarAbas, 150);
new MutationObserver(estilizarAbas).observe(d.body, {childList: true, subtree: true, attributes: true, attributeFilter: ['aria-selected']});
</script>""", height=0, width=0)
