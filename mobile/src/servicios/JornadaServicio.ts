/** Jornadas de siembra. */
import type { ClienteHttp } from '../api/ClienteHttp';
import type { Jornada, NuevaJornada } from '../modelos/tipos';

export class JornadaServicio {
  constructor(private readonly http: ClienteHttp) {}

  proximas(): Promise<Jornada[]> {
    return this.http.get<Jornada[]>('/jornadas');
  }

  programar(datos: NuevaJornada): Promise<Jornada> {
    return this.http.post<Jornada>('/jornadas', datos);
  }
}
