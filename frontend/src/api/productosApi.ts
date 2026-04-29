import { api } from "./client";
import type { Insumo, InsumosPage, InsumosFilters } from "@/types";

export async function getInsumos(filters: InsumosFilters = {}): Promise<InsumosPage> {
  const params: Record<string, unknown> = {};
  if (filters.nombre) params.nombre = filters.nombre;
  if (filters.es_alergeno !== undefined) params.es_alergeno = filters.es_alergeno;
  if (filters.activo !== undefined) params.activo = filters.activo;
  params.page = filters.page ?? 1;
  params.page_size = filters.page_size ?? 10;
  const { data } = await api.get("/insumos", { params });
  return data;
}

export async function createInsumo(body: { nombre: string; descripcion?: string; es_alergeno: boolean }): Promise<Insumo> {
  const { data } = await api.post("/insumos", body);
  return data;
}

export async function updateInsumo(id: number, body: Partial<{ nombre: string; descripcion: string; es_alergeno: boolean }>): Promise<Insumo> {
  const { data } = await api.patch(`/insumos/${id}`, body);
  return data;
}

export async function deleteInsumo(id: number): Promise<void> {
  await api.delete(`/insumos/${id}`);
}

export async function reactivateInsumo(id: number): Promise<Insumo> {
  const { data } = await api.patch(`/insumos/${id}/reactivar`);
  return data;
}
