import { useState } from "react";
import { WindowFrame } from "./WindowFrame";
import { saveProfile } from "../api/client";
import type { UserProfile, UserStatus } from "../types";

type Props = {
  onLogin: (profile: UserProfile) => void;
};

const STATUS_OPTIONS: UserStatus[] = [
  "Disponível",
  "Ocupado",
  "Ausente",
  "Offline",
];

export function LoginScreen({ onLogin }: Props) {
  const [userName, setUserName] = useState("Camilla");
  const [course, setCourse] = useState("Engenharia de Software");
  const [campus, setCampus] = useState("Alegrete");
  const [status, setStatus] = useState<UserStatus>("Disponível");
  const [statusMessage, setStatusMessage] = useState(
    "Quero informação institucional com fontes..."
  );

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();

    await saveProfile({
      user_name: userName,
      course,
      campus,
      status,
    });

    onLogin({
      userName,
      course,
      campus,
      status,
      statusMessage,
    });
  }

  return (
    <WindowFrame title="Windows Live Messenger" className="login-window">
      <div className="login-body">
        <div className="login-title">
          Entrar no
          <br />
          <strong>Pampa Live Messenger</strong>
        </div>

        <form className="login-main" onSubmit={handleSubmit}>
          <div className="login-avatar">👤</div>

          <div className="login-form">
            <input
              value={userName}
              onChange={(event) => setUserName(event.target.value)}
              placeholder="E-mail institucional ou nome"
            />

            <input
              value={course}
              onChange={(event) => setCourse(event.target.value)}
              placeholder="Curso"
            />

            <input
              value={campus}
              onChange={(event) => setCampus(event.target.value)}
              placeholder="Campus"
            />

            <input
              value={statusMessage}
              onChange={(event) => setStatusMessage(event.target.value)}
              placeholder="Mensagem de status"
            />

            <label className="status-select">
              Entrar como:
              <select
                value={status}
                onChange={(event) => setStatus(event.target.value as UserStatus)}
              >
                {STATUS_OPTIONS.map((option) => (
                  <option key={option}>{option}</option>
                ))}
              </select>
            </label>

            <label className="checkbox-line">
              <input type="checkbox" /> Lembrar minhas informações
            </label>

            <label className="checkbox-line disabled">
              <input type="checkbox" disabled /> Entrar automaticamente
            </label>

            <div className="login-actions">
              <button type="submit">Entrar</button>
              <button type="button">Cancelar</button>
            </div>
          </div>
        </form>

        <div className="login-register">
          Não possui um Pampa Live ID? <span>Inscreva-se</span>
        </div>

        <div className="login-footer">
          <a href="https://unipampa.edu.br/portal/" target="_blank" rel="noreferrer">
            Portal UNIPAMPA
          </a>
          <a href="https://sites.unipampa.edu.br/prograd/" target="_blank" rel="noreferrer">
            PROGRAD
          </a>
          <a href="https://guri.unipampa.edu.br/" target="_blank" rel="noreferrer">
            GURI
          </a>
          <span>Sobre</span>
        </div>
      </div>
    </WindowFrame>
  );
}
