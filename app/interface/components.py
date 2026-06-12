"""Reusable Streamlit components for the Pampa Live Messenger interface."""

import html


ONLINE_CONTACTS = [
    {
        "name": "Engenharia de Software",
        "description": "PPC, matriz, estágio, TCC e dados do curso",
        "icon": "💻",
    },
    {
        "name": "Calendário Acadêmico",
        "description": "Datas, matrícula, trancamento e semestre letivo",
        "icon": "📅",
    },
    {
        "name": "Normas Acadêmicas",
        "description": "Resoluções, regras de graduação e procedimentos",
        "icon": "📘",
    },
    {
        "name": "Atividades Complementares",
        "description": "ACG, carga horária, comprovação e grupos",
        "icon": "⭐",
    },
]

OFFLINE_CONTACTS = [
    {
        "name": "Coordenação ES",
        "description": "Offline - gerar mensagem para encaminhamento",
        "icon": "👤",
    },
    {
        "name": "Secretaria Acadêmica",
        "description": "Offline - gerar mensagem para encaminhamento",
        "icon": "📨",
    },
    {
        "name": "PRAEC",
        "description": "Offline - assistência estudantil",
        "icon": "🏛️",
    },
    {
        "name": "NUDE",
        "description": "Offline - apoio educacional",
        "icon": "🧩",
    },
]


