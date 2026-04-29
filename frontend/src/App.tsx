import { Routes, Route, Navigate } from "react-router-dom";
import LoginPage from "@/features/auth/LoginPage";
import ProtectedRoute from "@/components/ProtectedRoute";
import AppLayout from "@/components/Layout/AppLayout";
import ProductosPage from "@/features/productos/ProductosPage";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/insumos" element={<ProductosPage />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/insumos" replace />} />
    </Routes>
  );
}
