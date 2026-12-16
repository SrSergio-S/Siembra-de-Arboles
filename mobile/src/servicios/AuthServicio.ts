import { AlmacenSesion } from '../almacenamiento/AlmacenSesion';
import { ClienteHttp, ErrorApi } from '../api/ClienteHttp';
import { Sesion, Usuario } from '../modelos/tipos';

/** Registro, inicio y cierre de sesión. */
export class AuthServicio {
  constructor(
    private http: ClienteHttp,
    private almacen: AlmacenSesion,
  ) {}

  async iniciarSesion(correo: string, contrasena: string): Promise<Usuario> {
    const sesion = await this.http.post<Sesion>('/auth/login', { correo, contrasena });
    return this.guardarSesion(sesion);
  }

  async registrar(nombre: string, correo: string, contrasena: string): Promise<Usuario> {
    const sesion = await this.http.post<Sesion>('/auth/registro', { nombre, correo, contrasena });
    return this.guardarSesion(sesion);
  }

  /** Al abrir la app, recupera la sesión guardada si sigue siendo válida. */
  async restaurarSesion(): Promise<Usuario | null> {
    const guardada = await this.almacen.leer();
    if (!guardada) return null;

    this.http.establecerToken(guardada.token);
    try {
      return await this.http.get<Usuario>('/auth/yo');
    } catch (error) {
      // 401 = sesión vencida. Si solo falló la conexión, se conserva la sesión.
      if (error instanceof ErrorApi && error.estado === 401) {
        await this.cerrarSesion();
        return null;
      }
      return guardada.usuario;
    }
  }

  async cerrarSesion() {
    this.http.establecerToken(null);
    await this.almacen.borrar();
  }

  private async guardarSesion(sesion: Sesion): Promise<Usuario> {
    this.http.establecerToken(sesion.token);
    await this.almacen.guardar(sesion);
    return sesion.usuario;
  }
}
