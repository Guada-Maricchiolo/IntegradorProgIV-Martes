import axios from "axios";

const base = "http://localhost:8000/api/v1/auth";

export async function login(email: string, password: string) {
  const { data } = await axios.post(`${base}/login`, { email, password });
  return data as { access_token: string; refresh_token: string };
}

export async function logout(refreshToken: string) {
  await axios.post(`${base}/logout`, { refresh_token: refreshToken });
}
