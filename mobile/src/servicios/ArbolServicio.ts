/** Siembra, seguimiento y estadísticas de árboles. */
import type { ClienteHttp } from '../api/ClienteHttp';
import type {
  Arbol,
  Estadisticas,
  NuevoArbol,
  NuevoSeguimiento,
  Seguimiento,
} from '../modelos/tipos';

export class ArbolServicio {
  constructor(private readonly http: ClienteHttp) {}

  sembrar(datos: NuevoArbol): Promise<Arbol> {
    return this.http.post<Arbol>('/arboles', datos);
  }

  obtener(id: number): Promise<Arbol> {
    return this.http.get<Arbol>(`/arboles/${id}`);
  }

  historial(id: number): Promise<Seguimiento[]> {
    return this.http.get<Seguimiento[]>(`/arboles/${id}/seguimientos`);
  }

  registrarSeguimiento(id: number, datos: NuevoSeguimiento): Promise<Seguimiento> {
    return this.http.post<Seguimiento>(`/arboles/${id}/seguimientos`, datos);
  }

  estadisticas(): Promise<Estadisticas> {
    return this.http.get<Estadisticas>('/estadisticas');
  }
}
