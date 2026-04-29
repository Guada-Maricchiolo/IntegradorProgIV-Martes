import { Outlet, useNavigate } from "react-router-dom";
import { useAuthStore } from "@/store/authStore";
import { logout } from "@/api/authApi";
import Sidebar from "./Sidebar";

export default function AppLayout() {
  const navigate = useNavigate();
  const { logout: clearToken } = useAuthStore();

  async function handleLogout() {
    const refreshToken = localStorage.getItem("refresh_token") ?? "";
    try {
      await logout(refreshToken);
    } catch {}
    clearToken();
    localStorage.removeItem("refresh_token");
    navigate("/login");
  }

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar onLogout={handleLogout} />
      <main className="flex-1 overflow-auto p-6">
        <Outlet />
      </main>
    </div>
  );
}
