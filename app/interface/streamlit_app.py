"""Streamlit interface for Pampa Live Messenger with separated screens."""

from datetime import datetime

import streamlit as st

from app.agents.orchestrator_agent import OrchestratorAgent


ONLINE_CONTACTS = [
    {
        "name": "Engenharia de Software",
        "status": "Disponível",
        "description": "PPC, matriz curricular, estágio, TCC e dados do curso",
        "icon": "💻",
    },
    {
        "name": "Calendário Acadêmico",
        "status": "Online",
        "description": "Datas, matrícula, trancamento e semestre letivo",
        "icon": "📅",
    },
    {
        "name": "Normas Acadêmicas",
        "status": "Disponível",
        "description": "Resoluções, regras de graduação e procedimentos",
        "icon": "📘",
    },
    {
        "name": "Atividades Complementares",
        "status": "Online",
        "description": "ACG, carga horária, comprovação e grupos",
        "icon": "⭐",
    },
]

OFFLINE_CONTACTS = [
    {
        "name": "Coordenação ES",
        "status": "Offline",
        "description": "Gera mensagem para encaminhamento",
        "icon": "👤",
    },
    {
        "name": "Secretaria Acadêmica",
        "status": "Offline",
        "description": "Gera mensagem para encaminhamento",
        "icon": "📨",
    },
    {
        "name": "PRAEC",
        "status": "Offline",
        "description": "Assistência estudantil",
        "icon": "🏛️",
    },
    {
        "name": "NUDE",
        "status": "Offline",
        "description": "Apoio educacional",
        "icon": "🧩",
    },
]


