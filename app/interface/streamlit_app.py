"""Streamlit interface for Pampa Live Messenger."""

from datetime import datetime

import streamlit as st

from app.agents.orchestrator_agent import OrchestratorAgent


ONLINE_CONTACTS = [
    {
        "name": "Engenharia de Software",
        "icon": "💻",
        "description": "PPC, matriz curricular, estágio, TCC e dados do curso.",
    },
    {
        "name": "Calendário Acadêmico",
        "icon": "📅",
        "description": "Datas, matrícula, trancamento e semestre letivo.",
    },
    {
        "name": "Normas Acadêmicas",
        "icon": "📘",
        "description": "Resoluções, regras de graduação e procedimentos.",
    },
    {
        "name": "Atividades Complementares",
        "icon": "⭐",
        "description": "ACG, carga horária, comprovação e grupos.",
    },
]

OFFLINE_CONTACTS = [
    {
        "name": "Coordenação ES",
        "icon": "👤",
        "description": "Setor offline. Gera mensagem para encaminhamento.",
    },
    {
        "name": "Secretaria Acadêmica",
        "icon": "📨",
        "description": "Setor offline. Gera mensagem para encaminhamento.",
    },
    {
        "name": "PRAEC",
        "icon": "🏛️",
        "description": "Setor offline. Assistência estudantil.",
    },
    {
        "name": "NUDE",
        "icon": "🧩",
        "description": "Setor offline. Apoio educacional.",
    },
]


