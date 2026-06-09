import axios from "axios";

export const api = axios.create({
  baseURL: "http://localhost:8000",
});

export async function saveProfile(profile: {
  user_name: string;
  course: string;
  campus: string;
  status: string;
}) {
  const response = await api.post("/profile", profile);
  return response.data;
}

export async function sendMessage(contact: string, message: string) {
  const response = await api.post("/chat", {
    contact,
    message,
  });

  return response.data as {
    contact: string;
    answer: string;
  };
}

export async function getContacts() {
  const response = await api.get("/contacts");
  return response.data;
}
