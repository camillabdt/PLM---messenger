import { useState } from "react";
import type { Contact, UserProfile, UserStatus } from "../types";
import { WindowFrame } from "./WindowFrame";

type Props = {
  profile: UserProfile;
  contacts: Contact[];
  onUpdateProfile: (profile: UserProfile) => void;
  onSelectContact: (contact: Contact) => void;
};

const STATUS_OPTIONS: UserStatus[] = [
  "Disponível",
  "Ocupado",
  "Ausente",
  "Offline",
];

function getStatusClass(status: UserStatus | undefined) {
  if (status === "Offline") return "status-dot offline";
  if (status === "Ocupado") return "status-dot busy";
  if (status === "Ausente") return "status-dot away";
  return "status-dot available";
}

function getAvatarClass(status: UserStatus) {
  if (status === "Offline") return "profile-avatar avatar-offline";
  if (status === "Ocupado") return "profile-avatar avatar-busy";
  if (status === "Ausente") return "profile-avatar avatar-away";
  return "profile-avatar avatar-available";
}

function getContactStatus(contact: Contact): UserStatus {
  return contact.status || "Disponível";
}

export function ContactsScreen({
  profile,
  contacts,
  onUpdateProfile,
  onSelectContact,
}: Props) {
  const [search, setSearch] = useState("");
  const [editingProfile, setEditingProfile] = useState(false);
  const [draftProfile, setDraftProfile] = useState(profile);

  const visibleContacts = contacts.filter((contact) => {
    if (!search.trim()) return true;

    return contact.name.toLowerCase().includes(search.toLowerCase());
  });

  function saveProfileChanges() {
    onUpdateProfile(draftProfile);
    setEditingProfile(false);
  }

  function cancelProfileChanges() {
    setDraftProfile(profile);
    setEditingProfile(false);
  }

  function renderContact(contact: Contact) {
    const contactStatus = getContactStatus(contact);

    return (
      <button
        key={contact.name}
        className="contact-line"
        onClick={() => onSelectContact(contact)}
        title={`Abrir conversa com ${contact.name}`}
      >
        <span className={getStatusClass(contactStatus)} />
        <span className="contact-name">
          {contact.icon} {contact.name}
        </span>
        <span className="contact-status-text">({contactStatus})</span>
        <span className="contact-desc"> - {contact.description}</span>
      </button>
    );
  }

  return (
    <WindowFrame title="Windows Live Messenger" className="contacts-window">
      <div className="profile-header">
        <div className={getAvatarClass(profile.status)}>👩‍🎓</div>

        {!editingProfile && (
          <div className="profile-data">
            <div className="profile-name">
              {profile.userName}
              <span className={getStatusClass(profile.status)} />
              <span className="profile-status-text">({profile.status})</span>
            </div>

            <div className="profile-message">{profile.statusMessage}</div>

            <div className="profile-detail">
              {profile.course} · Campus {profile.campus}
            </div>

            <div className="profile-links">
              <button onClick={() => setEditingProfile(true)}>Editar perfil</button>
              <a
                href="https://unipampa.edu.br/portal/"
                target="_blank"
                rel="noreferrer"
              >
                Portal
              </a>
              <a
                href="https://guri.unipampa.edu.br/"
                target="_blank"
                rel="noreferrer"
              >
                GURI
              </a>
              <a
                href="https://sites.unipampa.edu.br/prograd/"
                target="_blank"
                rel="noreferrer"
              >
                PROGRAD
              </a>
            </div>
          </div>
        )}

        {editingProfile && (
          <div className="profile-edit">
            <input
              value={draftProfile.userName}
              onChange={(event) =>
                setDraftProfile({ ...draftProfile, userName: event.target.value })
              }
              placeholder="Nome"
            />

            <select
              value={draftProfile.status}
              onChange={(event) =>
                setDraftProfile({
                  ...draftProfile,
                  status: event.target.value as UserStatus,
                })
              }
            >
              {STATUS_OPTIONS.map((option) => (
                <option key={option}>{option}</option>
              ))}
            </select>

            <input
              value={draftProfile.statusMessage}
              onChange={(event) =>
                setDraftProfile({
                  ...draftProfile,
                  statusMessage: event.target.value,
                })
              }
              placeholder="Mensagem de status"
            />

            <input
              value={draftProfile.course}
              onChange={(event) =>
                setDraftProfile({ ...draftProfile, course: event.target.value })
              }
              placeholder="Curso"
            />

            <input
              value={draftProfile.campus}
              onChange={(event) =>
                setDraftProfile({ ...draftProfile, campus: event.target.value })
              }
              placeholder="Campus"
            />

            <div className="profile-edit-actions">
              <button onClick={saveProfileChanges}>Salvar</button>
              <button onClick={cancelProfileChanges}>Cancelar</button>
            </div>
          </div>
        )}
      </div>

      <div className="contacts-body">
        <input
          className="search-input"
          placeholder="Localizar um contato ou setor..."
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />

        <div className="group-title">▾ Contatos</div>
        {visibleContacts.map(renderContact)}

        <div className="ad-box">
          <a
            href="https://unipampa.edu.br/portal/"
            target="_blank"
            rel="noreferrer"
          >
            Pampa Live Messenger
          </a>
          <br />
          Informação institucional, tri acessível e com fontes.
        </div>
      </div>
    </WindowFrame>
  );
}
