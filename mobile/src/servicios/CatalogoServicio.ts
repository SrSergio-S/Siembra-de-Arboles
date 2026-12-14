/** Consulta y creación de especies y zonas. */
import type { ClienteHttp } from '../api/ClienteHttp';
import type { Arbol, Especie, NuevaZona, Zona } from '../modelos/tipos';

export class CatalogoServicio {
  constructor(private readonly http: ClienteHttp) {}

  listarEspecies(buscar = ''): Promise<Especie[]> {
    const consulta = buscar ? `?buscar=${encodeURIComponent(buscar)}` : '';
    return this.http.get<Especie[]>(`/especies${consulta}`);
  }

  listarZonas(): Promise<Zona[]> {
    return this.http.get<Zona[]>('/zonas');
  }

  obtenerZona(id: number): Promise<Zona> {
    return this.http.get<Zona>(`/zonas/${id}`);
  }

  arbolesDeZona(id: number): Promise<Arbol[]> {
    return this.http.get<Arbol[]>(`/zonas/${id}/arboles`);
  }

  crearZona(datos: NuevaZona): Promise<Zona> {
    return this.http.post<Zona>('/zonas', datos);
  }
}
