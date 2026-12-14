/** Colores, espacios y tamaños usados en toda la app (un solo lugar para cambiarlos). */
import type { EstadoArbol } from '../modelos/tipos';

export const colores = {
  primario: '#2E7D32',
  primarioOscuro: '#1B5E20',
  primarioClaro: '#E8F5E9',
  fondo: '#F6F8F5',
  superficie: '#FFFFFF',
  texto: '#1C2B1E',
  textoSecundario: '#5F6F61',
  borde: '#D9E2D8',
  error: '#C62828',
  errorClaro: '#FDECEA',
  blanco: '#FFFFFF',
} as const;

export const espacio = { xs: 4, s: 8, m: 16, l: 24, xl: 32 } as const;

export const radio = { s: 8, m: 12, l: 20 } as const;

export const texto = { pequeno: 13, normal: 15, subtitulo: 17, titulo: 22, grande: 32 } as const;

/** Color y nombre visible de cada estado de un árbol. */
export const ESTADOS: Record<EstadoArbol, { etiqueta: string; color: string }> = {
  sembrado: { etiqueta: 'Sembrado', color: '#6D8B3A' },
  creciendo: { etiqueta: 'Creciendo', color: '#2E7D32' },
  enfermo: { etiqueta: 'Enfermo', color: '#E08A00' },
  muerto: { etiqueta: 'Muerto', color: '#8D6E63' },
};
