import { useState } from "react";
import { sendMessage } from "../api/client";
import type { ChatMessage, Contact } from "../types";
import { WindowFrame } from "./WindowFrame";

type Props = {
  contact: Contact;
  onBack: () => void;
};

function now() {
  return new Date().toLocaleTimeString("pt-BR", {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function welcomeMessage(contact: Contact): ChatMessage {
  if (!contact.online) {
    return {
      role: "assistant",
      content: `Olha só, este contato está offline. Escreve tua dúvida que eu monto uma mensagem para ${contact.name}.`,
      time: now(),
    };
  }

  return {
    role: "assistant",
    content: `Tri, estás conversando com ${contact.name}. Pode perguntar sobre ${contact.description.toLowerCase()}`,
    time: now(),
  };
}

export function ChatScreen({ contact, onBack }: Props) {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([
    welcomeMessage(contact),
  ]);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();

    if (!message.trim()) return;

    const userMessage: ChatMessage = {
      role: "user",
      content: message,
      time: now(),
    };

    setMessages((current) => [...current, userMessage]);
    setMessage("");
    setLoading(true);

    try {
      let answer = "";

      if (!contact.online) {
        answer = `Sugestão de mensagem para encaminhamento:\n\nOlá, ${contact.name}.\n\nGostaria de solicitar orientação sobre a seguinte dúvida:\n\n${message}\n\nAgradeço desde já pela atenção.`;
      } else {
        const response = await sendMessage(contact.name, message);
        answer = response.answer;
      }

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: answer,
          time: now(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <WindowFrame title={contact.name} className="chat-window">
        <div className="chat-header">
          <div className="chat-avatar">{contact.icon}</div>
          <div>
            <div className="chat-name">
              {contact.name}{" "}
              <span>({contact.online ? "Disponível" : "Offline"})</span>
            </div>
            <div className="chat-description">{contact.description}</div>
          </div>
        </div>

        <div className="yellow-warning">
          💡{" "}
          {contact.online
            ? `${contact.name} está disponível para responder com base nos documentos institucionais.`
            : `${contact.name} está offline. Escreve tua dúvida e eu monto um encaminhamento.`}
        </div>

        <div className="chat-area">
          {messages.map((item, index) => (
            <div className="chat-message" key={`${item.time}-${index}`}>
              <div className="message-header">
                <span>{item.role === "user" ? "Você" : contact.name} diz:</span>
                <span>{item.time}</span>
              </div>
              <div className="message-content">{item.content}</div>
            </div>
          ))}

          {loading && (
            <div className="typing">Digitando resposta com base nos documentos...</div>
          )}
        </div>

        <form className="input-area" onSubmit={handleSubmit}>
          <textarea
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Digite sua mensagem aqui..."
          />

          <div className="input-footer">
            <div>😊 Compartilhar &nbsp;&nbsp; 📎 Arquivo &nbsp;&nbsp; 🎲 Atividades</div>
            <button type="submit" disabled={loading}>
              Enviar
            </button>
          </div>
        </form>
      </WindowFrame>

      <div className="back-wrapper">
        <button onClick={onBack}>← Voltar aos contatos</button>
      </div>
    </>
  );
}
