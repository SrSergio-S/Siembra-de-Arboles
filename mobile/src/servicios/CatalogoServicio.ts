/** Consulta y creación de especies y zonas. */
import type { ClienteHttp } from '../api/ClienteHttp';
import type { Arbol, Especie, NuevaZona, Zona } from '../modelos/tipos';

export class CatalogoServicio {
  constructor(private http: ClienteHttp) {}

  listarEspecies(): Promise<Especie[]> {
    return this.http.get<Especie[]>('/especies');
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
