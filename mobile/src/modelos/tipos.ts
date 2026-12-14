/**
 * Tipos de datos que intercambia la app con la API.
 * Corresponden a los esquemas de `backend/app/api/esquemas.py`.
 */

export type Rol = 'admin' | 'voluntario';

export type EstadoArbol = 'sembrado' | 'creciendo' | 'enfermo' | 'muerto';

export interface Usuario {
  id: number;
  nombre: string;
  correo: string;
  rol: Rol;
}

export interface Sesion {
  token: string;
  usuario: Usuario;
}

export interface Especie {
  id: number;
  nombre_comun: string;
  nombre_cientifico: string | null;
  descripcion: string | null;
  altura_maxima_m: number | null;
}

export interface Zona {
  id: number;
  nombre: string;
  municipio: string;
  latitud: number | null;
  longitud: number | null;
  descripcion: string | null;
}

export interface Jornada {
  id: number;
  nombre: string;
  fecha: string; // Formato AAAA-MM-DD
  zona_id: number;
  responsable_id: number;
  descripcion: string | null;
}

export interface Arbol {
  id: number;
  especie_id: number;
  zona_id: number;
  jornada_id: number | null;
  sembrado_por: number;
  fecha_siembra: string;
  latitud: number | null;
  longitud: number | null;
  estado: EstadoArbol;
  notas: string | null;
}

export interface Seguimiento {
  id: number;
  arbol_id: number;
  usuario_id: number;
  fecha: string;
  estado: EstadoArbol;
  altura_cm: number | null;
  observaciones: string | null;
}

export interface Estadisticas {
  total_arboles: number;
  por_estado: Record<EstadoArbol, number>;
  tasa_supervivencia: number;
}

/* ---------------- Datos que se envían a la API ---------------- */

export interface NuevoArbol {
  especie_id: number;
  zona_id: number;
  jornada_id?: number | null;
  latitud?: number | null;
  longitud?: number | null;
  notas?: string | null;
}

export interface NuevoSeguimiento {
  estado: EstadoArbol;
  altura_cm?: number | null;
  observaciones?: string | null;
}

export interface NuevaZona {
  nombre: string;
  municipio: string;
  latitud?: number | null;
  longitud?: number | null;
  descripcion?: string | null;
}

export interface NuevaJornada {
  nombre: string;
  fecha: string;
  zona_id: number;
  descripcion?: string | null;
}
