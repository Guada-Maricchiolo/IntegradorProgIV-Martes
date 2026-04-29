import { useState, useCallback } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  getInsumos,
  createInsumo,
  updateInsumo,
  deleteInsumo,
  reactivateInsumo,
} from "@/api/productosApi";
import type { Insumo, InsumosFilters } from "@/types";
import ProductoModal from "./ProductoModal";
import DeleteConfirmModal from "./DeleteConfirmModal";

const PAGE_SIZE = 10;

export default function ProductosPage() {
  const queryClient = useQueryClient();

  const [filters, setFilters] = useState<InsumosFilters>({ page: 1, page_size: PAGE_SIZE, activo: true });
  const [nombreInput, setNombreInput] = useState("");
  const [alergenoFilter, setAlergenoFilter] = useState<string>("");
  const [activoFilter, setActivoFilter] = useState<string>("true");

  const [modalInsumo, setModalInsumo] = useState<Insumo | null | undefined>(undefined);
  const [deleteTarget, setDeleteTarget] = useState<Insumo | null>(null);

  const queryKey = ["insumos", filters];

  const { data, isLoading, isError } = useQuery({
    queryKey,
    queryFn: () => getInsumos(filters),
  });

  const invalidate = useCallback(() => {
    queryClient.invalidateQueries({ queryKey: ["insumos"] });
  }, [queryClient]);

  const createMutation = useMutation({ mutationFn: createInsumo, onSuccess: invalidate });
  const updateMutation = useMutation({
    mutationFn: ({ id, body }: { id: number; body: Parameters<typeof updateInsumo>[1] }) =>
      updateInsumo(id, body),
    onSuccess: invalidate,
  });
  const deleteMutation = useMutation({ mutationFn: deleteInsumo, onSuccess: invalidate });
  const reactivateMutation = useMutation({ mutationFn: reactivateInsumo, onSuccess: invalidate });

  function applyFilters() {
    const next: InsumosFilters = { page: 1, page_size: PAGE_SIZE };
    if (nombreInput.trim()) next.nombre = nombreInput.trim();
    if (alergenoFilter !== "") next.es_alergeno = alergenoFilter === "true";
    if (activoFilter !== "") next.activo = activoFilter === "true";
    setFilters(next);
  }

  function clearFilters() {
    setNombreInput("");
    setAlergenoFilter("");
    setActivoFilter("true");
    setFilters({ page: 1, page_size: PAGE_SIZE, activo: true });
  }

  function goToPage(page: number) {
    setFilters((f) => ({ ...f, page }));
  }

  async function handleSave(formData: { nombre: string; descripcion: string; es_alergeno: boolean }) {
    if (modalInsumo) {
      await updateMutation.mutateAsync({ id: modalInsumo.id, body: formData });
    } else {
      await createMutation.mutateAsync(formData);
    }
  }

  const totalPages = data?.pages ?? 1;
  const currentPage = data?.page ?? 1;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-800">Insumos</h1>
        <button
          onClick={() => setModalInsumo(null)}
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
        >
          + Nuevo insumo
        </button>
      </div>

      {/* Filtros */}
      <div className="bg-white rounded-xl border border-gray-200 p-4 mb-4">
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Nombre</label>
            <input
              type="text"
              value={nombreInput}
              onChange={(e) => setNombreInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && applyFilters()}
              placeholder="Buscar por nombre..."
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Alérgeno</label>
            <select
              value={alergenoFilter}
              onChange={(e) => setAlergenoFilter(e.target.value)}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Todos</option>
              <option value="true">Sí</option>
              <option value="false">No</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Estado</label>
            <select
              value={activoFilter}
              onChange={(e) => setActivoFilter(e.target.value)}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Todos</option>
              <option value="true">Activos</option>
              <option value="false">Inactivos</option>
            </select>
          </div>
          <div className="flex items-end gap-2">
            <button
              onClick={applyFilters}
              className="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-2 rounded-lg text-sm font-medium transition-colors"
            >
              Filtrar
            </button>
            <button
              onClick={clearFilters}
              className="flex-1 border border-gray-300 text-gray-600 hover:bg-gray-50 py-2 rounded-lg text-sm transition-colors"
            >
              Limpiar
            </button>
          </div>
        </div>
      </div>

      {/* Tabla */}
      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        {isLoading ? (
          <div className="flex justify-center items-center py-20 text-gray-400">Cargando...</div>
        ) : isError ? (
          <div className="flex justify-center items-center py-20 text-red-500">
            Error al cargar los insumos
          </div>
        ) : (
          <>
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Nombre</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Descripción</th>
                  <th className="text-center px-4 py-3 font-medium text-gray-600">Alérgeno</th>
                  <th className="text-center px-4 py-3 font-medium text-gray-600">Estado</th>
                  <th className="text-center px-4 py-3 font-medium text-gray-600">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {data?.items.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="text-center py-12 text-gray-400">
                      No hay insumos que coincidan con los filtros
                    </td>
                  </tr>
                ) : (
                  data?.items.map((insumo) => (
                    <tr key={insumo.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 font-medium text-gray-800">{insumo.nombre}</td>
                      <td className="px-4 py-3 text-gray-500 max-w-xs truncate">
                        {insumo.descripcion ?? (
                          <span className="italic text-gray-300">—</span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-center">
                        {insumo.es_alergeno ? (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-amber-100 text-amber-700">
                            ⚠ Sí
                          </span>
                        ) : (
                          <span className="text-gray-400 text-xs">No</span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-center">
                        {insumo.activo ? (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-700">
                            Activo
                          </span>
                        ) : (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-600">
                            Inactivo
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <div className="flex items-center justify-center gap-2">
                          {insumo.activo ? (
                            <>
                              <button
                                onClick={() => setModalInsumo(insumo)}
                                className="text-blue-600 hover:text-blue-800 text-xs font-medium"
                              >
                                Editar
                              </button>
                              <span className="text-gray-300">|</span>
                              <button
                                onClick={() => setDeleteTarget(insumo)}
                                className="text-red-500 hover:text-red-700 text-xs font-medium"
                              >
                                Dar de baja
                              </button>
                            </>
                          ) : (
                            <button
                              onClick={() => reactivateMutation.mutate(insumo.id)}
                              className="text-green-600 hover:text-green-800 text-xs font-medium"
                            >
                              Reactivar
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>

            {/* Paginación */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200">
                <span className="text-xs text-gray-500">
                  {data?.total} resultado{data?.total !== 1 ? "s" : ""} · Página {currentPage} de{" "}
                  {totalPages}
                </span>
                <div className="flex gap-1">
                  <button
                    disabled={currentPage <= 1}
                    onClick={() => goToPage(currentPage - 1)}
                    className="px-3 py-1 rounded-lg text-sm border border-gray-300 disabled:opacity-40 hover:bg-gray-50 transition-colors"
                  >
                    ‹ Anterior
                  </button>
                  {Array.from({ length: totalPages }, (_, i) => i + 1)
                    .filter((p) => Math.abs(p - currentPage) <= 2)
                    .map((p) => (
                      <button
                        key={p}
                        onClick={() => goToPage(p)}
                        className={`px-3 py-1 rounded-lg text-sm border transition-colors ${
                          p === currentPage
                            ? "bg-blue-600 text-white border-blue-600"
                            : "border-gray-300 hover:bg-gray-50"
                        }`}
                      >
                        {p}
                      </button>
                    ))}
                  <button
                    disabled={currentPage >= totalPages}
                    onClick={() => goToPage(currentPage + 1)}
                    className="px-3 py-1 rounded-lg text-sm border border-gray-300 disabled:opacity-40 hover:bg-gray-50 transition-colors"
                  >
                    Siguiente ›
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </div>

      {modalInsumo !== undefined && (
        <ProductoModal
          insumo={modalInsumo}
          onClose={() => setModalInsumo(undefined)}
          onSave={handleSave}
        />
      )}
      {deleteTarget && (
        <DeleteConfirmModal
          insumo={deleteTarget}
          onClose={() => setDeleteTarget(null)}
          onConfirm={() => deleteMutation.mutateAsync(deleteTarget.id)}
        />
      )}
    </div>
  );
}