def inject_css() -> None:
    """Inject CSS."""
    st.markdown(
        """
        <style>
        html, body, .stApp {
            background: #dff0fb !important;
            font-family: "Segoe UI", Arial, sans-serif;
        }

        header[data-testid="stHeader"],
        div[data-testid="stToolbar"] {
            display: none;
        }

        .block-container {
            max-width: 780px;
            padding-top: 22px;
            padding-bottom: 20px;
        }

        .window {
            width: 720px;
            margin: 0 auto;
            border: 1px solid #2b6faa;
            border-radius: 7px;
            overflow: hidden;
            background: #ffffff;
            box-shadow: 0 5px 16px rgba(0, 45, 90, 0.25);
        }

        .window-small {
            width: 560px;
        }

        .window-contacts {
            width: 560px;
        }

        .titlebar {
            height: 32px;
            background: linear-gradient(#42a5ef, #0c72c7 52%, #075da3);
            color: white;
            padding: 0 10px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-size: 14px;
            font-weight: 700;
        }

        .title-left {
            display: flex;
            align-items: center;
            gap: 7px;
        }

        .orb {
            width: 15px;
            height: 15px;
            border-radius: 50%;
            background: linear-gradient(#b7e85b, #58b52c);
        }

        .buttons span {
            display: inline-block;
            width: 18px;
            height: 17px;
            line-height: 15px;
            margin-left: 4px;
            text-align: center;
            border: 1px solid rgba(255,255,255,0.65);
            border-radius: 3px;
            background: rgba(255,255,255,0.22);
            font-size: 10px;
        }

        .menu {
            height: 28px;
            background: linear-gradient(#ffffff, #dceeff);
            border-bottom: 1px solid #98bfe1;
            display: flex;
            align-items: center;
            gap: 24px;
            padding: 0 10px;
            color: #063b73;
            font-size: 12px;
        }

        .login-body {
            min-height: 410px;
            padding: 34px 48px 16px 48px;
            background:
                radial-gradient(circle at 70% 12%, rgba(255,255,255,0.95), rgba(255,255,255,0.15) 30%, transparent 50%),
                linear-gradient(180deg, #dff6ff 0%, #ffffff 55%, #f6fbff 100%);
        }

        .login-title {
            color: #22516f;
            font-size: 25px;
            line-height: 1.25;
            font-weight: 300;
            margin-left: 120px;
            margin-bottom: 26px;
        }

        .login-row {
            display: flex;
            gap: 22px;
            justify-content: center;
            align-items: flex-start;
        }

        .login-avatar {
            width: 104px;
            height: 104px;
            border: 3px solid #52c252;
            border-radius: 8px;
            background: linear-gradient(#ffffff, #b6dbf8);
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 58px;
            box-shadow: 0 2px 7px rgba(0,80,140,0.22);
        }

        .login-footer {
            margin-top: 58px;
            color: #8a9aaa;
            font-size: 11px;
            display: flex;
            gap: 24px;
        }

        .profile {
            min-height: 84px;
            background:
                radial-gradient(circle at 78% 12%, rgba(255,255,255,0.95), rgba(255,255,255,0.20) 30%, transparent 48%),
                linear-gradient(180deg, #dff5ff 0%, #ffffff 62%, #eef9ff 100%);
            border-bottom: 1px solid #9bc1e5;
            padding: 10px 12px;
            display: flex;
            gap: 12px;
            align-items: flex-start;
        }

        .profile-avatar {
            width: 62px;
            height: 62px;
            border: 3px solid #30b94a;
            border-radius: 7px;
            background: linear-gradient(#ffffff, #9ed1fb);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 33px;
            box-shadow: 0 2px 6px rgba(0, 60, 120, 0.22);
        }

        .profile-name {
            font-size: 22px;
            font-weight: 400;
            color: #173b5c;
            margin-top: 5px;
        }

        .profile-status {
            color: #333;
            font-size: 12px;
        }

        .profile-info {
            color: #4d6477;
            font-size: 12px;
            margin-top: 2px;
        }

        .contacts-body {
            padding: 8px 9px 10px 9px;
            background: #ffffff;
        }

        .section {
            font-size: 12px;
            font-weight: 700;
            color: #333;
            border-top: 1px solid #d7e7f4;
            padding-top: 6px;
            margin-top: 7px;
            margin-bottom: 4px;
        }

        .contact-line {
            display: flex;
            align-items: center;
            gap: 6px;
            min-height: 25px;
            padding: 2px 4px;
            border: 1px solid transparent;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .contact-line:hover {
            background: #dff1ff;
            border: 1px solid #a8d0ed;
        }

        .contact-name {
            color: #111;
            font-size: 12px;
        }

        .contact-meta {
            color: #5b5b5b;
            font-size: 11px;
        }

        .chat-header {
            min-height: 122px;
            padding: 14px 16px;
            display: flex;
            align-items: flex-start;
            gap: 18px;
            background:
                radial-gradient(circle at 75% 20%, rgba(255,255,255,0.95), rgba(255,255,255,0.12) 28%, transparent 45%),
                linear-gradient(180deg, #dff5ff 0%, #ffffff 52%, #e5f7ff 100%);
            border-bottom: 1px solid #9bc1e5;
        }

        .chat-avatar {
            width: 92px;
            height: 92px;
            border: 3px solid #34b849;
            border-radius: 10px;
            background: linear-gradient(#ffffff, #9ed1fb);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 46px;
            box-shadow: 0 2px 6px rgba(0, 60, 120, 0.25);
        }

        .chat-name {
            color: #173b5c;
            font-size: 25px;
            font-weight: 500;
            margin-top: 8px;
        }

        .chat-status {
            color: #444;
            font-size: 13px;
            font-weight: 500;
        }

        .chat-desc {
            color: #4c6477;
            font-size: 13px;
            margin-top: 3px;
        }

        .yellow-warning {
            background: #fff8bf;
            border: 1px solid #d8be45;
            color: #4a3a00;
            font-size: 12px;
            padding: 7px 10px;
            margin: 8px 12px 0 122px;
            border-radius: 2px;
        }

        .chat-area {
            height: 320px;
            overflow-y: auto;
            background: #ffffff;
            padding: 10px 14px;
            margin: 0 12px;
            border-left: 1px solid #b6d1e8;
            border-right: 1px solid #b6d1e8;
            border-bottom: 1px solid #b6d1e8;
        }

        .message {
            padding: 4px 0;
        }

        .sender {
            color: #555;
            font-size: 13px;
            font-weight: 500;
        }

        .time {
            float: right;
            color: #777;
            font-size: 10px;
        }

        .message-content {
            margin-top: 1px;
            margin-left: 18px;
            color: #222;
            font-size: 13px;
            line-height: 1.35;
            white-space: pre-wrap;
        }

        .source-line {
            display: block;
            margin-top: 8px;
            color: #777;
            font-size: 11px;
        }

        .input-area {
            margin: 0 12px 12px 12px;
            padding: 7px 8px 8px 8px;
            background: #eefaff;
            border: 1px solid #b6d1e8;
            border-top: 0;
        }

        .toolbar {
            font-size: 13px;
            color: #285f8f;
            padding-top: 2px;
        }

        textarea {
            height: 48px !important;
            min-height: 48px !important;
            max-height: 48px !important;
            background: #ffffff !important;
            border: 1px solid #bad2e6 !important;
            font-size: 13px !important;
        }

        .stButton > button {
            min-height: 26px;
            font-size: 12px;
            border-radius: 4px;
            border: 1px solid #4d91c9;
            background: linear-gradient(#ffffff, #d7efff);
            color: #003b73;
        }

        .contacts-body .stButton > button {
            min-height: 20px;
            height: 20px;
            padding: 0 6px;
            font-size: 10px;
            color: #1b6aa8;
            background: transparent;
            border: 0;
            text-align: left;
        }

        .back-wrap {
            width: 720px;
            margin: 8px auto 0 auto;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_state() -> None:
    """Initialize session state."""
    if "screen" not in st.session_state:
        st.session_state.screen = "login"
    if "user_name" not in st.session_state:
        st.session_state.user_name = "Camilla"
    if "course" not in st.session_state:
        st.session_state.course = "Engenharia de Software"
    if "campus" not in st.session_state:
        st.session_state.campus = "Alegrete"
    if "selected_contact" not in st.session_state:
        st.session_state.selected_contact = ONLINE_CONTACTS[0]
    if "messages_by_contact" not in st.session_state:
        st.session_state.messages_by_contact = {}
    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = OrchestratorAgent()


def render_titlebar(title: str = "Windows Live Messenger") -> None:
    """Render titlebar."""
    st.markdown(
        f"""
        <div class="titlebar">
            <div class="title-left">
                <div class="orb"></div>
                <div>{title}</div>
            </div>
            <div class="buttons"><span>–</span><span>□</span><span>×</span></div>
        </div>
        <div class="menu">
            <span>Fotos</span>
            <span>Arquivos</span>
            <span>Vídeo</span>
            <span>Chamada</span>
            <span>Atividades</span>
            <span>Histórico</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_login() -> None:
    """Render login screen."""
    st.markdown('<div class="window window-small">', unsafe_allow_html=True)
    render_titlebar()

    st.markdown(
        """
        <div class="login-body">
            <div class="login-title">
                Entrar no<br>
                <strong>Pampa Live Messenger</strong>
            </div>
            <div class="login-row">
                <div class="login-avatar">👤</div>
                <div style="width: 250px;">
        """,
        unsafe_allow_html=True,
    )

    with st.form("login_form"):
        user_name = st.text_input("E-mail institucional ou nome", value=st.session_state.user_name)
        course = st.text_input("Curso", value=st.session_state.course)
        campus = st.text_input("Campus", value=st.session_state.campus)
        status = st.selectbox("Entrar como", ["Disponível", "Ocupado", "Ausente"])

        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("Entrar", use_container_width=True)
        with col2:
            cancelled = st.form_submit_button("Cancelar", use_container_width=True)

    st.markdown(
        """
                </div>
            </div>
            <div class="login-footer">
                <span>Declaração de privacidade</span>
                <span>Termos de uso</span>
                <span>Status do servidor</span>
                <span>Sobre</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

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

    if cancelled:
        st.rerun()


def render_contacts() -> None:
    """Render contacts screen."""
    st.markdown('<div class="window window-contacts">', unsafe_allow_html=True)
    render_titlebar()

    st.markdown(
        f"""
        <div class="profile">
            <div class="profile-avatar">👩‍🎓</div>
            <div>
                <div class="profile-name">{st.session_state.user_name} <span style="font-size:12px;">(Disponível)</span></div>
                <div class="profile-info">Quero informação institucional com fontes...</div>
                <div class="profile-info">{st.session_state.course} · Campus {st.session_state.campus}</div>
            </div>
        </div>
        <div class="contacts-body">
        """,
        unsafe_allow_html=True,
    )

    search = st.text_input("Buscar contatos", placeholder="Pesquisar contatos na Web...", label_visibility="collapsed")

    st.markdown('<div class="section">Online</div>', unsafe_allow_html=True)

    for contact in ONLINE_CONTACTS:
        if search and search.lower() not in contact["name"].lower():
            continue

        st.markdown(
            f"""
            <div class="contact-line">
                <span>🟢</span>
                <span class="contact-name">{contact["icon"]} {contact["name"]}</span>
                <span class="contact-meta"> - {contact["description"]}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(f"Abrir conversa com {contact['name']}", key=f"online_{contact['name']}", use_container_width=True):
            st.session_state.selected_contact = contact
            st.session_state.screen = "chat"
            st.rerun()

    st.markdown('<div class="section">Offline</div>', unsafe_allow_html=True)

    for contact in OFFLINE_CONTACTS:
        if search and search.lower() not in contact["name"].lower():
            continue

        st.markdown(
            f"""
            <div class="contact-line">
                <span>⚪</span>
                <span class="contact-name">{contact["icon"]} {contact["name"]}</span>
                <span class="contact-meta"> - {contact["description"]}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(f"Abrir conversa com {contact['name']}", key=f"offline_{contact['name']}", use_container_width=True):
            st.session_state.selected_contact = contact
            st.session_state.screen = "chat"
            st.rerun()

    st.markdown(
        """
        <div style="border-top:1px solid #d7e7f4; margin-top:8px; padding-top:8px; color:#3d647f; font-size:11px;">
            Advertisement · Pampa Live Messenger<br>
            Informação institucional, tri acessível e com fontes.
        </div>
        </div></div>
        """,
        unsafe_allow_html=True,
    )


def is_offline(contact: dict[str, str]) -> bool:
    """Check if contact is offline."""
    return contact in OFFLINE_CONTACTS


def get_welcome_message(contact: dict[str, str]) -> str:
    """Return welcome message."""
    if is_offline(contact):
        return f"Olha só, este contato está offline. Escreve tua dúvida que eu monto uma mensagem para {contact['name']}."
    return f"Tri, estás conversando com {contact['name']}. Pode perguntar sobre {contact['description'].replace('.', '').lower()}"


def get_messages() -> list[dict[str, str]]:
    """Get messages."""
    contact = st.session_state.selected_contact
    name = contact["name"]

    if name not in st.session_state.messages_by_contact:
        st.session_state.messages_by_contact[name] = [
            {"role": "assistant", "content": get_welcome_message(contact), "time": datetime.now().strftime("%H:%M")}
        ]

    return st.session_state.messages_by_contact[name]


def add_message(role: str, content: str) -> None:
    """Add message."""
    get_messages().append({"role": role, "content": content, "time": datetime.now().strftime("%H:%M")})


def escape_html(text: str) -> str:
    """Escape HTML."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def format_message_content(content: str) -> str:
    """Format message."""
    lines = escape_html(content).split("\n")
    formatted = []

    for line in lines:
        if line.startswith("Fonte:"):
            formatted.append(f'<span class="source-line">{line}</span>')
        else:
            formatted.append(line)

    return "<br>".join(formatted)


def render_chat_messages(contact_name: str) -> None:
    """Render chat messages."""
    rows = []

    for message in get_messages():
        sender = "Você" if message["role"] == "user" else contact_name
        content = format_message_content(message["content"])
        time = escape_html(message["time"])

        rows.append(
            '<div class="message">'
            f'<span class="sender">{sender} diz:</span>'
            f'<span class="time">{time}</span>'
            f'<div class="message-content">{content}</div>'
            '</div>'
        )

    st.markdown('<div class="chat-area">' + "".join(rows) + "</div>", unsafe_allow_html=True)


def build_offline_response(contact_name: str, question: str) -> str:
    """Build offline message."""
    return f"""Sugestão de mensagem para encaminhamento:

Assunto: Dúvida acadêmica - {st.session_state.course}

Olá, {contact_name}.

Meu nome é {st.session_state.user_name}, sou estudante do curso de {st.session_state.course}, campus {st.session_state.campus}.

Gostaria de solicitar orientação sobre a seguinte dúvida:

{question}

Agradeço desde já pela atenção.

Atenciosamente,
{st.session_state.user_name}
"""


def render_chat() -> None:
    """Render chat screen."""
    contact = st.session_state.selected_contact
    offline = is_offline(contact)
    status = "Offline" if offline else "Disponível"

    st.markdown('<div class="window">', unsafe_allow_html=True)
    render_titlebar(contact["name"])

    st.markdown(
        f"""
        <div class="chat-header">
            <div class="chat-avatar">{contact["icon"]}</div>
            <div>
                <div class="chat-name">{contact["name"]} <span class="chat-status">({status})</span></div>
                <div class="chat-desc">{contact["description"]}</div>
            </div>
        </div>
        <div class="yellow-warning">💡 {contact["name"]} {'está offline. Escreve tua dúvida e eu monto um encaminhamento.' if offline else 'está disponível para responder com base nos documentos institucionais.'}</div>
        """,
        unsafe_allow_html=True,
    )

    render_chat_messages(contact["name"])

    st.markdown('<div class="input-area">', unsafe_allow_html=True)

    with st.form("message_form", clear_on_submit=True):
        question = st.text_area("Mensagem", placeholder="Digite sua mensagem aqui...", label_visibility="collapsed", height=48)
        col1, col2 = st.columns([0.72, 0.28])

        with col1:
            st.markdown('<div class="toolbar">😊 Compartilhar &nbsp;&nbsp; 📎 Arquivo &nbsp;&nbsp; 🎲 Atividades</div>', unsafe_allow_html=True)

        with col2:
            submitted = st.form_submit_button("Enviar", use_container_width=True)

    st.markdown("</div></div>", unsafe_allow_html=True)

    st.markdown('<div class="back-wrap">', unsafe_allow_html=True)
    if st.button("← Voltar aos contatos"):
        st.session_state.screen = "contacts"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    if submitted and question.strip():
        add_message("user", question.strip())

        if offline:
            answer = build_offline_response(contact["name"], question.strip())
        else:
            answer = st.session_state.orchestrator.answer(question=question.strip(), contact=contact["name"])

        add_message("assistant", answer)
        st.rerun()


def main() -> None:
    """Run app."""
    st.set_page_config(page_title="Pampa Live Messenger", page_icon="🟢", layout="centered")
    inject_css()
    initialize_state()

    if st.session_state.screen == "login":
        render_login()
    elif st.session_state.screen == "contacts":
        render_contacts()
    elif st.session_state.screen == "chat":
        render_chat()


if __name__ == "__main__":
    main()