def inject_css() -> None:
    """Inject MSN-inspired CSS."""
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #eaf6ff 0%, #f8fcff 100%);
        }

        .block-container {
            max-width: 1050px;
            padding-top: 1rem;
            padding-bottom: 2rem;
        }

        div[data-testid="stToolbar"] {
            visibility: hidden;
        }

        .msn-window {
            border: 1px solid #5c9bd5;
            border-radius: 10px;
            background: #ffffff;
            box-shadow: 0px 4px 18px rgba(0, 60, 120, 0.16);
            overflow: hidden;
            margin-bottom: 18px;
        }

        .msn-titlebar {
            background: linear-gradient(180deg, #1f8ee8 0%, #0864bd 100%);
            color: white;
            padding: 9px 14px;
            font-size: 20px;
            font-weight: 700;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .msn-buttons span {
            display: inline-block;
            width: 24px;
            height: 22px;
            line-height: 20px;
            text-align: center;
            margin-left: 4px;
            border-radius: 4px;
            border: 1px solid rgba(255,255,255,0.6);
            background: rgba(255,255,255,0.22);
            font-size: 13px;
        }

        .msn-menu {
            background: linear-gradient(180deg, #ffffff 0%, #dceeff 100%);
            color: #063b73;
            padding: 7px 14px;
            border-bottom: 1px solid #95c0e8;
            font-size: 15px;
        }

        .msn-menu span {
            margin-right: 28px;
        }

        .login-card {
            width: 470px;
            margin: 18px auto 26px auto;
            border: 1px solid #aacbe8;
            border-radius: 14px;
            padding: 26px;
            background: linear-gradient(180deg, #ffffff 0%, #edf8ff 100%);
            box-shadow: 0 4px 12px rgba(0, 80, 130, 0.12);
        }

        .brand {
            text-align: center;
            margin-top: 16px;
            margin-bottom: 16px;
        }

        .brand-main {
            font-size: 44px;
            line-height: 42px;
            font-weight: 800;
            color: #063b73;
        }

        .brand-live {
            font-size: 38px;
            color: #4c9ee6;
            margin-top: -8px;
        }

        .brand-subtitle {
            font-size: 16px;
            color: #058536;
            font-weight: 700;
        }

        .big-avatar {
            width: 112px;
            height: 112px;
            border-radius: 14px;
            border: 4px solid #36bf45;
            margin: 0 auto 18px auto;
            background: linear-gradient(180deg, #ffffff 0%, #9cccf5 100%);
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 64px;
        }

        .contacts-window {
            border: 1px solid #5c9bd5;
            border-radius: 12px;
            background: #ffffff;
            box-shadow: 0px 4px 18px rgba(0, 60, 120, 0.16);
            overflow: hidden;
        }

        .profile-area {
            padding: 16px;
            background: linear-gradient(180deg, #f7fcff 0%, #e2f4ff 100%);
            border-bottom: 1px solid #aacbe8;
        }

        .small-avatar {
            width: 76px;
            height: 76px;
            border-radius: 12px;
            border: 4px solid #36bf45;
            background: linear-gradient(180deg, #ffffff 0%, #9cccf5 100%);
            display: inline-flex;
            justify-content: center;
            align-items: center;
            font-size: 42px;
            margin-right: 14px;
            vertical-align: top;
        }

        .profile-text {
            display: inline-block;
            vertical-align: top;
            padding-top: 5px;
        }

        .profile-name {
            font-size: 24px;
            font-weight: 800;
            color: #062c56;
        }

        .profile-status {
            color: #098326;
            font-weight: 700;
        }

        .profile-campus {
            color: #36536c;
        }

        .contacts-body {
            padding: 18px;
            background: #fbfdff;
        }

        .section-title {
            color: #074b8f;
            font-size: 20px;
            font-weight: 800;
            border-top: 1px solid #cfe3f5;
            padding-top: 12px;
            margin-top: 14px;
            margin-bottom: 10px;
        }

        .contact-card {
            border: 1px solid #bdd8ef;
            border-radius: 12px;
            background: linear-gradient(180deg, #ffffff 0%, #edf7ff 100%);
            padding: 12px;
            margin-bottom: 8px;
            min-height: 74px;
        }

        .contact-card:hover {
            border: 1px solid #5daeea;
            background: linear-gradient(180deg, #ecf8ff 0%, #d7eeff 100%);
        }

        .contact-icon {
            width: 48px;
            height: 48px;
            border: 1px solid #a3bfd8;
            border-radius: 10px;
            background: #ffffff;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 28px;
            margin-right: 12px;
            vertical-align: top;
        }

        .contact-content {
            display: inline-block;
            vertical-align: top;
            width: calc(100% - 70px);
        }

        .contact-name {
            font-size: 18px;
            font-weight: 800;
            color: #062c56;
        }

        .contact-status-online {
            color: #0b8a21;
            font-weight: 700;
            font-size: 14px;
        }

        .contact-status-offline {
            color: #777777;
            font-weight: 700;
            font-size: 14px;
        }

        .contact-desc {
            color: #465f75;
            font-size: 14px;
        }

        .chat-window {
            border: 1px solid #5c9bd5;
            border-radius: 12px;
            background: #ffffff;
            box-shadow: 0px 4px 18px rgba(0, 60, 120, 0.16);
            overflow: hidden;
        }

        .chat-header {
            padding: 18px;
            background: linear-gradient(90deg, #eff9ff 0%, #ffffff 70%, #d9efff 100%);
            border-bottom: 1px solid #aacbe8;
            min-height: 110px;
        }

        .chat-icon {
            width: 76px;
            height: 76px;
            border-radius: 12px;
            border: 4px solid #36bf45;
            background: linear-gradient(180deg, #ffffff 0%, #9cccf5 100%);
            display: inline-flex;
            justify-content: center;
            align-items: center;
            font-size: 42px;
            margin-right: 18px;
            vertical-align: top;
        }

        .chat-title {
            display: inline-block;
            vertical-align: top;
            padding-top: 8px;
        }

        .chat-name {
            font-size: 32px;
            font-weight: 800;
            color: #062c56;
        }

        .chat-subtitle {
            color: #086c23;
            font-size: 17px;
            margin-top: 4px;
        }

        .chat-area {
            padding: 18px;
            background: #ffffff;
            min-height: 460px;
            max-height: 520px;
            overflow-y: auto;
        }

        .message-row {
            border-bottom: 1px solid #e1edf8;
            padding: 12px 4px;
        }

        .message-sender-user {
            color: #0a58a8;
            font-weight: 800;
            font-size: 18px;
        }

        .message-sender-agent {
            color: #07801d;
            font-weight: 800;
            font-size: 18px;
        }

        .message-time {
            float: right;
            color: #6f7f8d;
            font-size: 13px;
        }

        .message-content {
            color: #111827;
            font-size: 16px;
            line-height: 1.45;
            margin-top: 6px;
            white-space: pre-wrap;
        }

        .input-area {
            padding: 14px 18px 18px 18px;
            background: #eef7ff;
            border-top: 1px solid #aacbe8;
        }

        .bottom-toolbar {
            color: #174c86;
            font-size: 15px;
            margin-top: 8px;
        }

        .offline-box {
            border: 1px solid #d4b15d;
            background: #fff8df;
            color: #5f4700;
            padding: 12px;
            border-radius: 10px;
            margin-bottom: 12px;
        }

        .footer {
            color: #4e657a;
            font-size: 13px;
            text-align: center;
            margin-top: 10px;
        }

        .stButton > button {
            border-radius: 8px;
            border: 1px solid #5c9bd5;
            background: linear-gradient(180deg, #ffffff 0%, #d8efff 100%);
            color: #063b73;
            font-weight: 700;
        }

        .stButton > button:hover {
            border: 1px solid #0b72c9;
            color: #0b4f91;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_state() -> None:
    """Initialize app state."""
    if "screen" not in st.session_state:
        st.session_state.screen = "login"

    if "user_name" not in st.session_state:
        st.session_state.user_name = "Camilla"

    if "course" not in st.session_state:
        st.session_state.course = "Engenharia de Software"

    if "campus" not in st.session_state:
        st.session_state.campus = "Alegrete"

    if "selected_contact" not in st.session_state:
        st.session_state.selected_contact = "Engenharia de Software"

    if "messages_by_contact" not in st.session_state:
        st.session_state.messages_by_contact = {}

    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = OrchestratorAgent()


def render_window_bar() -> None:
    """Render top MSN window bar."""
    st.markdown(
        """
        <div class="msn-window">
            <div class="msn-titlebar">
                <div>🟢 Pampa Live Messenger</div>
                <div class="msn-buttons"><span>—</span><span>□</span><span>×</span></div>
            </div>
            <div class="msn-menu">
                <span>Arquivo</span>
                <span>Contatos</span>
                <span>Ações</span>
                <span>Ferramentas</span>
                <span>Ajuda</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_login_screen() -> None:
    """Render login screen."""
    render_window_bar()

    st.markdown(
        """
        <div class="brand">
            <div class="brand-main">Pampa</div>
            <div class="brand-live">Live Messenger</div>
            <div class="brand-subtitle">Universidade Federal do Pampa</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="login-card">', unsafe_allow_html=True)
    st.markdown('<div class="big-avatar">👤</div>', unsafe_allow_html=True)

    with st.form("login_form"):
        user_name = st.text_input("Nome", value=st.session_state.user_name)
        course = st.text_input("Curso", value=st.session_state.course)
        campus = st.text_input("Campus", value=st.session_state.campus)
        status = st.selectbox("Entrar como", ["Disponível", "Ocupado", "Ausente"])
        remember = st.checkbox("Lembrar de mim", value=True)

        submitted = st.form_submit_button("Entrar", use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)

    if submitted:
        st.session_state.user_name = user_name or "Usuário"
        st.session_state.course = course or "Não informado"
        st.session_state.campus = campus or "Não informado"

        orchestrator = st.session_state.orchestrator
        orchestrator.user_memory.update("user_name", st.session_state.user_name)
        orchestrator.user_memory.update("course", st.session_state.course)
        orchestrator.user_memory.update("campus", st.session_state.campus)
        orchestrator.user_memory.update("status", status)

        st.session_state.screen = "contacts"
        st.rerun()


def render_profile_header() -> None:
    """Render user profile on contacts screen."""
    st.markdown(
        f"""
        <div class="profile-area">
            <div class="small-avatar">👩‍🎓</div>
            <div class="profile-text">
                <div class="profile-name">{st.session_state.user_name}</div>
                <div class="profile-status">Disponível</div>
                <div class="profile-campus">{st.session_state.course}</div>
                <div class="profile-campus">Campus {st.session_state.campus}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def contact_card(contact: dict[str, str], online: bool) -> str:
    """Return contact card HTML."""
    status_class = "contact-status-online" if online else "contact-status-offline"
    dot = "🟢" if online else "⚪"

    return f"""
    <div class="contact-card">
        <div class="contact-icon">{contact["icon"]}</div>
        <div class="contact-content">
            <div class="contact-name">{contact["name"]}</div>
            <div class="{status_class}">{dot} {contact["status"]}</div>
            <div class="contact-desc">{contact["description"]}</div>
        </div>
    </div>
    """


def render_contacts_screen() -> None:
    """Render contact list screen."""
    render_window_bar()

    st.markdown('<div class="contacts-window">', unsafe_allow_html=True)
    render_profile_header()

    st.markdown('<div class="contacts-body">', unsafe_allow_html=True)

    search = st.text_input("Buscar contatos", placeholder="Buscar contatos...")

    st.markdown('<div class="section-title">▼ Contatos online</div>', unsafe_allow_html=True)

    for contact in ONLINE_CONTACTS:
        if search and search.lower() not in contact["name"].lower():
            continue

        st.markdown(contact_card(contact, online=True), unsafe_allow_html=True)

        if st.button(f"Conversar com {contact['name']}", key=f"talk_{contact['name']}"):
            st.session_state.selected_contact = contact["name"]
            st.session_state.screen = "chat"
            st.rerun()

    st.markdown('<div class="section-title">▼ Contatos offline</div>', unsafe_allow_html=True)

    for contact in OFFLINE_CONTACTS:
        if search and search.lower() not in contact["name"].lower():
            continue

        st.markdown(contact_card(contact, online=False), unsafe_allow_html=True)

        if st.button(f"Abrir {contact['name']}", key=f"talk_{contact['name']}"):
            st.session_state.selected_contact = contact["name"]
            st.session_state.screen = "chat"
            st.rerun()

    st.markdown(
        """
        <div style="margin-top:20px; border:1px solid #aacbe8; border-radius:12px; padding:16px; background:#eef9f1;">
            <div style="font-size:28px; font-weight:900; color:#008a3d;">unipampa</div>
            <div style="font-size:14px; color:#063b73;">Informação que conecta você.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("</div></div>", unsafe_allow_html=True)


def get_selected_contact_data() -> tuple[dict[str, str], bool]:
    """Return selected contact data and online status."""
    selected = st.session_state.selected_contact

    for contact in ONLINE_CONTACTS:
        if contact["name"] == selected:
            return contact, True

    for contact in OFFLINE_CONTACTS:
        if contact["name"] == selected:
            return contact, False

    return ONLINE_CONTACTS[0], True


def get_messages() -> list[dict[str, str]]:
    """Get messages for selected contact."""
    contact = st.session_state.selected_contact

    if contact not in st.session_state.messages_by_contact:
        st.session_state.messages_by_contact[contact] = []

    return st.session_state.messages_by_contact[contact]


def add_message(role: str, content: str) -> None:
    """Add message to selected contact."""
    get_messages().append(
        {
            "role": role,
            "content": content,
            "time": datetime.now().strftime("%H:%M"),
        }
    )


def escape_html(text: str) -> str:
    """Escape HTML special characters."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def escape_html(text: str) -> str:
    """Escape HTML special characters."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def render_messages(contact_name: str) -> None:
    """Render chat messages without exposing raw HTML."""
    messages = get_messages()

    if not messages:
        st.markdown(
            '<div class="chat-area">'
            '<div style="color:#5b7187;">'
            'Nenhuma mensagem ainda. Comece a conversa abaixo.'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        return

    html_messages = []

    for message in messages:
        is_user = message["role"] == "user"
        sender = "Você" if is_user else contact_name
        sender_class = "message-sender-user" if is_user else "message-sender-agent"
        content = escape_html(message["content"]).replace("\n", "<br>")
        time = escape_html(message["time"])

        html_messages.append(
            '<div class="message-row">'
            f'<span class="{sender_class}">{sender} diz:</span>'
            f'<span class="message-time">{time}</span>'
            f'<div class="message-content">{content}</div>'
            '</div>'
        )

    chat_html = '<div class="chat-area">' + "".join(html_messages) + "</div>"

    st.markdown(chat_html, unsafe_allow_html=True)


def build_offline_message(contact: str, question: str) -> str:
    """Build email draft for offline contacts."""
    return f"""Este contato está offline no protótipo. Sugestão de mensagem para encaminhamento:

Assunto: Dúvida acadêmica - {st.session_state.course}

Olá, {contact}.

Meu nome é {st.session_state.user_name}, sou estudante do curso de {st.session_state.course}, campus {st.session_state.campus}.

Gostaria de solicitar orientação sobre a seguinte dúvida:

{question}

Agradeço desde já pela atenção.

Atenciosamente,
{st.session_state.user_name}
"""


def render_chat_screen() -> None:
    """Render chat screen."""
    render_window_bar()

    contact, online = get_selected_contact_data()
    status_text = "Disponível" if online else "Offline"
    status_color = "#078018" if online else "#777777"

    st.markdown('<div class="chat-window">', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="chat-header">
            <div class="chat-icon">{contact["icon"]}</div>
            <div class="chat-title">
                <div class="chat-name">
                    {contact["name"]}
                    <span style="font-size:18px; color:{status_color};">({status_text})</span>
                </div>
                <div class="chat-subtitle">{contact["description"]}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not online:
        st.markdown(
            """
            <div class="offline-box">
                Este contato está offline. Escreva sua dúvida e o sistema irá gerar uma mensagem de encaminhamento.
            </div>
            """,
            unsafe_allow_html=True,
        )

    render_messages(contact["name"])

    st.markdown('<div class="input-area">', unsafe_allow_html=True)

    with st.form("message_form", clear_on_submit=True):
        question = st.text_area(
            "Mensagem",
            placeholder="Digite sua mensagem aqui...",
            label_visibility="collapsed",
            height=90,
        )

        col1, col2 = st.columns([0.75, 0.25])

        with col1:
            st.markdown(
                '<div class="bottom-toolbar">😊 Compartilhar &nbsp;&nbsp; 📎 Arquivo &nbsp;&nbsp; 🎲 Atividades</div>',
                unsafe_allow_html=True,
            )

        with col2:
            submitted = st.form_submit_button("Enviar", use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    col_back, col_empty = st.columns([0.25, 0.75])

    with col_back:
        if st.button("← Voltar aos contatos", use_container_width=True):
            st.session_state.screen = "contacts"
            st.rerun()

    if submitted and question.strip():
        add_message("user", question.strip())

        if online:
            answer = st.session_state.orchestrator.answer(
                question=question.strip(),
                contact=contact["name"],
            )
        else:
            answer = build_offline_message(contact["name"], question.strip())

        add_message("assistant", answer)
        st.rerun()


def main() -> None:
    """Run Streamlit app."""
    st.set_page_config(
        page_title="Pampa Live Messenger",
        page_icon="🟢",
        layout="wide",
    )

    inject_css()
    initialize_state()

    if st.session_state.screen == "login":
        render_login_screen()
    elif st.session_state.screen == "contacts":
        render_contacts_screen()
    elif st.session_state.screen == "chat":
        render_chat_screen()

    st.markdown(
        """
        <div class="footer">
            Pampa Live Messenger | RAG com documentos institucionais | Groq + Tavily + Memória
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
