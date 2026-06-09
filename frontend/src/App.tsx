import { useEffect, useState } from "react";
import "./App.css";
import { getContacts } from "./api/client";
import { ChatScreen } from "./components/ChatScreen";
import { ContactsScreen } from "./components/ContactsScreen";
import { LoginScreen } from "./components/LoginScreen";
import type { Contact, Screen, UserProfile } from "./types";

export default function App() {
  const [screen, setScreen] = useState<Screen>("login");
  const [profile, setProfile] = useState<UserProfile>({
    userName: "Camilla",
    course: "Engenharia de Software",
    campus: "Alegrete",
    status: "Disponível",
    statusMessage: "Quero informação institucional com fontes...",
  });
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [selectedContact, setSelectedContact] = useState<Contact | null>(null);

  useEffect(() => {
    async function loadContacts() {
      const data = await getContacts();

      const statusByContact: Record<string, Contact["status"]> = {
        "Engenharia de Software": "Disponível",
        "Calendário Acadêmico": "Ausente",
        "Normas Acadêmicas": "Ocupado",
        "Atividades Complementares": "Disponível",
        "Coordenação ES": "Offline",
        "Secretaria Acadêmica": "Offline",
        "PRAEC": "Ausente",
        "NUDE": "Offline",
      };

      const onlineContacts: Contact[] = data.online.map(
        (contact: Omit<Contact, "online">) => ({
          ...contact,
          online: true,
          status: statusByContact[contact.name] || "Disponível",
        })
      );

      const offlineContacts: Contact[] = data.offline.map(
        (contact: Omit<Contact, "online">) => ({
          ...contact,
          online: true,
          status: statusByContact[contact.name] || "Offline",
        })
      );

      setContacts([...onlineContacts, ...offlineContacts]);
    }

    loadContacts();
  }, []);

  return (
    <div className="app-background">
      {screen === "login" && (
        <LoginScreen
          onLogin={(nextProfile) => {
            setProfile({
              ...nextProfile,
              statusMessage:
                nextProfile.statusMessage ||
                "Quero informação institucional com fontes...",
            });
            setScreen("contacts");
          }}
        />
      )}

      {screen === "contacts" && (
        <ContactsScreen
          profile={profile}
          contacts={contacts}
          onUpdateProfile={setProfile}
          onSelectContact={(contact) => {
            setSelectedContact(contact);
            setScreen("chat");
          }}
        />
      )}

      {screen === "chat" && selectedContact && (
        <ChatScreen
          contact={selectedContact}
          onBack={() => setScreen("contacts")}
        />
      )}
    </div>
  );
}
