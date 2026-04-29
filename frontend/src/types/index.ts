export interface Insumo {
  id: number;
  nombre: string;
  descripcion: string | null;
  es_alergeno: boolean;
  activo: boolean;
  created_at: string;
  updated_at: string;
  deleted_at: string | null;
}

export interface InsumosPage {
  items: Insumo[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface InsumosFilters {
  nombre?: string;
  es_alergeno?: boolean;
  activo?: boolean;
  page?: number;
  page_size?: number;
}
