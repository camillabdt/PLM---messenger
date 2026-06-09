export type Screen = "login" | "contacts" | "chat";

export type UserStatus = "Disponível" | "Ocupado" | "Ausente" | "Offline";

export type Contact = {
  name: string;
  icon: string;
  description: string;
  online: boolean;
  status?: UserStatus;
  link?: string;
};

export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  time: string;
};

export type UserProfile = {
  userName: string;
  course: string;
  campus: string;
  status: UserStatus;
  statusMessage: string;
};