def inject_css() -> None:
    """Return CSS for MSN-inspired interface."""
    import streamlit as st

    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #eaf6ff 0%, #ffffff 100%);
        }

        .main .block-container {
            padding-top: 1.2rem;
            max-width: 1200px;
        }

        .msn-window {
            border: 1px solid #6aa5d8;
            border-radius: 12px;
            background: #f8fcff;
            box-shadow: 0 6px 18px rgba(20, 70, 120, 0.18);
            overflow: hidden;
            margin-bottom: 1rem;
        }

        .msn-titlebar {
            background: linear-gradient(180deg, #2d91e5 0%, #0b63bd 100%);
            color: white;
            padding: 10px 14px;
            font-size: 20px;
            font-weight: 700;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .window-buttons span {
            display: inline-block;
            width: 24px;
            height: 22px;
            margin-left: 4px;
            text-align: center;
            border-radius: 4px;
            background: rgba(255,255,255,0.22);
            border: 1px solid rgba(255,255,255,0.45);
            font-size: 14px;
        }

        .msn-menu {
            background: linear-gradient(180deg, #ffffff 0%, #d9ebff 100%);
            border-bottom: 1px solid #9bc3e6;
            padding: 6px 14px;
            color: #0b376d;
            font-size: 15px;
        }

        .msn-menu span {
            margin-right: 26px;
        }

        .profile-card {
            background: linear-gradient(180deg, #ffffff 0%, #e7f6ff 100%);
            border: 1px solid #a7c7e7;
            border-radius: 10px;
            padding: 14px;
            margin-bottom: 12px;
        }

        .avatar {
            width: 78px;
            height: 78px;
            border-radius: 10px;
            border: 4px solid #48c04f;
            background: linear-gradient(180deg, #e6f4ff 0%, #8fc4f4 100%);
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 38px;
            float: left;
            margin-right: 12px;
        }

        .contact-box {
            border: 1px solid #b7d4ee;
            background: #ffffff;
            border-radius: 10px;
            padding: 12px;
            min-height: 660px;
        }

        .contact-section {
            color: #174c86;
            font-weight: 700;
            margin-top: 12px;
            margin-bottom: 8px;
            border-top: 1px solid #d5e6f7;
            padding-top: 10px;
        }

        .contact-item {
            display: flex;
            align-items: center;
            border-radius: 10px;
            padding: 10px 8px;
            margin-bottom: 6px;
            background: linear-gradient(180deg, #ffffff 0%, #eef8ff 100%);
            border: 1px solid #d7e8f8;
        }

        .contact-item.selected {
            background: linear-gradient(180deg, #d9efff 0%, #bde2ff 100%);
            border: 1px solid #6bb5f0;
        }

        .status-dot {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
            flex-shrink: 0;
        }

        .online-dot {
            background: #31c53d;
            box-shadow: 0 0 4px #31c53d;
        }

        .offline-dot {
            background: #b6b6b6;
        }

        .contact-icon {
            width: 42px;
            height: 42px;
            border-radius: 8px;
            border: 1px solid #b5c7d8;
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 22px;
            margin-right: 10px;
            background: #f5fbff;
        }

        .contact-name {
            font-weight: 700;
            color: #082f5f;
        }

        .contact-desc {
            font-size: 12px;
            color: #4c5f72;
        }

        .chat-header {
            background: linear-gradient(90deg, #eef9ff 0%, #ffffff 72%, #d9f0ff 100%);
            border: 1px solid #b7d4ee;
            border-radius: 10px;
            padding: 16px;
            margin-bottom: 12px;
            min-height: 105px;
        }

        .chat-agent-icon {
            width: 72px;
            height: 72px;
            border-radius: 12px;
            border: 3px solid #34ba47;
            background: linear-gradient(180deg, #ffffff 0%, #b9e1ff 100%);
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 34px;
            float: left;
            margin-right: 18px;
        }

        .chat-panel {
            border: 1px solid #a9cdeb;
            border-radius: 10px;
            background: #ffffff;
            padding: 16px;
            height: 540px;
            overflow-y: auto;
        }

        .message {
            border-bottom: 1px solid #e2edf7;
            padding: 12px 6px;
            margin-bottom: 6px;
        }

        .message-user .sender {
            color: #0b5cad;
            font-weight: 700;
            font-size: 18px;
        }

        .message-assistant .sender {
            color: #078018;
            font-weight: 700;
            font-size: 18px;
        }

        .message-content {
            white-space: pre-wrap;
            color: #111827;
            font-size: 16px;
            line-height: 1.45;
            margin-top: 6px;
        }

        .message-time {
            float: right;
            color: #7a8896;
            font-size: 13px;
        }

        .offline-warning {
            border: 1px solid #d9b36a;
            background: #fff7df;
            border-radius: 10px;
            padding: 12px;
            color: #5c4300;
            margin-bottom: 12px;
        }

        .footer-note {
            color: #4f6477;
            font-size: 13px;
            padding: 8px 4px;
        }

        .unipampa-badge {
            margin-top: 16px;
            border: 1px solid #a7c7e7;
            border-radius: 10px;
            padding: 14px;
            background: linear-gradient(180deg, #ffffff 0%, #eaf8f0 100%);
            color: #008a3d;
            font-size: 24px;
            font-weight: 800;
            text-align: center;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_window_header() -> None:
    """Render top window header."""
    import streamlit as st

    st.markdown(
        """
        <div class="msn-window">
            <div class="msn-titlebar">
                <div>🟢 Pampa Live Messenger</div>
                <div class="window-buttons">
                    <span>—</span><span>□</span><span>×</span>
                </div>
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


def render_profile(user_name: str, course: str, campus: str) -> None:
    """Render user profile card."""
    import streamlit as st

    safe_name = html.escape(user_name)
    safe_course = html.escape(course)
    safe_campus = html.escape(campus)

    st.markdown(
        f"""
        <div class="profile-card">
            <div class="avatar">👩‍🎓</div>
            <div style="font-size: 22px; font-weight: 800; color: #082f5f;">{safe_name}</div>
            <div style="color: #188a24; font-weight: 700;">Disponível</div>
            <div style="color: #4c5f72;">{safe_course}</div>
            <div style="color: #4c5f72;">Campus {safe_campus}</div>
            <div style="clear: both;"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_contact_item(
    name: str,
    description: str,
    icon: str,
    online: bool,
    selected: bool,
) -> str:
    """Build a contact item HTML block."""
    selected_class = " selected" if selected else ""
    dot_class = "online-dot" if online else "offline-dot"
    safe_name = html.escape(name)
    safe_description = html.escape(description)

    return f"""
    <div class="contact-item{selected_class}">
        <div class="status-dot {dot_class}"></div>
        <div class="contact-icon">{icon}</div>
        <div>
            <div class="contact-name">{safe_name}</div>
            <div class="contact-desc">{safe_description}</div>
        </div>
    </div>
    """


def render_chat_history(messages: list[dict[str, str]], contact: str) -> None:
    """Render chat history."""
    import streamlit as st

    rendered_messages = []

    for message in messages:
        role = message["role"]
        content = html.escape(message["content"])
        content = content.replace("\n", "<br>")
        sender = "Você" if role == "user" else contact
        css_class = "message-user" if role == "user" else "message-assistant"

        rendered_messages.append(
            f"""
            <div class="message {css_class}">
                <span class="sender">{html.escape(sender)} diz:</span>
                <span class="message-time">{message.get("time", "")}</span>
                <div class="message-content">{content}</div>
            </div>
            """
        )

    body = "\n".join(rendered_messages) or (
        '<div style="color:#607086;">Nenhuma mensagem ainda. Comece a conversa abaixo.</div>'
    )

    st.markdown(f'<div class="chat-panel">{body}</div>', unsafe_allow_html=True)
